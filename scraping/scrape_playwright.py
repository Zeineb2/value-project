# scraping/scrape_playwright.py

from playwright.sync_api import sync_playwright
import os

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw_scraped")


def fetch_page(url: str, filename: str):
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, wait_until="networkidle")
        
        html_content = page.content()
        
        with open(os.path.join(OUTPUT_DIR, filename), "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"✅ Page saved at: {os.path.abspath(os.path.join(OUTPUT_DIR, filename))}")

        browser.close()

if __name__ == "__main__":
    test_url = "https://www.ins.tn"  # Replace with target site
    fetch_page(test_url, "ins_homepage.html")
