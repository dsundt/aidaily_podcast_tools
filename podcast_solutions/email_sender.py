import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List

from .extract import SolutionMention


def format_email_html(mentions: List[SolutionMention]) -> str:
    if not mentions:
        return "<p>No solutions were detected in the provided transcripts.</p>"
    rows = []
    for m in mentions:
        rows.append(
            f"<tr>"
            f"<td style='padding:8px;border:1px solid #ddd;'><strong>{escape_html(m.name)}</strong></td>"
            f"<td style='padding:8px;border:1px solid #ddd;'>{escape_html(m.target_users or '-')}</td>"
            f"<td style='padding:8px;border:1px solid #ddd;'>{escape_html(m.key_use or '-')}</td>"
            f"<td style='padding:8px;border:1px solid #ddd;color:#444;'>{escape_html(m.notes)}<br><small style='color:#888'>Source: {escape_html(m.source)}</small></td>"
            f"</tr>"
        )
    table = (
        "<table style='border-collapse:collapse;width:100%;font-family:Arial,sans-serif;font-size:14px;'>"
        "<thead><tr>"
        "<th style='text-align:left;padding:8px;border:1px solid #ddd;background:#f6f8fa'>Solution</th>"
        "<th style='text-align:left;padding:8px;border:1px solid #ddd;background:#f6f8fa'>Target users</th>"
        "<th style='text-align:left;padding:8px;border:1px solid #ddd;background:#f6f8fa'>Key use</th>"
        "<th style='text-align:left;padding:8px;border:1px solid #ddd;background:#f6f8fa'>Pertinent info</th>"
        "</tr></thead><tbody>" + "".join(rows) + "</tbody></table>"
    )
    return table


def escape_html(s: str) -> str:
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )


def send_email(
    mentions: List[SolutionMention],
    to_email: str,
    subject_prefix: str = "AI Daily Podcast Solutions",
    smtp_host: str | None = None,
    smtp_port: int | None = None,
    smtp_user: str | None = None,
    smtp_password: str | None = None,
    from_email: str | None = None,
    use_tls: bool | None = None,
) -> None:
    smtp_host = smtp_host or os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = smtp_port or int(os.getenv("SMTP_PORT", "587"))
    smtp_user = smtp_user or os.getenv("SMTP_USER")
    smtp_password = smtp_password or os.getenv("SMTP_PASSWORD")
    from_email = from_email or os.getenv("FROM_EMAIL", smtp_user or "")
    use_tls = True if use_tls is None else use_tls

    if not to_email:
        raise ValueError("to_email is required")
    if not from_email:
        raise ValueError("from_email is required (or set SMTP_USER/FROM_EMAIL env var)")

    subject = f"{subject_prefix} - {len(mentions)} found"

    html_body = format_email_html(mentions)
    text_body = strip_html(html_body)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = from_email
    msg["To"] = to_email

    msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
        if use_tls:
            server.starttls()
        if smtp_user and smtp_password:
            server.login(smtp_user, smtp_password)
        server.sendmail(from_email, [to_email], msg.as_string())


def strip_html(html: str) -> str:
    # Lightweight HTML stripping for a readable text fallback
    import re

    text = re.sub(r"<\s*br\s*/?\s*>", "\n", html, flags=re.IGNORECASE)
    text = re.sub(r"<\/?(thead|tbody|tr|table|th|td)[^>]*>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\n+", "\n", text)
    return text.strip()
