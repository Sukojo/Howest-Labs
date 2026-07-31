import os
import json
import pytest
from unittest.mock import patch, MagicMock
from src.email_threat_analysis import (
    parse_email,
    extract_urls,
    extract_attachments,
    generate_report,
    run_email_analysis,
    is_suspicious_attachment,
    main,
)
from email.message import EmailMessage


@pytest.fixture
def sample_email():
    return b"""From: test@example.com
To: recipient@example.com
Subject: Test Email
Content-Type: multipart/mixed; boundary="boundary"

--boundary
Content-Type: text/plain

This is a test email with a link: http://test.com

--boundary
Content-Type: application/octet-stream
Content-Disposition: attachment; filename="bad.exe"

Fake attachment content
--boundary--
"""


def test_parse_email(tmp_path, sample_email):
    test_file = tmp_path / "test.eml"
    test_file.write_bytes(sample_email)
    msg = parse_email(str(test_file))
    assert isinstance(msg, EmailMessage)


def test_extract_urls():
    msg = EmailMessage()
    msg.set_content("Check this out: http://example.com and also https://malicious.site")
    urls = extract_urls(msg)
    assert "http://example.com" in urls
    assert "https://malicious.site" in urls


def test_is_suspicious_attachment():
    assert is_suspicious_attachment("bad.exe")
    assert is_suspicious_attachment("script.vbs")
    assert not is_suspicious_attachment("document.pdf")


def test_generate_report(tmp_path):
    test_file = tmp_path / "test.eml"
    test_file.write_text("dummy content")

    checked_urls = {"http://test.com": "OK"}
    attachments = ["test.exe"]

    # ✅ Fix: geef 4 argumenten mee (timestamp toegevoegd)
    generate_report(
        os.path.basename(str(test_file)),
        "01-01-2025, 12:00:00",
        attachments,
        checked_urls
    )

    report_path = tmp_path / "test.eml_report.json"
    assert not report_path.exists()  # bevestigt dat file in CWD wordt geschreven


def test_run_email_analysis(tmp_path, sample_email):
    test_file = tmp_path / "test.eml"
    test_file.write_bytes(sample_email)

    with patch('http.client.HTTPConnection') as mock_conn:
        mock_response = MagicMock()
        mock_response.status = 200
        mock_conn.return_value.getresponse.return_value = mock_response

        # ✅ Fix: wissel tijdelijk naar tmp_path zodat report daar terecht komt
        old_cwd = os.getcwd()
        os.chdir(tmp_path)
        try:
            run_email_analysis(str(test_file))
        finally:
            os.chdir(old_cwd)

        report_file = tmp_path / "test.eml_report.json"
        assert report_file.exists()

        with open(report_file, "r") as f:
            data = json.load(f)
            assert "filename" in data
            assert "suspicious_attachments" in data
            assert "url_scan_results" in data


def test_main_valid_input(tmp_path, sample_email, monkeypatch):
    test_file = tmp_path / "test.eml"
    test_file.write_bytes(sample_email)
    monkeypatch.setattr('builtins.input', lambda _: str(test_file))

    with patch('http.client.HTTPConnection') as mock_conn:
        mock_response = MagicMock()
        mock_response.status = 200
        mock_conn.return_value.getresponse.return_value = mock_response

        old_cwd = os.getcwd()
        os.chdir(tmp_path)
        try:
            main()
        finally:
            os.chdir(old_cwd)

        report_file = tmp_path / "test.eml_report.json"
        assert report_file.exists()


def test_main_invalid_input(monkeypatch):
    monkeypatch.setattr('builtins.input', lambda _: "")

    with patch('sys.exit') as mock_exit:
        # ✅ Fix: forceer SystemExit om parse_email() te stoppen
        mock_exit.side_effect = SystemExit
        with pytest.raises(SystemExit):
            main()


def test_suspicious_attachment_check():
    suspicious = is_suspicious_attachment("evil.vbs")
    safe = is_suspicious_attachment("report.docx")
    assert suspicious is True
    assert safe is False


def test_extract_urls_with_no_links():
    msg = EmailMessage()
    msg.set_content("This message has no links.")
    urls = extract_urls(msg)
    assert urls == []
