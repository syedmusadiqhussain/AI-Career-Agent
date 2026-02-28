import os
import logging
from typing import Any, Dict, List, Optional, Set

import httpx

logger = logging.getLogger("AI-JOBS-Agent.Scraper")


JSEARCH_API_KEY = os.getenv("JSEARCH_API_KEY")
JSEARCH_API_HOST = os.getenv("JSEARCH_API_HOST", "jsearch.p.rapidapi.com")


def _extract_domain(url: str) -> Optional[str]:
    if not url:
        return None
    without_scheme = url.split("://", 1)[-1]
    host = without_scheme.split("/", 1)[0]
    if ":" in host:
        host = host.split(":", 1)[0]
    if host.startswith("www."):
        host = host[4:]
    return host or None


async def _fetch_jsearch_companies(
    query: str,
    num_pages: int,
    date_posted: str,
) -> List[Dict[str, Any]]:
    logger.info(f"Initiating JSearch for: '{query}'")
    if not JSEARCH_API_KEY:
        logger.error("JSearch API Key missing in environment")
        return []

    headers = {
        "x-rapidapi-key": JSEARCH_API_KEY,
        "x-rapidapi-host": JSEARCH_API_HOST,
    }

    companies: List[Dict[str, Any]] = []
    seen_domains: Set[str] = set()

    async with httpx.AsyncClient(timeout=20) as client:
        for page in range(1, num_pages + 1):
            try:
                response = await client.get(
                    "https://jsearch.p.rapidapi.com/search",
                    headers=headers,
                    params={
                        "query": query,
                        "page": page,
                        "num_pages": 1,
                        "date_posted": date_posted,
                    },
                )
                
                if response.status_code == 200:
                    payload = response.json()
                    data = payload.get("data", [])
                    logger.info(f"JSearch SUCCESS: Found {len(data)} results on page {page}")
                    for item in data:
                        website = item.get("employer_website") or item.get("job_apply_link") or ""
                        domain = _extract_domain(website) or ""
                        
                        if domain in ["linkedin.com", "indeed.com", "glassdoor.com", "ziprecruiter.com", "remotive.com"]:
                            domain = ""

                        if not domain or domain in seen_domains:
                            continue
                        seen_domains.add(domain)

                        companies.append({
                            "name": item.get("employer_name") or domain,
                            "domain": domain,
                            "city": item.get("job_city") or "",
                            "country": item.get("job_country") or "",
                            "industry": item.get("employer_industry") or "",
                        })
                elif response.status_code == 429:
                    logger.warning(f"JSearch RATE LIMIT EXCEEDED (429).")
                    break
                elif response.status_code in [401, 403]:
                    logger.warning(f"JSearch ACCESS DENIED (Status {response.status_code}). Triggering fallback sequence...")
                    break
                else:
                    logger.error(f"JSearch API Error: {response.status_code} - {response.text}")
            except Exception as e:
                logger.error(f"JSearch Connection Exception: {e}")
                break

    return companies


async def _fetch_remotive_companies(
    query: str,
) -> List[Dict[str, Any]]:
    logger.info(f"Initiating Remotive Fallback Search for: '{query}'")
    companies: List[Dict[str, Any]] = []
    seen_domains: Set[str] = set()

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get("https://remotive.com/api/remote-jobs", params={"search": query})
            if response.status_code == 200:
                payload = response.json()
                jobs = payload.get("jobs", [])
                logger.info(f"Remotive SUCCESS: Found {len(jobs)} total jobs")
                for item in jobs:
                    company_name = item.get("company_name") or ""
                    domain = _extract_domain(item.get("company_logo_url") or "") or ""
                    
                    if not domain or domain == "remotive.com":
                        sanitized = "".join(e for e in company_name if e.isalnum()).lower()
                        if sanitized:
                            domain = f"{sanitized}.com"
                    
                    if not domain or domain in seen_domains:
                        continue
                    seen_domains.add(domain)

                    companies.append({
                        "name": company_name or domain,
                        "domain": domain,
                        "city": item.get("candidate_required_location") or "",
                        "country": "",
                        "industry": item.get("job_type") or "",
                    })
            else:
                logger.error(f"Remotive API Error: {response.status_code}")
    except Exception as e:
        logger.error(f"Remotive Exception: {e}")

    return companies


