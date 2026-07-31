import unittest
from unittest.mock import patch, mock_open, MagicMock
from src.web_recon import WebsiteScanner
import os

class TestWebsiteScanner(unittest.TestCase):
    def setUp(self):
        self.url = "http://example.com"
        self.scanner = WebsiteScanner(self.url)

    def test_is_valid_url(self):
        self.assertTrue(self.scanner.is_valid_url("http://example.com"))
        self.assertFalse(self.scanner.is_valid_url("javascript:void(0)"))

    def test_get_absolute_url(self):
        rel_url = "/contact"
        abs_url = self.scanner.get_absolute_url(rel_url)
        self.assertEqual(abs_url, "http://example.com/contact")

    def test_extract_contacts(self):
        test_text = """
        Contact us at test@example.com or +1 (123) 456-7890
        Or support@example.org
        """
        self.scanner.extract_contacts(test_text)
        self.assertIn("test@example.com", self.scanner.contacts["emails"])
        self.assertIn("support@example.org", self.scanner.contacts["emails"])
        self.assertIn("+1 (123) 456-7890", self.scanner.contacts["phones"])

    @patch("src.web_recon.requests.Session.get")
    def test_scan_webpage_success(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "Email: admin@example.com"
        mock_get.return_value = mock_response

        content = self.scanner.scan_webpage("http://example.com")
        self.assertIn("admin@example.com", self.scanner.contacts["emails"])
        self.assertEqual(content, "Email: admin@example.com")

    @patch("src.web_recon.requests.Session.get", side_effect=Exception("Timeout"))
    def test_scan_webpage_failure(self, mock_get):
        result = self.scanner.scan_webpage("http://fail.com")
        self.assertIsNone(result)

    @patch("builtins.open", new_callable=mock_open, read_data="Email: local@example.com")
    @patch("os.path.isfile", return_value=True)
    @patch("glob.glob", return_value=["test.html"])
    def test_scan_local_directory(self, mock_glob, mock_isfile, mock_file):
        test_path = "some/local/path"
        self.scanner.scan_local_directory(test_path)
        self.assertIn("local@example.com", self.scanner.contacts["emails"])
        self.assertIn("html", self.scanner.file_types)

    def test_generate_text_report(self):
        self.scanner.contacts["emails"].add("someone@example.com")
        self.scanner.all_urls.add("http://example.com/about")
        report = self.scanner.generate_report("text")
        self.assertIn("someone@example.com", report)
        self.assertIn("http://example.com/about", report)

    def test_generate_json_report(self):
        self.scanner.contacts["emails"].add("someone@example.com")
        report = self.scanner.generate_report("json")
        self.assertIn('"someone@example.com"', report)
        self.assertIn('"contacts"', report)
        self.assertIn('"urls"', report)

if __name__ == '__main__':
    unittest.main()
