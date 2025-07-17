# scraping/run_playwright_all.py

import json
import os
from scrape_playwright import fetch_page

def get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def run():
    project_root = get_project_root()
    links_path = os.path.join(project_root, "data", "links", "links.json")
    output_dir = os.path.join(project_root, "data", "raw_scraped")
    os.makedirs(output_dir, exist_ok=True)

    with open(links_path, "r", encoding="utf-8") as f:
        urls = json.load(f)

    for i, url in enumerate(urls):
        filename = f"page_{i}.html"
        try:
            fetch_page(url, filename)
        except Exception as e:
            print(f"❌ Failed to fetch {url}: {e}")

if __name__ == "__main__":
    run()
