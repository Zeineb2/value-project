# scraping/extract_indicators.py

import json
import os
import sys
import re

# Ensure parent directory is in sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from extraction.extract_structured import match_indicator, extract_year, extract_value, load_indicators

def is_valid_value(indicator: str, value: float) -> bool:
    if value is None:
        return False
    indicator = indicator.lower()
    if "inflation" in indicator:
        return 0 <= value <= 20
    if "gdp" in indicator or "growth" in indicator:
        return -10 <= value <= 15
    return True  # Accept others for now

def extract_from_markdown(md_path="data/raw_scraped/fetched_markdown.json", strict_validation=False):
    if not os.path.exists(md_path):
        print(f"❌ File not found: {md_path}")
        return []

    with open(md_path, "r", encoding="utf-8") as f:
        markdown_data = json.load(f)

    indicators_list = load_indicators("data/economic_indicators.json")

    results = []
    for url, content in markdown_data.items():
        matches = match_indicator(content, indicators_list)
        for indicator in matches:
            val = extract_value(content, indicator)
            year = extract_year(content)

            if val is None:
                print(f"⚠️ No value extracted for: {indicator} ({year}) → {url}")
            elif strict_validation and not is_valid_value(indicator, val):
                print(f"❌ Skipped invalid value for {indicator}: {val}")
            else:
                results.append({
                    "indicator": indicator,
                    "value": val,
                    "year": year,
                    "source": url
                })

    print(f"\n✅ Extracted {len(results)} {'validated ' if strict_validation else ''}indicator mentions.")
    for r in results:
        print(f"🟢 {r['indicator']} ({r['year']}): {r['value']} → {r['source']}")

    output_path = "data/structured/extracted_indicators.json"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved results to {output_path}")

    return results

if __name__ == "__main__":
    extract_from_markdown(strict_validation=False)
