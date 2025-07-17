import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from extraction.extract_structured import extract_structured_data
from extraction.extract_pdf_indicators import extract_pdf_indicators

def extract_indicators(document_type: str, path: str) -> list:
    if document_type == "pdf":
        return extract_pdf_indicators(path)
    else:
        return extract_structured_data(path)
