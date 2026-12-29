"""Run from the project directory. No network or permanent database required."""
from pathlib import Path
import os
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from job_intelligence_mcp import scoring, storage
from job_intelligence_mcp.search import _parse_result


def demo():
    listing = {"title": "Cloud Support", "url": "https://example.org/jobs/1042",
               "description": "AWS e suporte a incidentes. Remoto. Candidate-se agora."}
    job = _parse_result(listing, "technology_cloud")
    job["requirements"] = ["AWS", "Kubernetes avançado"]
    storage.init_db()
    storage.save_job(job)
    storage.save_job(job)
    print("Vagas após duas leituras:", storage.dashboard_metrics()["jobs_total"])
    print("Disponibilidade:", job["open_status"])
    result = scoring.score_job(job, "technology_cloud")
    print("Correspondências:", result["matched"]["requirements"])
    print("Lacunas:", result["gaps"]["requirements"])
    try:
        storage.upsert_application(job["job_id"], "technology_cloud", "submitted")
    except PermissionError:
        print("Registro de envio sem confirmação bloqueado.")
    print("Candidaturas registradas:", storage.dashboard_metrics()["applications_total"])


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        os.environ["JOB_INTELLIGENCE_DB"] = str(Path(folder) / "demo.sqlite3")
        demo()
