import os
import logging
from typing import Any, Dict, List, Optional

import httpx

logger = logging.getLogger("AI-Sales-Agent.ContactFinder")


APOLLO_API_KEY = os.getenv("APOLLO_API_KEY")


def _generate_pattern_emails(
    first_name: str,
    last_name: str,
    domain: str,
) -> List[str]:
    """Generates common business email patterns."""
    first = first_name.strip().lower() if first_name else ""
    last = last_name.strip().lower() if last_name else ""
    patterns = []
    if first and last:
        patterns.extend([
            f"{first}@{domain}",
            f"{first}.{last}@{domain}",
            f"{first}{last}@{domain}",
            f"{first}{last[0]}@{domain}",
            f"{first[0]}{last}@{domain}",
        ])
    elif first:
        patterns.append(f"{first}@{domain}")
    return list(dict.fromkeys(patterns)) # Unique patterns only


async def find_contacts_for_domain(
    domain: str,
    limit: int = 5,
) -> List[Dict[str, Any]]:
    """
    Finds contacts for a domain using Apollo with a fallback strategy.
    Production-grade: handles 403s, 401s, and missing data gracefully.
    """
    logger.info(f"Searching contacts for domain: {domain}")
    contacts: List[Dict[str, Any]] = []
    
    if APOLLO_API_KEY:
        headers = {
            "Content-Type": "application/json",
            "accept": "application/json",
            "Cache-Control": "no-cache",
            "X-Api-Key": APOLLO_API_KEY,
        }
        body = {"domains": [domain], "per_page": limit}

        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(
                    "https://api.apollo.io/api/v1/mixed_people/api_search",
                    headers=headers,
                    json=body,
                )
                
                if response.status_code == 200:
                    payload = response.json()
                    people = payload.get("people", []) or []
                    logger.info(f"Apollo SUCCESS: Found {len(people)} contacts for {domain}")
                    for person in people:
                        email = person.get("email")
                        if not email:
                            personal_emails = person.get("personal_emails") or []
                            if personal_emails:
                                email = personal_emails[0]
                        
                        if email:
                            contacts.append({
                                "email": email,
                                "name": f"{person.get('first_name', '')} {person.get('last_name', '')}".strip() or None,
                                "title": person.get("title"),
                                "company": (person.get("organization") or {}).get("name"),
                                "domain": domain,
                                "linkedin_url": person.get("linkedin_url"),
                                "source": "apollo",
                            })
                elif response.status_code in [401, 403]:
                    logger.warning(f"Apollo ACCESS DENIED (Status {response.status_code}). Switching to Pattern-Based Discovery...")
                else:
                    logger.error(f"Apollo API Error: {response.status_code}")
        except Exception as e:
            logger.error(f"Apollo Connection Exception: {e}")

    # Fallback Strategy: If no contacts found via Apollo (due to 403 or no results)
    if not contacts:
        logger.info(f"Executing Pattern-Based Fallback for: {domain}")
        # Optimized for Pakistani Tech Companies & Global Standards
        # Prioritize 'careers' and 'jobs' which are most common in Pakistan
        fallbacks = [
            "careers", 
            "jobs", 
            "hr", 
            "recruitment", 
            "people",
            "join",
            "interns",
            "campus"
        ]
        
        # Domain-specific overrides for known companies
        if "systemsltd" in domain: fallbacks = ["careers", "talent", "campus"]
        if "netsol" in domain: fallbacks = ["careers", "hr"]
        if "10pearls" in domain: fallbacks = ["jobs", "careers"]
        if "afiniti" in domain: fallbacks = ["careers", "recruiting"] # 'talent' bounced
        
        for role in fallbacks:
            contacts.append({
                "email": f"{role}@{domain}",
                "name": f"{role.capitalize()} Team",
                "title": "Recruitment",
                "company": domain.split('.')[0].capitalize(),
                "domain": domain,
                "linkedin_url": None,
                "source": "fallback_pattern",
            })

    return contacts[:limit]


def extract_domain_from_url(url: str) -> Optional[str]:
    if not url:
        return None
    without_scheme = url.split("://", 1)[-1]
    host = without_scheme.split("/", 1)[0]
    if ":" in host:
        host = host.split(":", 1)[0]
    if host.startswith("www."):
        host = host[4:]
    return host or None