async def find_hiring_companies(
    keywords: str,
    max_companies: int = 20,
) -> List[Dict[str, Any]]:
    query = keywords.strip()
    if not query:
        return []

    print(f"Starting discovery for: {query}")
    companies: List[Dict[str, Any]] = []

    # 1. Try JSearch
    companies = await _fetch_jsearch_companies(query=query, num_pages=1, date_posted="month")

    # 2. If 0 results, try Remotive with just keywords
    if not companies:
        base_query = query
        if " in " in query:
            base_query = query.split(" in ")[0]
        
        logger.info(f"Falling back to Remotive with: {base_query}")
        companies = await _fetch_remotive_companies(query=base_query)

    # 3. Final fallback: If still 0, try JSearch without location
    # Note: If JSearch is 429/403, this will also fail, but we keep it for logic completeness.
    # We add a small delay to respect rate limits if we are retrying.
    if not companies and " in " in query:
        base_query = query.split(" in ")[0]
        logger.info(f"Falling back to JSearch with base query: {base_query}")
        import asyncio
        await asyncio.sleep(2.0)
        companies = await _fetch_jsearch_companies(query=base_query, num_pages=1, date_posted="month")

    # 4. Pakistan-Specific Fallback: If still 0 and searching for Pakistan, use a curated list
    if not companies and "pakistan" in query.lower():
        logger.info("Using expanded curated fallback list for Pakistan AI companies.")
        companies = [
            # Top Tier (Public/Large)
            {"name": "Systems Limited", "domain": "systemsltd.com", "city": "Lahore", "country": "Pakistan", "industry": "IT Services"},
            {"name": "NetSol Technologies", "domain": "netsoltech.com", "city": "Lahore", "country": "Pakistan", "industry": "IT Solutions"},
            {"name": "10Pearls", "domain": "10pearls.com", "city": "Karachi", "country": "Pakistan", "industry": "Software Development"},
            {"name": "Arbisoft", "domain": "arbisoft.com", "city": "Lahore", "country": "Pakistan", "industry": "Software Engineering"},
            {"name": "Afiniti", "domain": "afiniti.com", "city": "Karachi", "country": "Pakistan", "industry": "Artificial Intelligence"},
            
            # AI & Data Focus
            {"name": "Folio3", "domain": "folio3.com", "city": "Karachi", "country": "Pakistan", "industry": "AI Solutions"},
            {"name": "Motive", "domain": "gomotive.com", "city": "Islamabad", "country": "Pakistan", "industry": "IoT & AI"},
            {"name": "S&P Global Pakistan", "domain": "spglobal.com", "city": "Islamabad", "country": "Pakistan", "industry": "Data Analytics"},
            {"name": "Tkxel", "domain": "tkxel.com", "city": "Lahore", "country": "Pakistan", "industry": "Software Development"},
            {"name": "CureMD", "domain": "curemd.com", "city": "Lahore", "country": "Pakistan", "industry": "HealthTech"},
            
            # Startups & Product Companies
            {"name": "Educative", "domain": "educative.io", "city": "Lahore", "country": "Pakistan", "industry": "EdTech"},
            {"name": "Confiz", "domain": "confiz.com", "city": "Lahore", "country": "Pakistan", "industry": "Retail Tech"},
            {"name": "VentureDive", "domain": "venturedive.com", "city": "Lahore", "country": "Pakistan", "industry": "Mobility & Tech"},
            {"name": "Careem", "domain": "careem.com", "city": "Karachi", "country": "Pakistan", "industry": "Tech"},
            {"name": "Sastaticket", "domain": "sastaticket.pk", "city": "Karachi", "country": "Pakistan", "industry": "Travel Tech"},
            
            # Software Houses
            {"name": "Contour Software", "domain": "contour-software.com", "city": "Karachi", "country": "Pakistan", "industry": "IT Services"},
            {"name": "i2c Inc.", "domain": "i2cinc.com", "city": "Lahore", "country": "Pakistan", "industry": "FinTech"},
            {"name": "Jazz (Digital)", "domain": "jazz.com.pk", "city": "Islamabad", "country": "Pakistan", "industry": "Telecom/Tech"},
            {"name": "Telenor Pakistan (Digital)", "domain": "telenor.com.pk", "city": "Islamabad", "country": "Pakistan", "industry": "Telecom/Tech"},
            {"name": "Zong CMPak (Digital)", "domain": "zong.com.pk", "city": "Islamabad", "country": "Pakistan", "industry": "Telecom/Tech"},
        ]
        # Filter by keyword relevance if needed, or return all for broad outreach
        logger.info(f"Loaded {len(companies)} top tech companies in Pakistan for outreach.")

    return companies[:max_companies]
