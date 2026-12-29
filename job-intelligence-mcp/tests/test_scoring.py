import unittest
from job_intelligence_mcp.profiles import PROFILES
from job_intelligence_mcp.scoring import score_job, evaluate_for_all_profiles, passes_alert_threshold


class ScoringTests(unittest.TestCase):
    def test_weights_sum_to_100(self):
        for profile in PROFILES.values():
            self.assertEqual(sum(profile["weights"].values()), 100)

    def test_cloud_job_is_scored_for_cloud_profile(self):
        job = {
            "title": "Estágio Cloud AWS",
            "description": "Atuação com AWS EC2, VPC, Security Groups, S3, CloudWatch, troubleshooting e suporte N1. Remoto.",
            "requirements": ["AWS", "EC2", "VPC"],
            "location": "Brasil",
            "work_mode": "Remoto",
            "contract_type": "Estágio",
            "salary_status": "unknown",
            "technical_relevance": True
        }
        result = score_job(job, "technology_cloud")
        self.assertGreater(result["current_adherence"], 0)
        self.assertEqual(result["profile_id"], "technology_cloud")
        self.assertTrue(result["eligible"])

    def test_requirements_are_compared_to_candidate_evidence(self):
        job = {
            "title": "Cloud Support",
            "description": "Vaga de suporte em nuvem.",
            "requirements": ["AWS", "Kubernetes avançado"],
            "location": "Remoto"
        }
        result = score_job(job, "technology_cloud")
        self.assertIn("AWS", result["matched"]["requirements"])
        self.assertIn("Kubernetes avançado", result["gaps"]["requirements"])
        self.assertLess(result["components"]["requirements"], 100)

    def test_explicit_hard_requirement_blocks_eligibility(self):
        job = {
            "title": "Analista",
            "description": "Vaga pública",
            "hard_requirements": ["Registro profissional obrigatório em conselho regulador"],
            "requirements": []
        }
        result = score_job(job, "administrative_commercial")
        self.assertFalse(result["eligible"])
        self.assertTrue(result["hard_blockers"])

    def test_both_profiles_are_evaluated_separately(self):
        result = evaluate_for_all_profiles({"title": "Assistente administrativo", "description": "Excel, CRM e relatórios"})
        self.assertIn("technology_cloud", result)
        self.assertIn("administrative_commercial", result)

    def test_alert_requires_eligible_profile_at_threshold(self):
        self.assertFalse(passes_alert_threshold({"a": {"eligible": False, "current_adherence": 99}}))


if __name__ == "__main__":
    unittest.main()
