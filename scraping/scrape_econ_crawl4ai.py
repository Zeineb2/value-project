# scraping/scrape_econ_crawl4ai.py
import asyncio
import json
from crawl4ai import AsyncWebCrawler

def crawl_url(url):
    async def _crawl():
        async with AsyncWebCrawler() as crawler:
            return await crawler.arun(url=url)
    return asyncio.run(_crawl())

def run():
    urls = [
        "https://www.ins.tn/",
        "https://www.bct.gov.tn/",
        "https://www.tunisieindustrie.nat.tn/fr/dbs.asp",
        "https://www.cia.gov/the-world-factbook/countries/tunisia/"
    ]

    results = {}
    for url in urls:
        print(f"🔎 Crawling: {url}")
        result = crawl_url(url)
        results[url] = result.markdown

    with open("data/raw_scraped/markdown_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("✅ Saved markdown content.")

if __name__ == "__main__":
    run()
