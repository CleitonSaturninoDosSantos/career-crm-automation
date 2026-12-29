import unittest
from job_intelligence_mcp.search import _open_status, build_queries, _source_for_url


class OpenStatusTests(unittest.TestCase):
    def test_apply_snippet_is_not_a_verified_open_status(self):
        status, signal, note = _open_status("Candidate-se agora para a vaga")
        self.assertEqual(status, "unverified")
        self.assertTrue(signal)
        self.assertIn("verificada", note)

    def test_closed_snippet_is_marked_closed(self):
        status, signal, _ = _open_status("Inscrições encerradas")
        self.assertEqual(status, "closed")
        self.assertFalse(signal)

    def test_linkedin_jobs_and_public_posts_are_separate_sources(self):
        queries = build_queries("technology_cloud")
        names = [name for name, _ in queries]
        self.assertIn("LinkedIn Jobs", names)
        self.assertIn("LinkedIn Public Posts", names)
        posts_query = dict(queries)["LinkedIn Public Posts"]
        self.assertIn("estamos contratando", posts_query)

    def test_linkedin_public_url_source_detection(self):
        self.assertEqual(_source_for_url("https://www.linkedin.com/jobs/view/123"), "LinkedIn Jobs")
        self.assertEqual(_source_for_url("https://www.linkedin.com/posts/company_hiring-123"), "LinkedIn Public Posts")


if __name__ == "__main__":
    unittest.main()
