import os
import json
import requests
from playwright.sync_api import sync_playwright
from urllib.parse import urlparse

# === Paths ===
LINKS_FILE = "data/links/links.json"  # Change to links.json if needed
PDF_DIR = "data/raw_scraped/pdfs"
HTML_DIR = "data/raw_scraped"
os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs(HTML_DIR, exist_ok=True)

# === Load Links ===
with open(LINKS_FILE, "r", encoding="utf-8") as f:
    links = json.load(f)

# === Utility Functions ===
def download_pdf(url, idx):
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        filename = os.path.basename(urlparse(url).path)
        if not filename.lower().endswith(".pdf"):
            filename = f"pdf_{idx}.pdf"
        path = os.path.join(PDF_DIR, filename)
        with open(path, "wb") as f:
            f.write(response.content)
        print(f"✅ PDF downloaded: {url}")
    except Exception as e:
        print(f"❌ Failed PDF: {url} -> {e}")

def save_html(content, idx):
    path = os.path.join(HTML_DIR, f"page_{idx}.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ Page saved at: {path}")

def scrape_html_with_playwright(links):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        for idx, url in enumerate(links):
            try:
                page.goto(url, timeout=60000, wait_until="domcontentloaded")
                content = page.content()
                save_html(content, idx)
            except Exception as e:
                print(f"❌ Failed to fetch {url}: {e}")
        browser.close()

# === Split PDFs vs HTMLs ===
pdf_links = [url for url in links if url.lower().endswith(".pdf")]
html_links = [url for url in links if not url.lower().endswith(".pdf")]

# === Run ===
print(f"🔹 Total links: {len(links)} | PDFs: {len(pdf_links)} | HTMLs: {len(html_links)}")

print("\n--- Downloading PDFs ---")
for i, link in enumerate(pdf_links):
    download_pdf(link, i)

print("\n--- Scraping HTML Pages ---")
scrape_html_with_playwright(html_links)
