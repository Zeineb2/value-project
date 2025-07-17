import json
import os
import pandas as pd
from hashlib import md5
from unidecode import unidecode
from rapidfuzz import process

INPUT_FILE = "data/structured/structured_extracted_indicators.json"
OUTPUT_FILE = "data/structured/improved_structured_indicators.json"
OUTPUT_CSV = "data/structured/improved_structured_indicators.csv"

VALID_YEARS = set(str(y) for y in range(2015, 2026))
MAX_VALUE = 100_000_000
MIN_VALUE = -100
MIN_CONFIDENCE = 85
MAX_PERCENT = 1000

CANONICAL_INDICATORS = {
    "gdp": "GDP", "gdp growth": "GDP Growth", "growth of gdp": "GDP Growth",
    "inflation rate": "Inflation", "inflation": "Inflation",
    "unemployment rate": "Unemployment", "employment rate": "Employment",
    "poverty rate": "Poverty", "interest rate": "Interest Rate",
    "exchange rate": "Exchange Rate", "government debt": "Government Debt",
    "external debt": "External Debt", "foreign reserves": "Foreign Reserves",
    "trade balance": "Trade Balance", "budget deficit": "Budget Deficit",
    "current account": "Current Account Balance"
}

CATEGORY_MAP = {
    "GDP": "Growth", "GDP Growth": "Growth", "Inflation": "Prices",
    "Unemployment": "Labor", "Employment": "Labor", "Poverty": "Social",
    "Interest Rate": "Finance", "Exchange Rate": "Finance",
    "Government Debt": "Public Finance", "External Debt": "Public Finance",
    "Foreign Reserves": "Finance", "Trade Balance": "Trade",
    "Budget Deficit": "Public Finance", "Current Account Balance": "Trade"
}

def normalize(text):
    return unidecode(text.lower().strip())

def match_canonical(indicator_text, threshold=80):
    keys = list(CANONICAL_INDICATORS.keys())
    match = process.extractOne(normalize(indicator_text), keys, score_cutoff=threshold)
    if match:
        canonical = CANONICAL_INDICATORS[match[0]]
        category = CATEGORY_MAP.get(canonical)
        return canonical, category
    return indicator_text, None

def clean_unit(unit, indicator=""):
    if not unit:
        if any(k in indicator.lower() for k in ["inflation", "growth", "rate"]):
            return "%"
        return None
    u = unit.strip().lower()
    if u in {"%", "percent", "percentage"}:
        return "%"
    if u in {"usd", "eur", "tnd", "dinar", "dinars"}:
        return u.upper()
    if u in {"million", "billion", "md"}:
        return u.capitalize()
    return None

def is_valid_entry(entry):
    if not entry.get("Indicator") or not entry.get("RawText"):
        return False
    try:
        val = float(entry["Value"])
        if not (MIN_VALUE < val < MAX_VALUE):
            return False
        if entry.get("Unit") in ["%", "percent", "percentage"] and val > MAX_PERCENT:
            return False
    except:
        return False
    year = entry.get("Year")
    if year is None or str(year) not in VALID_YEARS:
        return False
    if entry.get("Confidence", 100) < MIN_CONFIDENCE:
        return False
    return True

def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    seen = set()
    cleaned = []

    for entry in data:
        if not is_valid_entry(entry):
            continue

        indicator = normalize(entry["Indicator"])
        canonical, category = match_canonical(indicator)

        year = int(entry["Year"])
        value = float(entry["Value"])
        raw = entry["RawText"].strip()
        unit = clean_unit(entry.get("Unit"), indicator)
        confidence = int(entry.get("Confidence", 100))
        source = entry.get("Source")

        key = md5(f"{canonical}|{year}|{value}|{raw[:60]}".encode("utf-8")).hexdigest()
        if key in seen:
            continue
        seen.add(key)

        cleaned.append({
            "Indicator": indicator,
            "CanonicalIndicator": canonical,
            "Category": category,
            "Year": year,
            "Value": value,
            "Unit": unit,
            "RawText": raw,
            "Source": source,
            "Confidence": confidence
        })

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(cleaned, f, indent=2, ensure_ascii=False)
    pd.DataFrame(cleaned).to_csv(OUTPUT_CSV, index=False)

    print(f"✅ Cleaned and enhanced {len(cleaned)} indicator entries.")
    print(f"   - JSON: {OUTPUT_FILE}")
    print(f"   - CSV : {OUTPUT_CSV}")

if __name__ == "__main__":
    main()
