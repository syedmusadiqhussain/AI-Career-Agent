import json
import os
import logging
from typing import Any, Dict, Tuple

import google.generativeai as genai

logger = logging.getLogger("AI-Sales-Agent.EmailGen")


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


def generate_outreach_email(
    contact: Dict[str, Any],
    company: Dict[str, Any],
    sender: Dict[str, Any],
) -> Tuple[str, str]:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not set")

    contact_name = contact.get("name") or contact.get("first_name") or ""
    contact_title = contact.get("title") or ""
    company_name = company.get("name") or ""
    company_industry = company.get("industry") or ""

    sender_name = sender.get("name") or ""
    sender_role = sender.get("role") or ""
    value_prop = sender.get("value_prop") or ""

    payload = {
        "recipient_name": contact_name,
        "recipient_title": contact_title,
        "company": company_name,
        "industry": company_industry,
        "sender_name": sender_name,
        "sender_role": sender_role,
        "value_prop": value_prop,
        "rules": {
            "max_words": 150,
            "tone": "conversational",
            "cta": "15-min call",
        },
    }

    prompt = (
        "You write highly effective, culturally aware cold outreach emails for internship applications in Pakistan.\n"
        "Given the following JSON payload, write a cold email that:\n"
        "- Is under 150 words, professional yet approachable\n"
        "- Uses 'Assalam-o-Alaikum' or 'Hi' as appropriate based on context\n"
        "- Clearly states the candidate's value (AI/ML skills) for the specific company\n"
        "- Assumes the company is hiring for internships or junior roles\n"
        "- Contains exactly one clear call-to-action (e.g., 'Are you open to a quick chat?')\n"
        "Return only valid JSON with two fields: subject, body.\n"
        "Do not include any backticks or extra text.\n\n"
        f"Payload:\n{json.dumps(payload)}"
    )

    # Production-grade: handle model availability issues with a sequence of fallbacks
    # We'll try the user's preferred model, then the latest stable models
    models_to_try = [GEMINI_MODEL, "gemini-2.0-flash", "gemini-3-flash-preview", "gemini-flash-latest", "gemini-pro-latest"]
    
    text = ""
    last_error = None
    
    for model_name in models_to_try:
        if not model_name: continue
        try:
            logger.info(f"Attempting email generation with: {model_name}")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            text = response.text or ""
            if text: 
                logger.info(f"Gemini SUCCESS: Generated content using {model_name}")
                break
        except Exception as e:
            logger.warning(f"Gemini Error with {model_name}: {e}")
            last_error = e
            continue
            
    if not text:
        last_error_text = str(last_error or "")
        is_rate_limited = ("429" in last_error_text) or ("quota" in last_error_text.lower())
        if is_rate_limited:
            logger.warning("Gemini quota/rate limit reached. Using fallback template generator.")
            greeting = "Assalam-o-Alaikum"
            if (company.get("country") or "").lower() not in ["pakistan", "pk"]:
                greeting = "Hi"

            safe_company = (company_name or "your team").strip()
            safe_sender = (sender_name or "Syed Musadiq Hussain").strip()
            safe_role = (sender_role or "AI/ML Intern").strip()
            safe_value = (value_prop or "").strip()
            if safe_value:
                safe_value = f" {safe_value}"

            subject = f"Internship inquiry — {safe_role}"
            body = (
                f"{greeting} {contact_name or 'Team'},\n\n"
                f"My name is {safe_sender}. I’m interested in internship opportunities at {safe_company} in AI/ML or Data Science.{safe_value}\n\n"
                "If you’re currently hiring interns or open to referrals, are you open to a quick chat?\n\n"
                "Thank you,\n"
                f"{safe_sender}"
            )
            return subject, body

        raise RuntimeError(f"All Gemini models failed. Last error: {last_error}")

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError("Gemini did not return valid JSON")

    subject = str(data.get("subject") or "").strip()
    body = str(data.get("body") or "").strip()
    if not subject or not body:
        raise ValueError("Subject or body missing from Gemini response")

    return subject, body
