"""Public-index search adapter. It never crawls LinkedIn or bypasses authentication."""

from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Any

from .profiles import PROFILES, GLOBAL_PREFERENCES

LINKEDIN_REFERENCE_URLS = {
    "jobs": os.getenv("LINKEDIN_JOBS_URL", "https://www.linkedin.com/jobs/"),
    "feed": os.getenv("LINKEDIN_FEED_URL", "https://www.linkedin.com/feed/foryou/"),
    "candidate_profile": os.getenv("CANDIDATE_LINKEDIN_PROFILE_URL", ""),
}

SOURCE_SCOPES = {
    "LinkedIn Jobs": "site:linkedin.com/jobs/view",
    "LinkedIn Public Posts": "(site:linkedin.com/posts OR site:linkedin.com/feed/update)",
    "Gupy": "site:gupy.io/jobs OR site:*.gupy.io",
    "Indeed": "site:br.indeed.com/viewjob OR site:indeed.com.br",
    "Sólides": "site:vagas.solides.com.br OR site:solides.com.br/vagas",
    "Glassdoor": "site:glassdoor.com.br/Vaga OR site:glassdoor.com/Job",
    "Carreiras": "(site:careers.* OR site:carreiras.* OR inurl:carreiras OR inurl:careers)"
}

OPEN_TERMS = ["candidate-se", "candidatar-se", "inscreva-se", "apply now", "apply", "inscrições abertas", "candidate agora"]
CLOSED_TERMS = ["vaga encerrada", "inscrições encerradas", "position filled", "no longer accepting", "job closed", "encerrada", "expirada", "não aceita mais candidaturas"]


def _request_json(url: str, headers: dict[str, str]) -> dict[str, Any]:
    req = urllib.request.Request(url, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))


