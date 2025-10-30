import argparse
from typing import List

from .loader import read_transcripts_from_dir, read_transcripts_from_files
from .extract import extract_solutions_from_documents
from .email_sender import send_email


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Extract solutions from AI Daily Podcast transcripts and email a summary."
        )
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--transcripts-dir", type=str, help="Directory containing transcript files (.txt, .md, .srt, .vtt)"
    )
    source.add_argument(
        "--transcripts", nargs="+", help="One or more transcript files"
    )
    parser.add_argument("--to", required=True, help="Recipient email address")
    parser.add_argument(
        "--from-email", dest="from_email", default=None, help="Sender email address (defaults to SMTP_USER or FROM_EMAIL env)"
    )
    parser.add_argument("--smtp-host", default=None)
    parser.add_argument("--smtp-port", type=int, default=None)
    parser.add_argument("--smtp-user", default=None)
    parser.add_argument("--smtp-password", default=None)
    parser.add_argument("--no-tls", action="store_true", help="Disable STARTTLS")
    parser.add_argument(
        "--dry-run", action="store_true", help="Print the email content to stdout instead of sending"
    )

    args = parser.parse_args(argv)

    if args.transcripts_dir:
        docs = list(read_transcripts_from_dir(args.transcripts_dir))
    else:
        docs = list(read_transcripts_from_files(args.transcripts))

    mentions = extract_solutions_from_documents(docs)

    if args.dry_run:
        from .email_sender import format_email_html, strip_html

        html = format_email_html(mentions)
        print(strip_html(html))
        return 0

    send_email(
        mentions=mentions,
        to_email=args.to,
        smtp_host=args.smtp_host,
        smtp_port=args.smtp_port,
        smtp_user=args.smtp_user,
        smtp_password=args.smtp_password,
        from_email=args.from_email,
        use_tls=(not args.no_tls),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
