# scraping/run_crawl4ai_all.py

import os
import json
import asyncio
from crawl4ai import AsyncWebCrawler

def get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

async def crawl_all(urls):
    results = {}
    async with AsyncWebCrawler() as crawler:
        for url in urls:
            try:
                print(f"🔎 Crawling {url}")
                result = await crawler.arun(url=url)
                if result and result.markdown:
                    results[url] = result.markdown
                else:
                    print(f"⚠️ No markdown for {url}")
            except Exception as e:
                print(f"❌ Failed: {url} → {e}")
    return results

def main():
    project_root = get_project_root()
    links_path = os.path.join(project_root, "data", "links", "links.json")
    output_path = os.path.join(project_root, "data", "raw_scraped", "fetched_markdown.json")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(links_path) as f:
        urls = json.load(f)

    results = asyncio.run(crawl_all(urls))

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"✅ Crawl4AI finished: {len(results)} documents saved to {output_path}")

if __name__ == "__main__":
    main()
