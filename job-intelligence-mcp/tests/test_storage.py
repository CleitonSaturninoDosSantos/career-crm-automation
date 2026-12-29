import os
import tempfile
import unittest
from job_intelligence_mcp import storage


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["JOB_INTELLIGENCE_DB"] = os.path.join(self.tmp.name, "test.sqlite3")
        storage.init_db()
        storage.save_job({"job_id":"abc123","url":"https://example.com/job/1","title":"Cloud Support","open_status":"open","source":"LinkedIn"})

    def tearDown(self):
        self.tmp.cleanup()
        os.environ.pop("JOB_INTELLIGENCE_DB", None)

    def test_job_round_trip(self):
        job = storage.get_job("abc123")
        self.assertEqual(job["title"], "Cloud Support")

    def test_job_open_status_requires_explicit_verification(self):
        updated = storage.update_job_verification("abc123", "https://example.com/job/1", "Página oficial mostra botão de candidatura ativo.", status="open")
        self.assertEqual(updated["open_status"], "open")
        self.assertEqual(storage.get_job("abc123")["open_status"], "open")

    def test_application_submission_requires_approval(self):
        with self.assertRaises(PermissionError):
            storage.upsert_application("abc123", "technology_cloud", "submitted", candidate_approved=False)

    def test_application_can_be_recorded_as_draft(self):
        app_id = storage.upsert_application("abc123", "technology_cloud", "preparing")
        self.assertGreater(app_id, 0)


if __name__ == "__main__":
    unittest.main()
