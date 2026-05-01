# Subtitles Downloader

A small Python CLI that scans one folder for video files and downloads matching
subtitles from OpenSubtitles.

## Requirements

- Python 3.9 or newer
- An OpenSubtitles account
- An OpenSubtitles API key

The old `opensubtitles.org` XML-RPC API is deprecated, so this uses the current
OpenSubtitles REST API.

## Usage

Run:

```bash
python3 subtitles_downloader.py
```

The program asks for:

- the folder to scan
- the subtitle language, such as `en`, `es`, `pt`, or `pt-br` for Brazilian
  Portuguese
- your OpenSubtitles API key
- your OpenSubtitles username
- your OpenSubtitles password

You can also set credentials in a local `.env` file so you do not need to type
them every time:

```env
OPEN_SUBTITLES_API_KEY=your-api-key
OPEN_SUBTITLES_USERNAME=your-username
OPEN_SUBTITLES_PASSWORD=your-password
```

Then run:

```bash
python3 subtitles_downloader.py
```

Regular shell environment variables still work too.

Subtitles are saved beside each video as:

```text
Video Name.en.srt
```

Existing subtitle files with the same name are skipped.

For TV episodes, noisy release filenames are searched using only the show and
episode marker. For example, `name-of-the-show.s01e01.1080p.WEB-DL.mkv` is
searched as `name-of-the-show.s01e01`.
