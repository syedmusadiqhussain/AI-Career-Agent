import logging
import sys
from pathlib import Path
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env", override=False)

log_dir = BASE_DIR / "logs"
log_dir.mkdir(parents=True, exist_ok=True)
log_file = log_dir / "backend.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(log_file, encoding="utf-8"),
    ],
    force=True,
)
logger = logging.getLogger("AI-Sales-Agent")

from . import agent
from .database import get_stats, init_db, list_campaigns, list_emails_for_campaign


class CampaignCreateRequest(BaseModel):
    name: Optional[str] = None
    keywords: str
    sender_name: str
    sender_role: str
    value_prop: str
    max_companies: int = 10
    contacts_per_company: int = 2
    dry_run: bool = True


app = FastAPI(title="AI Sales Agent")

# Middleware for real-time request logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Incoming Request: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(f"Response Status: {response.status_code}")
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event() -> None:
    logger.info("Initializing Database...")
    init_db()
    logger.info("Backend Server Started and Listening on http://localhost:8000")


@app.get("/")
def root_redirect():
    return RedirectResponse(url="/frontend/dashboard.html")


@app.get("/health")
def health() -> Dict[str, Any]:
    return {"status": "ok"}


@app.post("/campaigns")
async def run_campaign_endpoint(config: Dict[str, Any]) -> Dict[str, Any]:
    return await agent.run_agent(config)


@app.get("/campaigns")
def list_campaigns_endpoint() -> Dict[str, Any]:
    return {"items": list_campaigns()}


@app.get("/campaigns/{campaign_id}")
def get_campaign_endpoint(campaign_id: int) -> Dict[str, Any]:
    return agent.get_campaign_summary(campaign_id)


@app.get("/campaigns/{campaign_id}/results")
def get_campaign_results_endpoint(campaign_id: int) -> Dict[str, Any]:
    emails = list_emails_for_campaign(campaign_id)
    return {"items": emails}


@app.get("/dashboard")
def dashboard_endpoint(limit: int = 10) -> Dict[str, Any]:
    # Returns the latest campaign as "items" to satisfy the current UI structure
    campaigns = list_campaigns()
    if not campaigns:
        return {"items": []}

    latest_campaign = campaigns[0]
    summary = agent.get_campaign_summary(latest_campaign["id"])
    
    # Map the summary into the "items" structure the UI expects
    # Each item represents a company in the campaign
    items = []
    for company in summary.get("companies", []):
        company_id = company["id"]
        company_emails = [e for e in summary.get("emails", []) if e["company_id"] == company_id]
        
        items.append({
            "job": company,
            "contacts": [], # Contacts are not stored separately anymore, just email info
            "emails": company_emails
        })
        
    return {"items": items}


frontend_dir = BASE_DIR / "frontend"
if frontend_dir.exists():
    app.mount(
        "/frontend",
        StaticFiles(directory=str(frontend_dir), html=True),
        name="frontend",
    )
