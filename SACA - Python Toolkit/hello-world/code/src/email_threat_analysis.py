import email
from email.policy import default
import fnmatch
import http.client
from datetime import datetime
import json
import sys
import os

def parse_email(file_path):
    try:
        with open(file_path, 'rb') as f:
            msg = email.message_from_binary_file(f, policy=default)
        return msg
    except Exception as e:
        print(f"[ERROR] Failed to parse email: {e}")
        sys.exit(1)

def extract_urls(msg):
    urls = []
    for part in msg.walk():
        if part.get_content_type() == "text/plain":
            body = part.get_content()
            urls += fnmatch.filter(body.split(), "http*")
    return urls

def check_url(url):
    status_message = {
        200: "OK",
        301: "Moved Permanently",
        302: "Redirected",
        400: "Bad Request",
        401: "Unauthorized",
        403: "Forbidden",
        404: "Not Found",
        408: "Request Timeout",
        500: "Internal Server Error",
        502: "Bad Gateway",
        503: "Service Unavailable",
        504: "Gateway Timeout"
    }
    
    try:
        domain = url.split("/")[2]
        conn = (http.client.HTTPSConnection if url.startswith("https://") else http.client.HTTPConnection)(domain, timeout=5)
        conn.request("HEAD", "/")
        status = conn.getresponse().status
        
        return status_message.get(status, f"Unknown Status ({status})")
    
    except Exception:
        return "Unreachable"


def extract_attachments(msg):
    attachments = []
    for part in msg.iter_attachments():
        if part.get_content_disposition() == 'attachment':
            filename = part.get_filename()
            if filename:
                attachments.append(filename)
    return attachments

def is_suspicious_attachment(filename):
    suspicious_extensions = ['.exe', '.vbs', '.js', '.bat', '.scr', '.cmd']
    return any(filename.lower().endswith(ext) for ext in suspicious_extensions)

        
def generate_report(file_name, timestamp, attachments, checked_urls):
    report = {
        "filename": file_name,
        "timestamp": datetime.now().strftime("%d/%m/%Y, %H:%M:%S"),
        "url_scan_results": checked_urls,
        "suspicious_attachments": attachments
    }
    out_file = file_name + "_report.json"
    try:
        with open(out_file, 'w') as f:
            json.dump(report, f, indent=4)
        print(f"[+] Report saved as {out_file}")
    except Exception as e:
        print(f"[ERROR] Could not save report: {e}")

def run_email_analysis(eml_path):
    if not os.path.exists(eml_path):
        print("[ERROR] File does not exist.")
        sys.exit(1)
        
    if not eml_path.endswith('.eml'):
        print("[ERROR] File is not an EML file.")
        sys.exit(1)

    print("[*] Parsing email...")
    msg = parse_email(eml_path)
    if msg is None:
        sys.exit(1)

    print("[*] Extracting URLs...")
    urls = extract_urls(msg)
    checked_urls = {url: check_url(url) for url in urls}

    print("[*] Checking for suspicious attachments...")
    attachments = extract_attachments(msg)

    print("[*] Generating report...")
    generate_report(
        os.path.basename(eml_path),
        datetime.now().strftime("%d-%m-%Y, %H:%M:%S"),
        attachments,
        checked_urls
        )

def main():
    print("\n=== Email Threat Analysis Tool ===\n")
    eml_path = input("Enter the path to the email file: ").strip()
    if not eml_path:
        print("[ERROR] No file path provided.")
        sys.exit(1)
    
    run_email_analysis(eml_path)

if __name__ == "__main__":
    main()
