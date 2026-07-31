import argparse
import re
import json
import sys
from urllib.parse import urlparse, urljoin
from collections import defaultdict
import itertools
import os
import glob
import requests
from datetime import datetime

class WebsiteScanner:
    def __init__(self, base_url):
        self.base_url = base_url
        self.visited_urls = set()
        self.all_urls = set()
        self.contacts = defaultdict(set)
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': 'Mozilla/5.0'})
        
        # File patterns if scanning local directories
        self.file_types = defaultdict(int)

    # Enhanced regex patterns
    URL_REGEX = re.compile(
        r'''href=["'](https?://[^"']+|/[^"']*)["']''',
        re.IGNORECASE
    )
    EMAIL_REGEX = re.compile(
        r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
    )
    PHONE_REGEX = re.compile(
        r'(\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})'
    )

    def is_valid_url(self, url):
        try:
            parsed = urlparse(url)
            return all([parsed.scheme, parsed.netloc])
        except:
            return False

    def get_absolute_url(self, url):
        return urljoin(self.base_url, url).split('#')[0].rstrip('/')

    def extract_contacts(self, text):
        self.contacts['emails'].update(
            email.lower() for email in self.EMAIL_REGEX.findall(text)
            if not email.endswith(('.png', '.jpg', '.gif'))
        )
        self.contacts['phones'].update(self.PHONE_REGEX.findall(text))

    def scan_webpage(self, url):
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                content = response.text
                self.extract_contacts(content)
                return content
        except Exception as e:
            print(f"[!] Error scanning {url}: {str(e)}", file=sys.stderr)
        return None

    def crawl_website(self, url=None, max_depth=2):
        url = url or self.base_url
        if url in self.visited_urls or max_depth < 0:
            return

        print(f"[*] Scanning: {url}")
        self.visited_urls.add(url)
        
        content = self.scan_webpage(url)
        if not content:
            return

        # Find all URLs on page
        for raw_url in self.URL_REGEX.findall(content):
            absolute_url = self.get_absolute_url(raw_url)
            if self.is_valid_url(absolute_url):
                if urlparse(absolute_url).netloc == urlparse(self.base_url).netloc:
                    self.all_urls.add(absolute_url)
                    self.crawl_website(absolute_url, max_depth-1)

    def generate_report(self, format='text'):
        report = {
            'base_url': self.base_url,
            'contacts': {k: sorted(list(v)) for k, v in self.contacts.items()},
            'urls': sorted(list(self.all_urls)),
            'file_types': dict(self.file_types) if self.file_types else None
        }
        
        if format == 'json':
            return json.dumps(report, indent=2)
        else:
            return self._text_report(report)

    def _text_report(self, data):
        output = []
        output.append(f"\n=== SCAN RESULTS FOR: {data['base_url']} ===")
        
        output.append("\n=== CONTACTS ===")
        for contact_type, items in data['contacts'].items():
            if items:
                output.append(f"\n{contact_type.upper()}:")
                output.extend(f"  {item}" for item in items)
        
        output.append("\n=== DISCOVERED URLs ===")
        output.extend(f"  {url}" for url in data['urls'][:100])  # Limit to 100 URLs in text output
        if len(data['urls']) > 100:
            output.append(f"\n... and {len(data['urls']) - 100} more URLs")
        
        if data.get('file_types'):
            output.append("\n=== FILE TYPES ===")
            output.extend(f"  {ext}: {count}" for ext, count in data['file_types'].items())
        
        return '\n'.join(output)

def main():
    parser = argparse.ArgumentParser(
        description="Advanced Website Scanner - Extract contacts and URLs from websites",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("target", help="Website URL")
    parser.add_argument("-d", "--depth", type=int, default=2,
                       help="Crawl depth (default: 2)")
    parser.add_argument("-o", "--output",
                       help="Output file path")
    parser.add_argument("-f", "--format", choices=['text', 'json'], default='text',
                       help="Output format (default: text)")
    args = parser.parse_args()

    scanner = WebsiteScanner(args.target if args.target.startswith('http') else '')
    
    if args.target.startswith('http'):
        scanner.crawl_website(max_depth=args.depth)

    report = scanner.generate_report(args.format)

    if args.output:
        try:
            with open(args.output, 'w') as f:
                f.write(report)
            print(f"[+] Report saved to {args.output}")
        except IOError as e:
            print(f"[!] Error writing to {args.output}: {str(e)}", file=sys.stderr)
            sys.exit(1)
    else:
        print(report)

def run_scanner_from_menu():
    print("\n === Web Reconnaissance Tool ===\n")
    target = input("Enter target URL you wish to scan: ").strip()
    if not target:
        print("Target cannot be empty.")
        return

    try:
        depth = int(input("Enter crawl depth (default = 2): ") or 2)
    except ValueError:
        print("Invalid depth. Using default value (2).")
        depth = 2

    fmt = input("Choose output format (text/json, default = text): ").strip().lower() or 'text'
    if fmt not in ['text', 'json']:
        print("Invalid format. Using default 'text'.")
        fmt = 'text'

    timestamp = datetime.now().strftime("%d/%m/%y, %H:%M:%S")
    output_file = f"web_recon_report_{timestamp}.{fmt}"

    scanner = WebsiteScanner(target if target.startswith('http') else '')

    if target.startswith('http'):
        scanner.crawl_website(max_depth=depth)

    report = scanner.generate_report(fmt)

    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            if fmt == 'json':
                f.write(report)
            else:
                for chunk in itertools.islice(report.splitlines(), 0, None):
                    f.write(chunk + '\n')

        print(f"[+] Report saved to {output_file}")
    except IOError as e:
        print(f"[!] Error writing to {output_file}: {str(e)}")
