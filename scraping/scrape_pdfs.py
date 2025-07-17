import os
import requests
import pdfplumber
import json
from urllib3.util import Retry
from requests.adapters import HTTPAdapter

INPUT = "data/url_classes/pdf_links.json"
RAW_DIR = "data/raw_scraped/pdfs"
FAILED_LOG = "data/url_classes/pdf_failed_links.json"
os.makedirs(RAW_DIR, exist_ok=True)

# Retry-enabled session
session = requests.Session()
retries = Retry(total=3, backoff_factor=1, status_forcelist=[502, 503, 504])
session.mount("https://", HTTPAdapter(max_retries=retries))

def is_likely_pdf(content: bytes) -> bool:
    return content[:4] == b"%PDF"

with open(INPUT, "r", encoding="utf-8") as f:
    pdf_links = json.load(f)

failed_links = []

for i, url in enumerate(pdf_links):
    try:
        pdf_name = f"pdf_{i}.pdf"
        pdf_path = os.path.join(RAW_DIR, pdf_name)

        # Download with retry
        response = session.get(url, stream=True, timeout=30)
        content = response.content
        content_type = response.headers.get("Content-Type", "").lower()

        # Detect real PDF even if Content-Type is wrong
        if not ("pdf" in content_type or is_likely_pdf(content)):
            print(f"❌ Skipped (not a valid PDF): {url}")
            failed_links.append({"url": url, "reason": "Not a valid PDF"})
            continue

        with open(pdf_path, "wb") as f:
            f.write(content)

        # Extract text
        try:
            with pdfplumber.open(pdf_path) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)

            txt_path = os.path.join(RAW_DIR, f"pdf_{i}.txt")
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(text)

            print(f"✅ {url} saved and extracted.")
        except Exception as e:
            print(f"❌ Failed to extract text from {url} -> {e}")
            failed_links.append({"url": url, "reason": "Extraction error", "error": str(e)})

    except Exception as e:
        print(f"❌ Failed to download {url} -> {e}")
        failed_links.append({"url": url, "reason": "Download error", "error": str(e)})

# Save failure log
with open(FAILED_LOG, "w", encoding="utf-8") as f:
    json.dump(failed_links, f, indent=2)

print(f"\n⚠️ {len(failed_links)} URLs failed. Saved to {FAILED_LOG}")
