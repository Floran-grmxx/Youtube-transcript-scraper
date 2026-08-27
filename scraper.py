"""
YouTube Transcript Scraper
Usage: python scraper.py urls.txt [--workers 5] [--lang fr,en] [--output transcripts]
"""

import argparse
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)

ytt_api = YouTubeTranscriptApi()

YT_ID_REGEX = re.compile(
    r"(?:youtube\.com/(?:watch\?v=|embed/|shorts/|live/)|youtu\.be/)([A-Za-z0-9_-]{11})"
)


def extract_video_id(url: str) -> str | None:
    url = url.strip()
    if not url or url.startswith("#"):
        return None
    match = YT_ID_REGEX.search(url)
    if match:
        return match.group(1)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", url):
        return url
    return None


def fetch_transcript(video_id: str, languages: list[str]) -> tuple[str, str]:
    """Retourne (langue_utilisée, texte_complet)."""
    fetched = ytt_api.fetch(video_id, languages=languages)
    text = " ".join(snippet.text.strip() for snippet in fetched.snippets if snippet.text.strip())
    return fetched.language_code, text


def safe_filename(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "_", name)[:80]


def process_url(url: str, languages: list[str], output_dir: Path) -> dict:
    video_id = extract_video_id(url)
    if not video_id:
        return {"url": url, "status": "error", "reason": "URL invalide"}

    try:
        lang, text = fetch_transcript(video_id, languages)
    except TranscriptsDisabled:
        return {"url": url, "status": "error", "reason": "Sous-titres désactivés"}
    except NoTranscriptFound:
        return {"url": url, "status": "error", "reason": "Aucune transcription dispo"}
    except VideoUnavailable:
        return {"url": url, "status": "error", "reason": "Vidéo indisponible"}
    except Exception as e:
        return {"url": url, "status": "error", "reason": f"{type(e).__name__}: {e}"}

    file_path = output_dir / f"{safe_filename(video_id)}_{lang}.txt"
    file_path.write_text(
        f"# Video ID: {video_id}\n# URL: {url}\n# Language: {lang}\n\n{text}\n",
        encoding="utf-8",
    )
    return {
        "url": url,
        "status": "ok",
        "video_id": video_id,
        "lang": lang,
        "file": str(file_path),
        "chars": len(text),
    }


def main():
    parser = argparse.ArgumentParser(description="Scrape les transcriptions YouTube.")
    parser.add_argument("input", help="Fichier .txt avec une URL par ligne")
    parser.add_argument("--workers", type=int, default=5, help="Threads parallèles (défaut: 5)")
    parser.add_argument("--lang", default="fr,en", help="Langues préférées (défaut: fr,en)")
    parser.add_argument("--output", default="transcripts", help="Dossier de sortie")
    args = parser.parse_args()

    input_file = Path(args.input)
    if not input_file.exists():
        print(f"Fichier introuvable: {input_file}", file=sys.stderr)
        sys.exit(1)

    urls = [line.strip() for line in input_file.read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")]
    if not urls:
        print("Aucune URL trouvée.", file=sys.stderr)
        sys.exit(1)

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    languages = [l.strip() for l in args.lang.split(",")]

    print(f"-> {len(urls)} URLs à traiter avec {args.workers} threads (langues: {languages})\n")

    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(process_url, url, languages, output_dir): url for url in urls}
        for i, future in enumerate(as_completed(futures), 1):
            res = future.result()
            results.append(res)
            if res["status"] == "ok":
                print(f"[{i}/{len(urls)}] OK  {res['video_id']} ({res['lang']}, {res['chars']} chars)")
            else:
                print(f"[{i}/{len(urls)}] ERR {res['url']} -> {res['reason']}")

    ok = sum(1 for r in results if r["status"] == "ok")
    print(f"\nTerminé: {ok}/{len(results)} réussis. Fichiers dans: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
