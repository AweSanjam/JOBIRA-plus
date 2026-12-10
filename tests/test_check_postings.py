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
