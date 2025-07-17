import json
import re
import os
import unicodedata
import pandas as pd
from bs4 import BeautifulSoup
import glob
from rapidfuzz import fuzz
import hashlib

# === Paths ===
RAW_HTML_DIR = "data/raw_scraped"
INDICATOR_JSON = "data/economic_indicators.json"
OUTPUT_DIR = "data/structured/html"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# === Utility Functions ===
def normalize_text(txt):
    return unicodedata.normalize("NFKD", txt.lower()).encode("ascii", "ignore").decode("utf-8")

def load_indicators(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)

def hash_text(text):
    return hashlib.md5(text.encode("utf-8")).hexdigest()

# === Match Indicator with Fuzzy Aliases ===
def match_indicator(text, indicators_list, threshold=80):
    norm_text = normalize_text(text)
    matches = []
    for entry in indicators_list:
        for alias in entry["Aliases"]:
            score = fuzz.partial_ratio(normalize_text(alias), norm_text)
            if score >= threshold:
                matches.append((entry["Canonical Name"], score))
                break
    return matches

# === Improve Year Detection ===
def extract_year(text):
    text = text.lower()
    year_candidates = []

    year_candidates += re.findall(r"\b(20[1-2][0-9])\b", text)
    year_candidates += re.findall(r"(?:q[1-4]|quarter\s+[1-4])[\s\-]*(20[1-2][0-9])", text)

    for y1, y2 in re.findall(r"(20[1-2][0-9])\s*(?:–|-|/)\s*(20[1-2][0-9]|\d{2})", text):
        if len(y2) == 2:
            y2 = y1[:2] + y2
        year_candidates.append(y2)

    year_candidates += re.findall(r"fy\s?(20[1-2][0-9])", text)
    year_candidates += re.findall(r"(?:in|for|as of)\s+(20[1-2][0-9])", text)

    valid_years = [int(y) for y in year_candidates if 2015 <= int(y) <= 2025]
    return max(valid_years) if valid_years else None

# === Value Extraction with fallback ===
def extract_value(text, indicator_name=""):
    text = text.replace("\u202f", " ").replace("\xa0", " ")
    patterns = [
        r"\b([0-9]{1,3}(?:[\.,][0-9]+)?)\s?(%|percent)\b",
        r"\b([0-9]{1,3}(?:[\.,][0-9]+)?)\s?(million|billion)?\s?(usd|eur|tnd|md|dinar|dinars)?\b",
        r"\b([0-9]{1,3}(?:[\.,][0-9]+)?)\s?(%|percent)?\s?of\s?(gdp|income)?",
        r"from\s+([0-9]{1,3}(?:[\.,][0-9]+)?)\s+to\s+([0-9]{1,3}(?:[\.,][0-9]+)?)"
    ]

    for pat in patterns:
        for match in re.finditer(pat, text, re.IGNORECASE):
            groups = match.groups()
            try:
                val = float(groups[0].replace(",", "."))
                if val > 2100:
                    continue
                unit = None
                for g in groups[1:]:
                    if g:
                        g = g.lower()
                        if g in ["percent", "%"]:
                            unit = "%"
                        elif g in ["million", "billion", "usd", "eur", "tnd", "md", "dinar", "dinars"]:
                            unit = g
                if not unit:
                    if "gdp" in indicator_name.lower():
                        unit = "%"
                    elif "revenu" in indicator_name.lower():
                        unit = "MD"
                return val, unit
            except:
                continue
    return None, None

# === Structured Data Extraction ===
def extract_structured_data(html_file, indicators):
    with open(html_file, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    output = []
    seen = set()
    last_year = None

    for tag in soup.find_all(["h1", "h2", "p", "span"]):
        text = tag.get_text(strip=True)
        if not text or len(text) < 10:
            continue
        if any(j in text.lower() for j in ["cookies", "blogs", "subscribe", "privacy", "login"]):
            continue

        matches = match_indicator(text, indicators)
        year = extract_year(text) or last_year
        if year and 2015 <= year <= 2025:
            last_year = year

        for indicator_name, score in matches:
            value, unit = extract_value(text, indicator_name)
            hash_key = hash_text(f"{indicator_name}-{year}-{value}-{text[:50]}")
            if hash_key in seen:
                continue
            seen.add(hash_key)

            if value is not None or year is not None:
                confidence = min(100, score)
                output.append({
                    "Indicator": indicator_name,
                    "Year": year,
                    "Value": value,
                    "Unit": unit,
                    "RawText": text,
                    "Confidence": confidence
                })
    return output

# === Main Execution ===
if __name__ == "__main__":
    indicators = load_indicators(INDICATOR_JSON)
    html_files = glob.glob(os.path.join(RAW_HTML_DIR, "*.html"))

    for html_file in html_files:
        results = extract_structured_data(html_file, indicators)
        if not results:
            print(f"⚠️ No indicators extracted from: {html_file}")
            continue

        base_name = os.path.splitext(os.path.basename(html_file))[0]
        output_json = os.path.join(OUTPUT_DIR, f"{base_name}.json")
        output_csv = os.path.join(OUTPUT_DIR, f"{base_name}.csv")

        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        pd.DataFrame(results).to_csv(output_csv, index=False)

        print(f"✅ Extracted indicators saved to {output_json} and {output_csv}")
