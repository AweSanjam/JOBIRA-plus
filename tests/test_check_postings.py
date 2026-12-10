import unittest
from tools.check_postings import classify_response


class ClassifyResponse(unittest.TestCase):
    def test_404_is_closed(self):
        self.assertEqual(classify_response(404, ""), "closed")

    def test_410_is_closed(self):
        self.assertEqual(classify_response(410, ""), "closed")

    def test_expired_phrase_is_closed(self):
        self.assertEqual(classify_response(200, "Sorry, this job has expired."), "closed")

    def test_live_page_is_open(self):
        self.assertEqual(classify_response(200, "Apply now. Responsibilities..."), "open")

    def test_server_error_is_unknown(self):
        self.assertEqual(classify_response(503, ""), "unknown")


if __name__ == "__main__":
    unittest.main()


class TrackerHeaders(unittest.TestCase):
    def test_jobira_headers_are_read(self):
        import csv, io
        from tools.check_postings import _field
        row = next(csv.DictReader(io.StringIO("Company,Job Title,Status,Job URL\nAcme,Clerk,Queued for Auto-Apply,https://x\n")))
        self.assertEqual(_field(row, "status"), "Queued for Auto-Apply")
        self.assertEqual(_field(row, "url"), "https://x")
        self.assertEqual(_field(row, "role"), "Clerk")

    def test_upstream_headers_are_read(self):
        import csv, io
        from tools.check_postings import _field
        row = next(csv.DictReader(io.StringIO("company,role,status,job_url\nAcme,Clerk,queued,https://x\n")))
        self.assertEqual(_field(row, "url"), "https://x")


class UrlCell(unittest.TestCase):
    def test_note_after_url_is_stripped(self):
        from tools.check_postings import _first_url
        cell = "https://x.example/job-redirect (ZipRecruiter listing: Pet Valu, posted 2 days)"
        self.assertEqual(_first_url(cell), "https://x.example/job-redirect")

    def test_no_url_returns_empty(self):
        from tools.check_postings import _first_url
        self.assertEqual(_first_url("n/a"), "")

    def test_malformed_url_is_unknown_not_crash(self):
        from unittest import mock
        from tools.check_postings import check_url
        with mock.patch("urllib.request.urlopen", side_effect=ValueError("bad")):
            self.assertEqual(check_url("https://ok.example/x"), "unknown")
