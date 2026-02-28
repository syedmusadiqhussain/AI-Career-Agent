import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "sales_agent.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            status TEXT,
            created_at TEXT,
            config_json TEXT
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id INTEGER,
            name TEXT,
            domain TEXT,
            industry TEXT,
            city TEXT,
            status TEXT,
            created_at TEXT,
            FOREIGN KEY(campaign_id) REFERENCES campaigns(id)
        )
        """
    )

    cursor.execute("DROP TABLE IF EXISTS emails")

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id INTEGER,
            company_id INTEGER,
            contact_name TEXT,
            contact_email TEXT,
            contact_title TEXT,
            subject TEXT,
            body TEXT,
            send_status TEXT,
            sent_at TEXT,
            created_at TEXT,
            FOREIGN KEY(campaign_id) REFERENCES campaigns(id),
            FOREIGN KEY(company_id) REFERENCES companies(id)
        )
        """
    )

    conn.commit()
    conn.close()


def _now() -> str:
    return datetime.utcnow().isoformat()


def create_campaign(name: str, status: str, config_json: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO campaigns (name, status, created_at, config_json)
        VALUES (?, ?, ?, ?)
        """,
        (name, status, _now(), config_json),
    )
    conn.commit()
    cid = cursor.lastrowid
    conn.close()
    return int(cid)


def update_campaign_status(campaign_id: int, status: str) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE campaigns SET status = ? WHERE id = ?",
        (status, campaign_id),
    )
    conn.commit()
    conn.close()


def list_campaigns() -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM campaigns ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_campaign(campaign_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM campaigns WHERE id = ?", (campaign_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def add_company(
    campaign_id: int,
    name: str,
    domain: str,
    industry: str,
    city: str,
    status: str,
) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO companies (campaign_id, name, domain, industry, city, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (campaign_id, name, domain, industry, city, status, _now()),
    )
    conn.commit()
    cid = cursor.lastrowid
    conn.close()
    return int(cid)


def list_companies_for_campaign(campaign_id: int) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM companies WHERE campaign_id = ? ORDER BY created_at DESC",
        (campaign_id,),
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_email(
    campaign_id: int,
    company_id: int,
    contact_name: str,
    contact_email: str,
    contact_title: str,
    subject: str,
    body: str,
    send_status: str,
    sent_at: Optional[str],
) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO emails (
            campaign_id,
            company_id,
            contact_name,
            contact_email,
            contact_title,
            subject,
            body,
            send_status,
            sent_at,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            campaign_id,
            company_id,
            contact_name,
            contact_email,
            contact_title,
            subject,
            body,
            send_status,
            sent_at,
            _now(),
        ),
    )
    conn.commit()
    eid = cursor.lastrowid
    conn.close()
    return int(eid)


def list_emails_for_campaign(campaign_id: int) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM emails WHERE campaign_id = ? ORDER BY created_at DESC",
        (campaign_id,),
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_stats() -> Dict[str, Any]:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) AS c FROM companies")
    companies_count = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) AS c FROM emails")
    emails_count = cursor.fetchone()["c"]

    cursor.execute(
        "SELECT COUNT(*) AS c FROM emails WHERE send_status = 'sent'"
    )
    emails_sent = cursor.fetchone()["c"]

    conn.close()

    return {
        "companies": int(companies_count),
        "emails": int(emails_count),
        "emails_sent": int(emails_sent),
    }
