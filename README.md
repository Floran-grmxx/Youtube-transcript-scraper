# youtube-transcript-scraper

Script Python pour télécharger en masse les transcriptions de vidéos YouTube depuis une liste d'URLs.

## Fonctionnalités

- Lecture d'un fichier `.txt` contenant une URL YouTube par ligne
- Téléchargement parallèle (`--workers`)
- Sélection de langue avec fallback (`--lang fr,en`)
- Gestion des erreurs : sous-titres désactivés, vidéo indisponible, aucune transcription
- Export en `.txt` par vidéo dans un dossier de sortie configurable

## Stack

- Python 3.11+
- `youtube-transcript-api` — accès aux sous-titres YouTube sans API key

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Fichier urls.txt : une URL ou ID vidéo par ligne, # pour commenter
python scraper.py urls.txt

# Options
python scraper.py urls.txt --workers 10 --lang fr,en,de --output transcripts/
```

Format du fichier d'entrée :

```
https://www.youtube.com/watch?v=dQw4w9WgXcQ
dQw4w9WgXcQ
# Commentaire ignoré
```

## Licence

MIT — voir [LICENSE](LICENSE).
