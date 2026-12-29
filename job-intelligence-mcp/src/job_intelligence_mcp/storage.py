"""SQLite persistence for jobs and career pipeline events."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def db_path() -> str:
    path = os.getenv("JOB_INTELLIGENCE_DB", "./data/job_intelligence.sqlite3")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return path


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(db_path())
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY,
            url TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            company TEXT,
            source TEXT,
            open_status TEXT,
            published_at TEXT,
            verified_at TEXT,
            payload_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS applications (
            application_id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT NOT NULL,
            profile_id TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'not_started',
            resume_version TEXT,
            candidate_approved INTEGER NOT NULL DEFAULT 0,
            next_action TEXT,
            deadline TEXT,
            notes TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(job_id) REFERENCES jobs(job_id)
        );
        CREATE TABLE IF NOT EXISTS application_events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            event_date TEXT,
            payload_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(job_id) REFERENCES jobs(job_id)
        );
        CREATE INDEX IF NOT EXISTS idx_jobs_open ON jobs(open_status);
        CREATE INDEX IF NOT EXISTS idx_jobs_published ON jobs(published_at);
        CREATE INDEX IF NOT EXISTS idx_apps_job ON applications(job_id);
        """)


def save_job(job: dict[str, Any]) -> None:
    now = datetime.now(timezone.utc).isoformat()
    url = job.get("url") or f"urn:job:{job['job_id']}"
    with connect() as conn:
        conn.execute("""
        INSERT INTO jobs(job_id,url,title,company,source,open_status,published_at,verified_at,payload_json,created_at,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)
        ON CONFLICT(job_id) DO UPDATE SET
            url=excluded.url,title=excluded.title,company=excluded.company,source=excluded.source,
            open_status=excluded.open_status,published_at=COALESCE(excluded.published_at,jobs.published_at),
            verified_at=excluded.verified_at,payload_json=excluded.payload_json,updated_at=excluded.updated_at
        """, (job["job_id"],url,job.get("title",""),job.get("company"),job.get("source"),job.get("open_status"),job.get("published_at"),job.get("verified_at"),json.dumps(job,ensure_ascii=False),now,now))


def get_job(job_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT payload_json FROM jobs WHERE job_id=?", (job_id,)).fetchone()
    return json.loads(row["payload_json"]) if row else None


def list_jobs(profile_id: str | None = None, open_only: bool = False, limit: int = 100) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT payload_json FROM jobs ORDER BY updated_at DESC LIMIT ?", (max(1,min(limit,500)),)).fetchall()
    jobs = [json.loads(row["payload_json"]) for row in rows]
    if profile_id:
        jobs = [j for j in jobs if j.get("profile_searched") == profile_id]
    if open_only:
        jobs = [j for j in jobs if j.get("open_status") == "open"]
    return jobs


def upsert_application(job_id: str, profile_id: str, status: str, resume_version: str | None = None,
                       candidate_approved: bool = False, next_action: str | None = None,
                       deadline: str | None = None, notes: str | None = None) -> int:
    status = status.strip().lower()
    if status in {"submitted", "enviada", "enviado", "submitted_to_employer"} and not candidate_approved:
        raise PermissionError("Envio não autorizado: a aprovação explícita do candidato é obrigatória para cada vaga.")
    now = datetime.now(timezone.utc).isoformat()
    with connect() as conn:
        cur = conn.execute("""
        INSERT INTO applications(job_id,profile_id,status,resume_version,candidate_approved,next_action,deadline,notes,created_at,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?,?)
        """, (job_id,profile_id,status,resume_version,int(candidate_approved),next_action,deadline,notes,now,now))
        return int(cur.lastrowid)


def record_event(job_id: str, event_type: str, payload: dict[str, Any], event_date: str | None = None) -> int:
    now = datetime.now(timezone.utc).isoformat()
    with connect() as conn:
        cur = conn.execute("INSERT INTO application_events(job_id,event_type,event_date,payload_json,created_at) VALUES(?,?,?,?,?)",
                            (job_id,event_type,event_date,json.dumps(payload,ensure_ascii=False),now))
        return int(cur.lastrowid)


def dashboard_metrics() -> dict[str, Any]:
    with connect() as conn:
        jobs = conn.execute("SELECT COUNT(*) AS total, SUM(CASE WHEN open_status='open' THEN 1 ELSE 0 END) AS open_count FROM jobs").fetchone()
        apps = conn.execute("SELECT COUNT(*) AS total FROM applications").fetchone()
        events = conn.execute("SELECT event_type, COUNT(*) AS total FROM application_events GROUP BY event_type").fetchall()
    return {
        "jobs_total": int(jobs["total"] or 0),
        "jobs_open": int(jobs["open_count"] or 0),
        "applications_total": int(apps["total"] or 0),
        "events": {row["event_type"]: int(row["total"]) for row in events}
    }


def update_job_verification(job_id: str, verified_url: str, evidence_note: str, status: str = "open") -> dict[str, Any]:
    if status not in {"open", "closed"}:
        raise ValueError("status deve ser open ou closed")
    job = get_job(job_id)
    if not job:
        raise ValueError("Vaga não encontrada")
    now = datetime.now(timezone.utc).isoformat()
    job["open_status"] = status
    job["verified_at"] = now
    job["verification_url"] = verified_url
    job["verification_evidence"] = evidence_note
    with connect() as conn:
        conn.execute("UPDATE jobs SET open_status=?,verified_at=?,payload_json=?,updated_at=? WHERE job_id=?",
                     (status, now, json.dumps(job, ensure_ascii=False), now, job_id))
    return job
