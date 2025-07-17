import os
import json
import pandas as pd
import re

# === Paths ===
INPUT = "data/structured/structured_extracted_indicators.json"
OUT_JSON = "data/structured/pdf/cleaned_structured_indicators.json"
OUT_CSV = "data/structured/pdf/cleaned_structured_indicators.csv"
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)

# === Helper Functions ===
def is_valid_year(y):
    return isinstance(y, int) and 2015 <= y <= 2025

def is_valid_value(val, indicator):
    if not isinstance(val, (int, float)):
        return False
    if "inflation" in indicator.lower():
        return 0 <= val <= 20
    if "gdp" in indicator.lower() or "growth" in indicator.lower():
        return -10 <= val <= 20
    return val < 1e6  # arbitrary upper bound

def clean_unit(unit):
    if not unit:
        return None
    unit = unit.strip().lower()
    if unit in ["%", "percent"]:
        return "%"
    if unit in ["million", "billion", "md", "usd", "tnd", "eur", "dinar", "dinars"]:
        return unit
    return None

# === Main Function ===
def extract_pdf_indicators(input_path=INPUT) -> list:
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    cleaned = []
    seen = set()

    for item in data:
        ind = item.get("Indicator")
        val = item.get("Value")
        yr = item.get("Year")
        raw = item.get("RawText", "").strip()
        unit = clean_unit(item.get("Unit"))

        if not ind or not raw:
            continue

        key = (ind, yr, val, raw[:50])
        if key in seen:
            continue
        seen.add(key)

        if yr and not is_valid_year(yr):
            continue
        if val is not None and not is_valid_value(val, ind):
            continue

        cleaned.append({
            "Indicator": ind,
            "Year": yr,
            "Value": val,
            "Unit": unit,
            "RawText": raw,
            "Confidence": item.get("Confidence"),
            "Source": item.get("Source")
        })

    # Save output
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(cleaned, f, indent=2, ensure_ascii=False)

    pd.DataFrame(cleaned).to_csv(OUT_CSV, index=False)

    print(f"✅ Cleaned {len(cleaned)} entries saved to:")
    print(f"   JSON: {OUT_JSON}")
    print(f"   CSV:  {OUT_CSV}")

    return cleaned

# === Allow script-style usage ===
if __name__ == "__main__":
    extract_pdf_indicators()
