"""Offline exercises using a fresh database and no API key."""
from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory
import os
from job_intelligence_mcp import search, storage, scoring


class PublicExampleTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        env = patch.dict(os.environ, {"JOB_INTELLIGENCE_DB": folder.name + "/sample.sqlite3",
                                      "BRAVE_SEARCH_API_KEY": ""})
        env.start()
        self.addCleanup(env.stop)
        storage.init_db()

    def test_no_key_no_request(self):
        with patch.object(search, "_request_json") as fetch:
            with self.assertRaises(RuntimeError):
                search.search_public_jobs("technology_cloud")
            fetch.assert_not_called()

    def test_two_sources_one_url_one_job(self):
        first = {"title": "Cloud Support", "url": "https://example.org/jobs/1042",
                 "description": "Candidate-se agora"}
        with patch.object(search, "_brave_search", return_value=[first, first]):
            jobs = search.search_public_jobs("technology_cloud")
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]["open_status"], "unverified")
        storage.save_job(jobs[0])
        storage.save_job(jobs[0])
        self.assertEqual(storage.dashboard_metrics()["jobs_total"], 1)
        self.assertEqual(storage.dashboard_metrics()["jobs_open"], 0)

    def test_location_word_boundary(self):
        self.assertNotEqual(search._location("trabalho em banco")[0], "Bahia")
        self.assertEqual(search._location("Vaga em BA")[0], "Bahia")

    def test_status_spacing(self):
        with self.assertRaises(PermissionError):
            storage.upsert_application("x","technology_cloud","  SUBMITTED  ")

    def test_zero_threshold(self):
        self.assertTrue(scoring.passes_alert_threshold(
            {"a": {"eligible": True, "current_adherence": 0}}, threshold=0))
