## AI Daily Podcast Solutions Extractor

This tool scans transcripts of the AI Daily Podcast (hosted by Nathaniel Whittemore) and emails a structured summary of solutions mentioned: the target users, key use, and pertinent details.

### Features
- Reads transcript files from a directory or specific files (`.txt`, `.md`, `.srt`, `.vtt`).
- Heuristically extracts solution mentions (company/tool), target audience, and primary use.
- Sends a formatted HTML email via SMTP (with text fallback).
- Zero external Python dependencies; works with the standard library.

### Setup
1. Ensure you have Python 3.10+.
2. Place episode transcripts in a folder, for example `transcripts/`.

Optional SMTP environment variables (or pass via flags):
- `SMTP_HOST` (default: `smtp.gmail.com`)
- `SMTP_PORT` (default: `587`)
- `SMTP_USER`
- `SMTP_PASSWORD`
- `FROM_EMAIL` (defaults to `SMTP_USER`)

If using Gmail, use an App Password.

### Usage

Dry-run (prints the email content to stdout):
```bash
python -m podcast_solutions.cli \
  --transcripts-dir ./transcripts \
  --to you@example.com \
  --dry-run
```

Send the email via SMTP (example with flags):
```bash
python -m podcast_solutions.cli \
  --transcripts-dir ./transcripts \
  --to you@example.com \
  --from-email sender@example.com \
  --smtp-host smtp.gmail.com \
  --smtp-port 587 \
  --smtp-user sender@example.com \
  --smtp-password "$APP_PASSWORD"
```

Or send specific files:
```bash
python -m podcast_solutions.cli \
  --transcripts episode1.txt episode2.md \
  --to you@example.com \
  --dry-run
```

### Notes
- Extraction is heuristic by design (keywords + simple patterns). It works best on clean transcripts and may occasionally miss or over-include mentions.
- The email summarizes the first unique mention per solution across all transcripts and includes the source filename and sentence index.

