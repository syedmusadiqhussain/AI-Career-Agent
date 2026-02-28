import os
import asyncio
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Any, Dict

logger = logging.getLogger("AI-Sales-Agent.EmailSender")

# Load Gmail Credentials
GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
TEST_TO_EMAIL = "syedmusadiqhussain9@gmail.com"

# Professional Intern Signature Links
LINKEDIN_URL = os.getenv("LINKEDIN_URL", "https://www.linkedin.com/in/syedmusadiq")
GITHUB_URL = os.getenv("GITHUB_URL", "https://github.com/syedmusadiq")
RESUME_URL = os.getenv("RESUME_URL", "https://linkedin.com/in/syedmusadiq") # Fallback to LinkedIn if Resume URL not set

def _append_signature(html_body: str) -> str:
    signature = f"""
    <br><br>
    --<br>
    <strong>Syed Musadiq Hussain</strong><br>
    Software Engineering Intern<br>
    <a href="{LINKEDIN_URL}">LinkedIn</a> | <a href="{GITHUB_URL}">GitHub</a> | <a href="{RESUME_URL}">Resume</a>
    """
    return html_body + signature

async def send_email_via_gmail(
    to_email: str,
    subject: str,
    html_body: str,
    dry_run: bool = False,
) -> Dict[str, Any]:
    if dry_run:
        return {
            "dry_run": True,
            "to": to_email,
            "subject": subject,
        }

    if not GMAIL_USER or not GMAIL_APP_PASSWORD:
        raise RuntimeError("GMAIL_USER or GMAIL_APP_PASSWORD not set in .env")

    # In production, send to the actual contact. 
    # Comment out TEST_TO_EMAIL or set it to None to stop self-sending.
    recipient = to_email 
    if TEST_TO_EMAIL and "test" in subject.lower():
         recipient = TEST_TO_EMAIL

    final_body = _append_signature(html_body)

    msg = MIMEMultipart()
    msg["From"] = GMAIL_USER
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.attach(MIMEText(final_body, "html"))

    try:
        # Use asyncio.to_thread for the synchronous SMTP call
        await asyncio.to_thread(_send_smtp, msg)
        logger.info(f"Gmail SMTP SUCCESS: Sent to {recipient}")
        return {"status": "sent", "id": "smtp-gmail"}
    except Exception as e:
        logger.error(f"Gmail SMTP FAILED: {e}")
        raise e

def _send_smtp(msg):
    try:
        # Use TLS (port 587) as requested, which is standard for Gmail clients
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
            server.send_message(msg)
    except smtplib.SMTPAuthenticationError:
        logger.error("Authentication Failed: Check GMAIL_USER and GMAIL_APP_PASSWORD in .env")
        raise RuntimeError("Gmail Authentication Failed")
    except Exception as e:
        logger.error(f"SMTP Connection Error: {e}")
        raise e
