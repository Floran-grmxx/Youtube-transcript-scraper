# youtube-transcript-scraper

Python script to bulk-download YouTube video transcripts from a list of URLs.

## Features

- Reads a `.txt` file containing one YouTube URL per line
- Parallel downloads (`--workers`)
- Language selection with fallback (`--lang fr,en`)
- Error handling: subtitles disabled, video unavailable, no transcript
- Exports one `.txt` per video into a configurable output folder

## Stack

- Python 3.11+
- `youtube-transcript-api` — access to YouTube subtitles without an API key

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# urls.txt file: one video URL or ID per line, # to comment
python scraper.py urls.txt

# Options
python scraper.py urls.txt --workers 10 --lang fr,en,de --output transcripts/
```

Input file format:

```
https://www.youtube.com/watch?v=dQw4w9WgXcQ
dQw4w9WgXcQ
# Ignored comment
```

## License

MIT — see [LICENSE](LICENSE).
