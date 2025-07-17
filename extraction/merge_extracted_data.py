import json
import glob
import os
import pandas as pd
import re
from hashlib import md5

# === Paths ===
HTML_DIR = "data/structured/html"
PDF_FILE = "data/structured/pdf/pdf_structured_output.json"
OUT_JSON = "data/structured/structured_extracted_indicators.json"
OUT_CSV = "data/structured/structured_extracted_indicators.csv"

# === Load HTML JSONs ===
html_results = []
for path in glob.glob(os.path.join(HTML_DIR, "*.json")):
    with open(path, "r", encoding="utf-8") as f:
        html_results.extend(json.load(f))

# === Load PDF JSON ===
with open(PDF_FILE, "r", encoding="utf-8") as f:
    pdf_results = json.load(f)

# === Combine results ===
combined = html_results + pdf_results
seen = set()
deduped = []

# === Helper functions ===
def is_invalid_value(val, year):
    if not isinstance(val, (int, float)):
        return False
    if val > 2100:
        return True
    if year is not None:
        try:
            if int(val) == int(year):
                return True
        except:
            pass
    return False

def clean_text(text):
    return re.sub(r"\s+", " ", text.strip())

def flatten_indicator(indicator):
    if isinstance(indicator, list):
        return ", ".join(str(i) for i in indicator)
    return str(indicator)

# === Deduplication + Filtering ===
for item in combined:
    indicator = flatten_indicator(item.get("Indicator", ""))
    year = item.get("Year")
    value = item.get("Value")
    unit = item.get("Unit")
    raw = clean_text(item.get("RawText", ""))

    if value is not None and is_invalid_value(value, year):
        continue

    # Improve unit guess
    if not unit:
        if "gdp" in indicator.lower():
            unit = "%"
        elif "revenu" in indicator.lower():
            unit = "MD"

    # Generate deduplication key
    key = md5(f"{indicator}|{year}|{value}|{raw[:60]}".encode("utf-8")).hexdigest()
    if key in seen:
        continue
    seen.add(key)

    deduped.append({
        "Indicator": indicator,
        "Year": year,
        "Value": value,
        "Unit": unit,
        "RawText": raw,
        "Source": item.get("Source"),
        "Confidence": item.get("Confidence")
    })

# === Save to final JSON & CSV ===
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(deduped, f, indent=2, ensure_ascii=False)

pd.DataFrame(deduped).to_csv(OUT_CSV, index=False)

print(f"✅ Merged {len(combined)} → {len(deduped)} unique entries saved to:")
print(f"   - {OUT_JSON}")
print(f"   - {OUT_CSV}")
