import json
import os
import unicodedata
from bs4 import BeautifulSoup

# Paths
INPUT_FILE = os.path.join("data", "raw_scraped", "ins_homepage.html")
INDICATOR_JSON = os.path.join("data", "economic_indicators.json")

# Normalize text for case- and accent-insensitive comparison
def normalize_text(txt):
    return unicodedata.normalize("NFKD", txt.lower()).encode("ascii", "ignore").decode("utf-8")

# Load your dictionary of indicators
def load_indicators_dict(json_path=INDICATOR_JSON):
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)

# Match a line of text to your dictionary
def match_indicator(text, indicator_dict):
    matches = []
    text_norm = normalize_text(text)
    for indicator in indicator_dict:
        if normalize_text(indicator["Canonical Name"]) in text_norm:
            matches.append(indicator["Canonical Name"])
        for alias in indicator["Aliases"]:
            if normalize_text(alias) in text_norm:
                matches.append(indicator["Canonical Name"])
    return list(set(matches))  # remove duplicates

# Parse the HTML and print matched indicators
def extract_text_and_match(file_path, indicator_dict):
    with open(file_path, "r", encoding="utf-8") as f:
        html = f.read()

    soup = BeautifulSoup(html, "html.parser")

    print("📄 Text Snippets:")
    for tag in soup.find_all(["h1", "h2", "p", "span"]):
        text = tag.get_text(strip=True)
        if text:
            print("-", text)

    print("\n🔍 Matched Indicators:")
    for tag in soup.find_all(["h1", "h2", "p", "span"]):
        text = tag.get_text(strip=True)
        if text:
            matches = match_indicator(text, indicator_dict)
            if matches:
                print(f"✅ Found: {matches} → \"{text}\"")

# Entry point
if __name__ == "__main__":
    indicators = load_indicators_dict()
    extract_text_and_match(INPUT_FILE, indicators)
