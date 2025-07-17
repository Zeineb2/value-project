from extraction.improve_structured_indicators import is_valid_entry, clean_unit

def validate_entries(entries: list) -> list:
    return [e for e in entries if is_valid_entry(e)]
