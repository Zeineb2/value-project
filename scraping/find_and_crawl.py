import asyncio
import json
import os
from crawl4ai import AsyncWebCrawler
from serper_utils import serper_search

def find_and_crawl(query, top_n=3):
    print(f"\n🔎 Running search for: {query}\n")
    resp = serper_search(query)
    md_results = {}

    for item in resp.get("organic", [])[:top_n]:
        url = item.get("link")
        print(f"🔍 Crawling: {url}")

        try:
            result = asyncio.run(AsyncWebCrawler().arun(url=url))
            print(f"[DEBUG] Raw result: {result}")
            content = getattr(result, "markdown", None)

            if content:
                print(f"✅ Content fetched from {url}\n{content[:400]}\n")
                md_results[url] = content
            else:
                print(f"⚠️ No content extracted from {url} (markdown was None or empty)\n")

        except Exception as e:
            print(f"❌ Error while crawling {url}: {e}\n")

    # Save results
    output_path = "data/raw_scraped/fetched_markdown.json"
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(md_results, f, indent=2, ensure_ascii=False)
        print(f"✅ Saved {len(md_results)} results to {output_path}\n")
    except Exception as e:
        print(f"❌ Failed to save results: {e}\n")

    return md_results

if __name__ == "__main__":
    query = "Tunisia inflation 2023"  # ← broader query to ensure results
    find_and_crawl(query)
