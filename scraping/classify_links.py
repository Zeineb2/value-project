import json
import os

with open("data/links/links.json", "r", encoding="utf-8") as f:
    urls = json.load(f)

pdf_links = [url for url in urls if url.lower().endswith(".pdf")]
html_links = [url for url in urls if not url.lower().endswith(".pdf")]

os.makedirs("data/url_classes", exist_ok=True)

with open("data/url_classes/pdf_links.json", "w") as f:
    json.dump(pdf_links, f, indent=2)

with open("data/url_classes/html_links.json", "w") as f:
    json.dump(html_links, f, indent=2)

print(f"✅ Found {len(pdf_links)} PDFs and {len(html_links)} HTML pages.")
