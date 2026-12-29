"""Explainable dual-profile job scoring. Scores are provisional when evidence is sparse."""

from __future__ import annotations

import re
from typing import Any

from .profiles import PROFILES, GLOBAL_PREFERENCES


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def _contains(text: str, term: str) -> bool:
    t = _norm(term)
    if not t:
        return False
    return t in text


def _coverage_score(terms: list[str], text: str, default: float = 55.0) -> tuple[float, list[str], list[str]]:
    if not terms:
        return default, [], []
    matched = [term for term in terms if _contains(text, term)]
    missing = [term for term in terms if term not in matched]
    return round(100 * len(matched) / len(terms), 1), matched, missing


def _seniority_score(job: dict[str, Any], profile: dict[str, Any]) -> float:
    title = _norm(job.get("title", ""))
    seniority = _norm(job.get("seniority", ""))
    lookup = profile.get("seniority_fit", {})
    for key, value in lookup.items():
        if _norm(key) in seniority or _norm(key) in title:
            return float(value)
    return 65.0 if not seniority else 45.0


def _location_score(job: dict[str, Any]) -> float:
    location = _norm(job.get("location", ""))
    work_mode = _norm(job.get("work_mode", ""))
    if any(x in work_mode or x in location for x in ["remoto", "remote", "home office"]):
        return 100.0
    if any(x in location for x in ["vitória da conquista", "vitoria da conquista", "salvador", "bahia"]):
        return 100.0
    if not location or "não informado" in location or "unknown" in location:
        return 50.0
    return 45.0  # Other cities require a separate relocation viability review.


def _compensation_score(job: dict[str, Any], profile: dict[str, Any], profile_id: str) -> float:
    status = _norm(job.get("salary_status", ""))
    salary_min = job.get("salary_min_brl")
    if salary_min is None or status in {"unknown", "não informado", "pendente"}:
        return 55.0
    floor = float(profile["salary_floor_brl"])
    if float(salary_min) >= floor:
        return 100.0
    if profile_id == "technology_cloud" and profile.get("internship_salary_exception") and _norm(job.get("contract_type", "")) == "estágio":
        return 80.0 if job.get("technical_relevance", False) else 60.0
    return 0.0


def _hard_blockers(job: dict[str, Any], profile: dict[str, Any]) -> list[str]:
    """Only explicit, verified legal/regulated/indispensable requirements block eligibility."""
    candidate_credentials = [
        _norm(x) for x in profile.get("education", []) + profile.get("certifications", [])
    ]
    blockers = []
    for req in job.get("hard_requirements", []) or []:
        req_text = _norm(req)
        if req_text and not any(req_text in credential or credential in req_text for credential in candidate_credentials):
            blockers.append(req)
    return blockers


def score_job(job: dict[str, Any], profile_id: str) -> dict[str, Any]:
    if profile_id not in PROFILES:
        raise ValueError(f"Perfil inválido: {profile_id}. Use technology_cloud ou administrative_commercial.")
    profile = PROFILES[profile_id]
    text = _norm(" ".join([
        job.get("title", ""), job.get("description", ""),
        " ".join(job.get("requirements", []) or []),
        " ".join(job.get("keywords", []) or [])
    ]))
    candidate_evidence = _norm(" ".join(
        profile.get("skills", []) + profile.get("experience_keywords", []) +
        profile.get("transferable_skills", []) + profile.get("education", []) +
        profile.get("certifications", []) + profile.get("experience_summary", []) +
        profile.get("education_summary", [])
    ))

    technical, tech_matched, tech_missing = _coverage_score(profile["skills"], text)
    experience, exp_matched, exp_missing = _coverage_score(profile.get("experience_keywords", []), text)

    education_requirements = job.get("education_requirements", []) or []
    if not education_requirements:
        education = 65.0
        edu_matched, edu_missing = [], []
    else:
        education, edu_matched, edu_missing = _coverage_score(education_requirements, candidate_evidence, default=0.0)

    seniority = _seniority_score(job, profile)
    requirements_list = job.get("requirements", []) or []
    if requirements_list:
        requirements, req_matched, req_missing = _coverage_score(requirements_list, candidate_evidence, default=0.0)
    else:
        requirements, req_matched, req_missing = 60.0, [], []
    location = _location_score(job)
    compensation = _compensation_score(job, profile, profile_id)

    weights = profile["weights"]
    components = {
        "technical": technical,
        "experience": experience,
        "education": education,
        "seniority": seniority,
        "requirements": requirements,
        "location": location,
        "compensation": compensation
    }
    current = round(sum(components[k] * weights[k] for k in weights) / 100, 1)

    transferables, transferable_matched, transferable_missing = _coverage_score(
        profile.get("transferable_skills", []), text, default=0.0
    )
    # Potential is a bounded uplift from demonstrated transferable skills and
    # adjacent experience; missing requirements never increase the score.
    potential_uplift = min(15.0, round((transferables / 100) * 12 + (experience / 100) * 3, 1))
    potential = min(100.0, round(current + potential_uplift, 1))

    blockers = _hard_blockers(job, profile)
    confidence = 35
    desc_len = len(job.get("description", "") or "")
    confidence += min(35, int(desc_len / 30))
    confidence += 10 if job.get("published_at") else 0
    confidence += 10 if job.get("location") else 0
    confidence += 10 if job.get("salary_status") == "disclosed" else 0
    confidence = min(100, confidence)

    return {
        "profile_id": profile_id,
        "profile_label": profile["label"],
        "current_adherence": current,
        "potential_to_win": potential,
        "potential_uplift": potential_uplift,
        "components": components,
        "weights": weights,
        "matched": {
            "technical": tech_matched,
            "experience": exp_matched,
            "education": edu_matched,
            "requirements": req_matched,
            "transferable": transferable_matched
        },
        "gaps": {
            "technical": tech_missing,
            "experience": exp_missing,
            "education": edu_missing,
            "requirements": req_missing,
            "transferable_not_observed": transferable_missing
        },
        "hard_blockers": blockers,
        "eligible": not bool(blockers),
        "confidence": confidence,
        "score_status": "preliminar" if confidence < 70 else "com evidência suficiente"
    }


def evaluate_for_all_profiles(job: dict[str, Any]) -> dict[str, Any]:
    return {profile_id: score_job(job, profile_id) for profile_id in PROFILES}


def passes_alert_threshold(scores: dict[str, Any], threshold: int | None = None) -> bool:
    threshold = int(GLOBAL_PREFERENCES["alert_threshold"]) if threshold is None else threshold
    for score in scores.values():
        if score.get("eligible") and score.get("current_adherence", 0) >= threshold:
            return True
    return False
