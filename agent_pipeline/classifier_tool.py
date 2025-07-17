def classify_document(content: str) -> str:
    content_lower = content.lower()
    if "subscribe" in content_lower or "breaking news" in content_lower:
        return "news"
    elif "gouvernement" in content_lower or "rapport" in content_lower:
        return "report"
    elif "pdf" in content_lower or "table of contents" in content_lower:
        return "pdf"
    return "unknown"
