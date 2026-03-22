"""
Email sender for Daily Images App
Uses Gmail SMTP (standard smtplib — no extra dependencies).

Handles two image formats for email client compatibility:
  - Gmail blocks data: URIs → needs CID inline attachments
  - Other clients render data: URIs fine

Same dual-send approach as the Stock & Commodity Monitor.
"""

import os
import re
import base64
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from datetime import datetime
from config import DEFAULT_SENDER, DEFAULT_RECIPIENTS

# Domains that require CID inline attachments (block data: URIs)
CID_REQUIRED_DOMAINS = {"gmail.com", "googlemail.com"}

# Gmail SMTP settings
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587


def get_email_config():
    """Read email credentials from environment variables."""
    sender = os.getenv("EMAIL_SENDER", DEFAULT_SENDER)
    password = os.getenv("EMAIL_PASSWORD")
    recipients_raw = os.getenv("EMAIL_RECIPIENT")

    if not password:
        raise ValueError("Missing environment variable: EMAIL_PASSWORD")

    # Use env var recipients if set, otherwise use defaults from config
    if recipients_raw:
        recipients = [r.strip() for r in recipients_raw.split(",") if r.strip()]
    else:
        recipients = DEFAULT_RECIPIENTS

    return sender, password, recipients


def _build_cid_message(sender, recipients, subject, html_content):
    """
    Build a multipart/related email with images as CID inline attachments.
    Required for Gmail — it blocks data: URI images but renders CID images.
    Handles both JPEG and PNG embedded images.
    """
    extracted_images = {}
    counter = [0]

    def _replace_with_cid(match):
        img_format = match.group(1)  # "jpeg" or "png"
        b64_data = match.group(2)
        cid = f"img{counter[0]}"
        counter[0] += 1
        extracted_images[cid] = {
            "data": base64.b64decode(b64_data),
            "format": img_format,
        }
        return f'src="cid:{cid}"'

    html_for_email = re.sub(
        r'src="data:image/(jpeg|png);base64,([^"]+)"',
        _replace_with_cid,
        html_content,
    )

    msg = MIMEMultipart("related")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)

    # HTML body in inner multipart/alternative wrapper
    alternative = MIMEMultipart("alternative")
    msg.attach(alternative)
    alternative.attach(MIMEText(html_for_email, "html", "utf-8"))

    # Attach each image as a named inline image
    for cid, img_info in extracted_images.items():
        img = MIMEImage(img_info["data"], img_info["format"])
        img.add_header("Content-ID", f"<{cid}>")
        ext = "jpg" if img_info["format"] == "jpeg" else "png"
        img.add_header("Content-Disposition", "inline", filename=f"{cid}.{ext}")
        msg.attach(img)

    return msg, len(extracted_images)


def _build_datauri_message(sender, recipients, subject, html_content):
    """
    Build a standard multipart/alternative email with images as data: URI src.
    Works in Outlook, ProtonMail, Apple Mail, and most non-Gmail clients.
    """
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    msg.attach(MIMEText(html_content, "html", "utf-8"))
    return msg


def send_report_email(html_filepath):
    """
    Send the generated HTML image report to all recipients.

    Recipients at Gmail receive CID inline attachment emails.
    All other recipients receive the original data URI HTML email.
    """
    sender, password, recipients = get_email_config()

    with open(html_filepath, "r", encoding="utf-8") as f:
        html_content = f.read()

    now = datetime.now()
    subject = f"📸 Daily Images — {now.strftime('%B %d, %Y')}"

    # Split recipients by what their client needs
    cid_recipients = [r for r in recipients
                      if r.split("@")[-1].lower() in CID_REQUIRED_DOMAINS]
    datauri_recipients = [r for r in recipients
                          if r.split("@")[-1].lower() not in CID_REQUIRED_DOMAINS]

    messages = []
    if cid_recipients:
        msg, n_images = _build_cid_message(sender, cid_recipients, subject, html_content)
        messages.append((msg, cid_recipients, f"CID ({n_images} images)"))
    if datauri_recipients:
        msg = _build_datauri_message(sender, datauri_recipients, subject, html_content)
        messages.append((msg, datauri_recipients, "data URI"))

    # Send all messages in a single SMTP session
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(sender, password)

        for msg, msg_recipients, fmt in messages:
            print(f"\n  Sending [{fmt}] to {', '.join(msg_recipients)}...")
            server.sendmail(sender, msg_recipients, msg.as_bytes())
            print(f'  [OK] Email sent: "{subject}"')
