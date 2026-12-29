"""JOB INTELLIGENCE MCP server. Run with stdio transport for a local MCP host."""

from __future__ import annotations

import os
from typing import Any

from mcp.server.fastmcp import FastMCP

from .profiles import PROFILES, GLOBAL_PREFERENCES
from .scoring import score_job, evaluate_for_all_profiles, passes_alert_threshold
from .search import search_public_jobs, LINKEDIN_REFERENCE_URLS
from .storage import init_db, save_job, get_job as db_get_job, list_jobs as db_list_jobs, upsert_application, record_event, dashboard_metrics, update_job_verification

mcp = FastMCP("JOB INTELLIGENCE")


def _ensure_db() -> None:
    init_db()


@mcp.tool()
def list_candidate_profiles() -> dict[str, Any]:
    """Return the two separate candidate profiles and their score weights."""
    return {
        key: {
            "label": profile["label"],
            "target_roles": profile["target_roles"],
            "skills": profile["skills"],
            "weights": profile["weights"],
            "experience_summary": profile["experience_summary"],
            "education_summary": profile["education_summary"]
        }
        for key, profile in PROFILES.items()
    }


@mcp.tool()
def get_search_policy() -> dict[str, Any]:
    """Return the user's global search, compensation, location, and approval rules."""
    return {**GLOBAL_PREFERENCES, "linkedin_reference_urls": LINKEDIN_REFERENCE_URLS,
            "linkedin_access_note": "Jobs and public posts are discovered only through public search indexing. The supplied feed and candidate profile URLs are navigation/reference links; no authenticated LinkedIn account data is read."}


@mcp.tool()
def search_jobs(profile_id: str = "technology_cloud", locations: list[str] | None = None,
                only_open: bool = True, minimum_adherence: int = 0,
                max_results: int = 50) -> dict[str, Any]:
    """Search public job listings, score against one profile, and save deduplicated results.

    LinkedIn is queried through public search-engine indexing only. This tool does not
    log in, scrape private pages, bypass restrictions, or submit applications.
    """
    _ensure_db()
    if profile_id not in PROFILES:
        raise ValueError("profile_id deve ser technology_cloud ou administrative_commercial")
    if not 0 <= minimum_adherence <= 100:
        raise ValueError("minimum_adherence deve estar entre 0 e 100")
    jobs = search_public_jobs(profile_id, locations=locations)
    scored = []
    for job in jobs:
        scores = score_job(job, profile_id)
        job["scores"] = {profile_id: scores}
        job["current_adherence"] = scores["current_adherence"]
        job["potential_to_win"] = scores["potential_to_win"]
        job["score_confidence"] = scores["confidence"]
        save_job(job)
        if only_open and job.get("open_status") != "open":
            continue
        if job["current_adherence"] < minimum_adherence:
            continue
        scored.append(job)
    scored.sort(key=lambda x: (x.get("current_adherence", 0), x.get("potential_to_win", 0)), reverse=True)
    return {
        "profile": PROFILES[profile_id]["label"],
        "searched_sources": GLOBAL_PREFERENCES["search_sources"],
        "results_count": len(scored),
        "excluded_unverified_or_closed": len(jobs) - len([j for j in jobs if j.get("open_status") == "open"]),
        "results": scored[:max(1,min(max_results,100))],
        "note": "Resultados baseados em snippets públicos podem ter score preliminar. Confirme os detalhes e a disponibilidade na página oficial antes de se candidatar."
    }


@mcp.tool()
def list_saved_jobs(profile_id: str | None = None, only_open: bool = False, max_results: int = 100) -> dict[str, Any]:
    """List previously discovered jobs stored in the local SQLite database."""
    _ensure_db()
    jobs = db_list_jobs(profile_id=profile_id, open_only=only_open, limit=max_results)
    return {"count": len(jobs), "jobs": jobs}


@mcp.tool()
def get_job(job_id: str) -> dict[str, Any]:
    """Retrieve one saved job by its stable ID."""
    _ensure_db()
    job = db_get_job(job_id)
    if not job:
        raise ValueError("Vaga não encontrada")
    return job


@mcp.tool()
def mark_job_open_verified(job_id: str, verified_url: str, evidence_note: str) -> dict[str, Any]:
    """Mark a job as open only after a human verifies the official destination page."""
    _ensure_db()
    if not verified_url.startswith("https://"):
        raise ValueError("verified_url deve ser uma URL HTTPS da página oficial ou de candidatura")
    if len((evidence_note or "").strip()) < 12:
        raise ValueError("Descreva a evidência observada na página, com pelo menos 12 caracteres")
    job = update_job_verification(job_id, verified_url, evidence_note, status="open")
    return {"job_id": job_id, "open_status": job["open_status"], "verified_at": job["verified_at"],
            "verification_url": verified_url, "verification_evidence": evidence_note}


