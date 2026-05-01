#!/usr/bin/env python3
"""Download subtitles for every video in a folder using OpenSubtitles."""

from __future__ import annotations

import os
import re
import shutil
import sys
from getpass import getpass
from pathlib import Path
from typing import Any
from opensubtitlescom import OpenSubtitles


API_ORIGIN = "https://api.opensubtitles.com"
API_BASE = f"{API_ORIGIN}/api/v1"
APP_USER_AGENT = "SubtitlesDownloader v1.0"
VIDEO_EXTENSIONS = {
    ".3gp",
    ".avi",
    ".flv",
    ".m4v",
    ".mkv",
    ".mov",
    ".mp4",
    ".mpeg",
    ".mpg",
    ".ogm",
    ".ogv",
    ".ts",
    ".webm",
    ".wmv",
}

class OpenSubtitlesError(RuntimeError):
    """Raised when the OpenSubtitles API returns an unusable response."""


def load_dotenv(path: Path = Path(".env")) -> None:
    """Load KEY=VALUE entries from a .env file without overwriting the shell."""
    if not path.is_file():
        return

    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line.removeprefix("export ").strip()
        if "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'\"")
        if key and key not in os.environ:
            os.environ[key] = value


def getenv_any(*names: str) -> str | None:
    for name in names:
        value = os.getenv(name)
        if value:
            return value
    return None


def prompt(message: str, default: str | None = None) -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{message}{suffix}: ").strip()
    if value:
        return value
    if default is not None:
        return default
    return ""

def getSubtitlesClient(api_key: str, username: str, password: str):
    subtitles = OpenSubtitles("MyApp v1.0.0", api_key)
    subtitles.login(username, password)
    return subtitles

def find_videos(folder: Path) -> list[Path]:
    return sorted(
        path
        for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in VIDEO_EXTENSIONS
    )

def subtitle_path_for(video: Path, language: str) -> Path:
    return video.with_name(f"{video.stem}.{language}.srt")


def move_subtitle_file(file_name: str, destination: Path) -> None:
    shutil.move("./" + file_name, destination)

def main() -> int:
    load_dotenv()

    print("OpenSubtitles subtitle downloader")
    folder_value = prompt("Folder to scan for videos")
    language_value = prompt("Subtitle language, for example en, es, pt, or pt-br")

    api_key = getenv_any("OPEN_SUBTITLES_API_KEY")

    if not api_key:
        api_key = prompt(
            "OpenSubtitles API key",
        )

    username = getenv_any("OPENSUBTITLES_USERNAME", "OPEN_SUBTITLES_USERNAME")

    if not username:
        username = prompt(
            "OpenSubtitles username",
        )

    password = getenv_any("OPENSUBTITLES_PASSWORD", "OPEN_SUBTITLES_PASSWORD") or getpass(
        "OpenSubtitles password: "
    )

    folder = Path(folder_value).expanduser().resolve()
    language = language_value

    if not folder.is_dir():
        print(f"Folder not found: {folder}", file=sys.stderr)
        return 1
    if not api_key or not username or not password:
        print("API key, username, and password are required.", file=sys.stderr)
        return 1

    videos = find_videos(folder)
    if not videos:
        print(f"No video files found in {folder}")
        return 0

    subtitles = None

    try:
        subtitles = getSubtitlesClient(api_key, username, password)
    except OpenSubtitlesError as exc:
        print(exc, file=sys.stderr)
        return 1

    print(f"Found {len(videos)} video(s). Downloading {language} subtitles...")
    successes = 0

    for video in videos:
        destination = subtitle_path_for(video, language)

        if destination.exists():
            print(f"SKIP {video.name}: {destination.name} already exists")
            continue

        try:
            parts = video.name.split(".")
            show_name, season_and_episode = parts[0], parts[1]
            
            # Regex to get season and episode
            pattern = r"[sS](\d{1,2})[eE](\d{1,2})"
            match = re.search(pattern, season_and_episode)
            
            season = None
            episode = None
            
            if match:
                season = int(match.group(1))
                episode = int(match.group(2))
            else:
                sys.exit("It was not possible to extract season and episode from file: ", video.name)
            
            response = subtitles.search(query=show_name, season_number=season, episode_number=episode, languages="pt-br")
            
            # Convert the response to a Python dictionary
            srt = subtitles.download_and_save(response.data[0])
            
            move_subtitle_file(srt, destination)
            
            successes += 1
            
            print(f"OK   {video.name}: saved {destination.name}")
        except OpenSubtitlesError as exc:
            print(f"FAIL {video.name}: {exc}")

    print(f"Done. Downloaded {successes} subtitle file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