def _brave_search(query: str, count: int = 20) -> list[dict[str, Any]]:
    api_key = os.getenv("BRAVE_SEARCH_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("BRAVE_SEARCH_API_KEY não configurada. Configure uma chave da API de busca pública antes de executar pesquisas.")
    endpoint = "https://api.search.brave.com/res/v1/web/search"
    params = urllib.parse.urlencode({
        "q": query,
        "count": max(1, min(count, 20)),
        "freshness": "pw",
        "country": os.getenv("JOB_SEARCH_COUNTRY", "BR"),
        "search_lang": os.getenv("JOB_SEARCH_LANGUAGE", "pt-br"),
        "text_decorations": "false",
        "spellcheck": "true"
    })
    data = _request_json(f"{endpoint}?{params}", {
        "Accept": "application/json",
        "X-Subscription-Token": api_key,
        "User-Agent": "JobIntelligenceMCP/0.1 (+public-job-search)"
    })
    return data.get("web", {}).get("results", []) or []


def _source_for_url(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    host = parsed.netloc.lower()
    path = parsed.path.lower()
    if "linkedin.com" in host:
        if "/jobs/" in path:
            return "LinkedIn Jobs"
        if "/posts/" in path or "/feed/update/" in path:
            return "LinkedIn Public Posts"
        return "LinkedIn"
    if "gupy" in host: return "Gupy"
    if "indeed" in host: return "Indeed"
    if "solides" in host: return "Sólides"
    if "glassdoor" in host: return "Glassdoor"
    return "Página de carreiras"


def _open_status(text: str) -> tuple[str, bool, str]:
    t = (text or "").lower()
    if any(term in t for term in CLOSED_TERMS):
        return "closed", False, "O resultado público contém indicação de encerramento/expiração."
    if any(term in t for term in OPEN_TERMS):
        return "unverified", True, "O snippet sugere uma chamada para candidatura, mas a página de destino ainda precisa ser verificada."
    return "unverified", False, "O snippet público não confirma se a candidatura continua aberta."


def _published_at(result: dict[str, Any]) -> str | None:
    age = result.get("age") or result.get("page_age")
    if not age:
        return None
    try:
        dt = datetime.fromisoformat(str(age).replace("Z", "+00:00"))
        return dt.astimezone(timezone.utc).isoformat()
    except ValueError:
        pass
    match = re.search(r"(\d+)\s+(day|days|dia|dias|hour|hours|hora|horas)", str(age).lower())
    if match:
        amount = int(match.group(1))
        unit = match.group(2)
        delta = timedelta(hours=amount) if unit in {"hour", "hours", "hora", "horas"} else timedelta(days=amount)
        return (datetime.now(timezone.utc) - delta).isoformat()
    return None


def _salary(text: str) -> tuple[float | None, float | None, str]:
    t = (text or "").replace(".", "").replace(",", ".")
    matches = re.findall(r"R\$\s*([0-9]{3,7}(?:\.[0-9]{1,2})?)", t, flags=re.I)
    if not matches:
        return None, None, "unknown"
    vals = []
    for m in matches:
        try: vals.append(float(m))
        except ValueError: continue
    if not vals:
        return None, None, "unknown"
    return min(vals), max(vals), "disclosed"


def _location(text: str) -> tuple[str | None, str | None]:
    t = (text or "").lower()
    if any(x in t for x in ["remoto", "remote", "home office"]):
        return "Brasil", "Remoto"
    if "vitória da conquista" in t or "vitoria da conquista" in t:
        return "Vitória da Conquista-BA", "Não informado"
    if "salvador" in t:
        return "Salvador-BA", "Não informado"
    if re.search(r"\b(?:bahia|ba)\b", t):
        return "Bahia", "Não informado"
    return None, None


def _contract_type(text: str) -> str | None:
    t = (text or "").lower()
    for term, label in [("estágio", "Estágio"), ("trainee", "Trainee"), ("jovem aprendiz", "Jovem Aprendiz"), ("pj", "PJ"), ("temporário", "Temporário"), ("freelancer", "Freelancer"), ("clt", "CLT")]:
        if term in t: return label
    return None


def _seniority(text: str) -> str | None:
    t = (text or "").lower()
    for term, label in [("estágio", "Estágio"), ("aprendiz", "Jovem Aprendiz"), ("trainee", "Trainee"), ("sênior", "Sênior"), ("senior", "Sênior"), ("pleno", "Pleno"), ("júnior", "Júnior"), ("junior", "Júnior"), ("coordenador", "Coordenador"), ("gerente", "Gerente"), ("especialista", "Especialista")]:
        if term in t: return label
    return None


def _job_id(url: str, title: str) -> str:
    return hashlib.sha256((url.strip().lower() or title.strip().lower()).encode("utf-8")).hexdigest()[:16]


def _parse_result(result: dict[str, Any], profile_id: str) -> dict[str, Any]:
    title = result.get("title", "") or "Título não identificado"
    url = result.get("url", "")
    description = result.get("description", "") or ""
    evidence = f"{title} {description}"
    status, open_signal, status_evidence = _open_status(evidence)
    location, work_mode = _location(evidence)
    salary_min, salary_max, salary_status = _salary(evidence)
    return {
        "job_id": _job_id(url, title),
        "title": title,
        "company": None,
        "description": description,
        "requirements": [],
        "keywords": [],
        "source": _source_for_url(url),
        "url": url,
        "apply_url": url,
        "published_at": _published_at(result),
        "verified_at": datetime.now(timezone.utc).isoformat(),
        "open_status": status,
        "open_signal": open_signal,
        "status_evidence": status_evidence,
        "location": location,
        "work_mode": work_mode,
        "contract_type": _contract_type(evidence),
        "seniority": _seniority(evidence),
        "salary_min_brl": salary_min,
        "salary_max_brl": salary_max,
        "salary_status": salary_status,
        "benefits": [],
        "profile_searched": profile_id,
        "raw_search_title": title,
        "raw_search_snippet": description,
        "technical_relevance": profile_id == "technology_cloud"
    }


def build_queries(profile_id: str, locations: list[str] | None = None) -> list[tuple[str, str]]:
    if profile_id not in PROFILES:
        raise ValueError("profile_id deve ser technology_cloud ou administrative_commercial")
    profile = PROFILES[profile_id]
    roles = profile["target_roles"][:8]
    locs = locations or GLOBAL_PREFERENCES["locations_priority"]
    location_text = " OR ".join(f'"{x}"' for x in locs)
    role_text = " OR ".join(f'"{x}"' for x in roles)
    queries = []
    for source, scope in SOURCE_SCOPES.items():
        if source == "LinkedIn Public Posts":
            hiring_terms = '("estamos contratando" OR "vaga aberta" OR "oportunidade" OR "hiring" OR "contrata-se")'
            queries.append((source, f"{scope} ({role_text}) ({location_text}) {hiring_terms} emprego Brasil"))
        else:
            queries.append((source, f"{scope} ({role_text}) ({location_text}) vaga emprego Brasil"))
    return queries


def search_public_jobs(profile_id: str, locations: list[str] | None = None, count_per_source: int = 15) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    seen: set[str] = set()
    for source, query in build_queries(profile_id, locations):
        for item in _brave_search(query, count=count_per_source):
            job = _parse_result(item, profile_id)
            if not job.get("url") or job["job_id"] in seen:
                continue
            seen.add(job["job_id"])
            if job["source"] == "Página de carreiras" and source != "Carreiras":
                job["source"] = source
            results.append(job)
    return results