@mcp.tool()
def mark_job_closed(job_id: str, verified_url: str, evidence_note: str) -> dict[str, Any]:
    """Mark a job closed after confirming the official destination page."""
    _ensure_db()
    if not verified_url.startswith("https://"):
        raise ValueError("verified_url deve ser uma URL HTTPS da página oficial ou de candidatura")
    if len((evidence_note or "").strip()) < 12:
        raise ValueError("Descreva a evidência observada na página, com pelo menos 12 caracteres")
    job = update_job_verification(job_id, verified_url, evidence_note, status="closed")
    return {"job_id": job_id, "open_status": job["open_status"], "verified_at": job["verified_at"]}


@mcp.tool()
def score_saved_job(job_id: str) -> dict[str, Any]:
    """Evaluate one saved job against both profiles and return explainable scores."""
    _ensure_db()
    job = db_get_job(job_id)
    if not job:
        raise ValueError("Vaga não encontrada")
    scores = evaluate_for_all_profiles(job)
    return {"job_id": job_id, "title": job.get("title"), "scores": scores,
            "alert_threshold_met": passes_alert_threshold(scores)}


@mcp.tool()
def get_alert_candidates(max_results: int = 50) -> dict[str, Any]:
    """Return saved, confirmed-open jobs that reach 80% current adherence in either profile."""
    _ensure_db()
    candidates = []
    for job in db_list_jobs(open_only=True, limit=500):
        scores = evaluate_for_all_profiles(job)
        if passes_alert_threshold(scores):
            candidates.append({"job": job, "scores": scores})
    candidates.sort(key=lambda x: max(s["current_adherence"] for s in x["scores"].values()), reverse=True)
    return {"count": len(candidates), "candidates": candidates[:max(1,min(max_results,100))]}


@mcp.tool()
def prepare_application_brief(job_id: str, profile_id: str) -> dict[str, Any]:
    """Prepare evidence and tailoring guidance; it does not submit an application."""
    _ensure_db()
    job = db_get_job(job_id)
    if not job:
        raise ValueError("Vaga não encontrada")
    scores = score_job(job, profile_id)
    profile = PROFILES[profile_id]
    return {
        "job": job,
        "profile": {"label": profile["label"], "experience_summary": profile["experience_summary"],
                    "education_summary": profile["education_summary"], "skills": profile["skills"]},
        "score": scores,
        "resume_tailoring": {
            "emphasize": scores["matched"],
            "gaps_to_address_truthfully": scores["gaps"],
            "do_not_invent": True
        },
        "submission_policy": "A candidatura só pode ser enviada após aprovação explícita do candidato para esta vaga. Este MCP apenas prepara materiais."
    }


@mcp.tool()
def record_application(job_id: str, profile_id: str, status: str = "not_started",
                       resume_version: str | None = None, candidate_approved: bool = False,
                       next_action: str | None = None, deadline: str | None = None,
                       notes: str | None = None) -> dict[str, Any]:
    """Track a candidacy. Marking it as submitted requires candidate_approved=true."""
    _ensure_db()
    if not db_get_job(job_id):
        raise ValueError("A vaga precisa estar salva antes de registrar candidatura")
    application_id = upsert_application(job_id, profile_id, status, resume_version,
                                        candidate_approved, next_action, deadline, notes)
    return {"application_id": application_id, "job_id": job_id, "status": status,
            "candidate_approved": candidate_approved}


@mcp.tool()
def record_selection_event(job_id: str, event_type: str, event_date: str | None = None,
                           details: dict[str, Any] | None = None) -> dict[str, Any]:
    """Record interview, test, proposal, rejection, recruiter contact, or feedback."""
    _ensure_db()
    allowed = {"interview", "test", "proposal", "rejection", "recruiter_contact", "feedback", "status_change"}
    if event_type not in allowed:
        raise ValueError(f"event_type deve ser um destes valores: {sorted(allowed)}")
    if not db_get_job(job_id):
        raise ValueError("Vaga não encontrada")
    event_id = record_event(job_id, event_type, details or {}, event_date)
    return {"event_id": event_id, "job_id": job_id, "event_type": event_type}


@mcp.tool()
def get_career_dashboard() -> dict[str, Any]:
    """Return local career CRM metrics."""
    _ensure_db()
    return dashboard_metrics()


def main() -> None:
    _ensure_db()
    mcp.run()


if __name__ == "__main__":
    main()
