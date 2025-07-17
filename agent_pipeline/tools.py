import os
import json
from extraction.extract_structured import extract_structured_data, load_indicators

# Global paths
INDICATOR_JSON = "data/economic_indicators.json"
OUTPUT_DIR = "data/structured/html"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def classify(path: str) -> str:
    print(f"[🧪 classify] Path received: {path}")
    if not os.path.exists(path):
        return "file not found"
    if path.endswith(".html"):
        return "html"
    elif path.endswith(".pdf"):
        return "pdf"
    elif path.endswith(".json"):
        return "json"
    elif path.endswith(".csv"):
        return "csv"
    return "unknown"

def extract(path: str):
    print(f"[🧪 extract] Path received: {path}")
    if not os.path.exists(path):
        return "❌ File not found."

    try:
        indicators = load_indicators(INDICATOR_JSON)
        structured = extract_structured_data(path, indicators)

        if not structured:
            return "⚠️ No indicators extracted."

        base = os.path.splitext(os.path.basename(path))[0]
        output_path = os.path.join(OUTPUT_DIR, f"{base}.json")
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(structured, f, indent=2, ensure_ascii=False)

        print(f"[✅ extract] Saved to {output_path}")
        return output_path  # ✅ Important for validation step
    except Exception as e:
        print(f"[❌ extract] Error: {e}")
        return f"❌ Extraction failed: {str(e)}"

def validate(path: str):
    print(f"[🧪 validate] Path received: {path}")
    if not os.path.exists(path):
        return "❌ File not found."

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list) and len(data) > 0:
            return f"✅ Validated {len(data)} indicators."
        return "⚠️ File is valid but contains no indicators."
    except Exception as e:
        return f"❌ Error during validation: {str(e)}"
