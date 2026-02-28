import json
import asyncio
import logging
from typing import Any, Dict, List

from . import contact_finder, email_generator, email_sender, job_scraper

logger = logging.getLogger("AI-Sales-Agent.Orchestrator")
from .database import (
    add_company,
    add_email,
    create_campaign,
    get_campaign,
    list_companies_for_campaign,
    list_emails_for_campaign,
    update_campaign_status,
)


async def run_agent(config: Dict[str, Any]) -> Dict[str, Any]:
    keywords = config.get("keywords") or ""
    max_companies = int(config.get("max_companies") or 10)
    contacts_per_company = int(config.get("contacts_per_company") or 2)
    dry_run = bool(config.get("dry_run"))

    logger.info(f"Starting Campaign Outreach: '{keywords}' (Max Companies: {max_companies}, Dry Run: {dry_run})")

    sender = {
        "name": config.get("sender_name") or "",
        "role": config.get("sender_role") or "",
        "value_prop": config.get("value_prop") or "",
    }

    name = config.get("name") or keywords or "Campaign"
    campaign_id = create_campaign(name=name, status="running", config_json=json.dumps(config))

    try:
        companies = await job_scraper.find_hiring_companies(keywords=keywords, max_companies=max_companies)
        logger.info(f"Discovery phase complete. Found {len(companies)} target companies.")
        company_results: List[Dict[str, Any]] = []

        for idx, company in enumerate(companies, 1):
            logger.info(f"Processing Lead {idx}/{len(companies)}: {company.get('name')}")
            company_id = add_company(
                campaign_id=campaign_id,
                name=company.get("name") or "",
                domain=company.get("domain") or "",
                industry=company.get("industry") or "",
                city=company.get("city") or "",
                status="pending",
            )

            domain = company.get("domain") or ""
            contacts = await contact_finder.find_contacts_for_domain(domain=domain, limit=contacts_per_company)
            # Async rate limiting for non-LLM calls
            await asyncio.sleep(0.5)

            outreach_for_company: List[Dict[str, Any]] = []

            for contact_idx, contact in enumerate(contacts, 1):
                logger.info(f"  - Target Contact {contact_idx}/{len(contacts)}: {contact['email']}")
                try:
                    # Async generation
                    subject, body = await asyncio.to_thread(
                        email_generator.generate_outreach_email,
                        contact=contact,
                        company=company,
                        sender=sender,
                    )
                    logger.info("    - Email generated successfully.")
                except Exception as e:
                    logger.error(f"    - Email generation failed: {e}")
                    continue
                finally:
                    # Enforce rate limit for Gemini
                    await asyncio.sleep(1.0)

                send_status = "dry_run"
                sent_at = None
                provider_result: Dict[str, Any] = {}
                
                if not dry_run:
                    logger.info(f"    - Initiating real outreach via Gmail SMTP...")
                    try:
                        provider_result = await email_sender.send_email_via_gmail(
                            to_email=contact["email"],
                            subject=subject,
                            html_body=body.replace("\n", "<br>"),
                            dry_run=False,
                        )
                        send_status = "sent"
                        from datetime import datetime
                        sent_at = datetime.utcnow().isoformat()
                        logger.info(f"    - Outreach SUCCESS: Sent to {contact['email']}")
                    except Exception as e:
                        logger.error(f"    - Outreach FAILED for {contact['email']}: {e}")
                        send_status = "failed"

                email_id = add_email(
                    campaign_id=campaign_id,
                    company_id=company_id,
                    contact_name=contact.get("name") or "",
                    contact_email=contact["email"],
                    contact_title=contact.get("title") or "",
                    subject=subject,
                    body=body,
                    send_status=send_status,
                    sent_at=sent_at,
                )

                outreach_for_company.append(
                    {
                        "email_id": email_id,
                        "contact": contact,
                        "subject": subject,
                        "status": send_status,
                        "provider": provider_result,
                    }
                )

            company_results.append(
                {
                    "company": company,
                    "contacts": contacts,
                    "outreach": outreach_for_company,
                }
            )

        update_campaign_status(campaign_id, "completed")
        logger.info(f"Campaign '{name}' finished successfully.")
    except Exception as e:
        logger.error(f"Agent execution CRASHED: {e}")
        update_campaign_status(campaign_id, "error")
        raise

    return {
        "campaign_id": campaign_id,
        "companies": company_results,
    }


def get_campaign_summary(campaign_id: int) -> Dict[str, Any]:
    campaign = get_campaign(campaign_id) or {}
    companies = list_companies_for_campaign(campaign_id)
    emails = list_emails_for_campaign(campaign_id)
    return {
        "campaign": campaign,
        "companies": companies,
        "emails": emails,
    }
