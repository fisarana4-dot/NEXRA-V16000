import unittest
from unittest.mock import Mock

from app.job_tech.global_jobs import collector


class JobsRadarTests(unittest.TestCase):
    def test_pakistan_eligibility(self):
        self.assertEqual(collector.pakistan_eligibility("Worldwide"), "YES")
        self.assertEqual(collector.pakistan_eligibility("Pakistan"), "YES")
        self.assertEqual(collector.pakistan_eligibility("US only"), "NO")
        self.assertEqual(collector.pakistan_eligibility("Remote"), "REVIEW")

    def test_normalise_links_and_dedup_id(self):
        one = collector._normalise("remotive", "Python Dev", "Acme", "Worldwide",
                                   "Build APIs", "https://example.com/job")
        two = collector._normalise("remotive", "Python Dev", "Acme", "Worldwide",
                                   "Build APIs", "https://example.com/job")
        self.assertEqual(one["id"], two["id"])
        self.assertEqual(one["job_url"], "https://example.com/job")
        self.assertEqual(one["application_url"], "")

    def test_bad_link_is_not_published(self):
        job = collector._normalise("reddit", "Hiring", job_url="javascript:alert(1)")
        self.assertEqual(job["job_url"], "")

    def test_source_failure_does_not_abort_collection(self):
        session = Mock()
        session.get.side_effect = [RuntimeError("offline"), RuntimeError("offline"),
                                   RuntimeError("offline"), RuntimeError("offline")]
        jobs, errors = collector.collect_jobs(session=session, return_errors=True)
        self.assertEqual(jobs, [])
        self.assertEqual(len(errors), 4)


if __name__ == "__main__":
    unittest.main()
