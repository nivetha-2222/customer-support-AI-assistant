"""
Module: faq_loader
Responsible for reading, validating, and formatting the local FAQ dataset.
"""

import json
from pathlib import Path
from typing import List, Dict, Any


def load_faq_data(filepath: Path | str = "data/faq.json") -> List[Dict[str, Any]]:
    """
    Loads and parses the FAQ JSON dataset.
    
    Raises:
        FileNotFoundError: If the FAQ JSON file does not exist.
        ValueError: If the JSON is invalid or not a list of FAQ entries.
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"FAQ dataset file not found at: {path.resolve()}")
    
    with open(path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"FAQ file contains invalid JSON: {e}") from e
    
    if not isinstance(data, list):
        raise ValueError("FAQ dataset must be a list of objects.")
        
    return data


def format_faq_for_prompt(faq_items: List[Dict[str, Any]]) -> str:
    """
    Formats the list of FAQ dictionaries into a clean text block
    optimized for LLM reading in the system prompt.
    """
    formatted_entries = []
    for item in faq_items:
        faq_id = item.get("id", "UNKNOWN")
        question = item.get("question", "")
        answer = item.get("answer", "")
        formatted_entries.append(f"[{faq_id}] Q: {question}\n    A: {answer}")
    
    return "\n\n".join(formatted_entries)


if __name__ == "__main__":
    # Quick self-test to verify the loader works directly
    items = load_faq_data()
    print(f"Successfully loaded {len(items)} FAQ items.")
    print("\nSample formatted prompt context:\n")
    print(format_faq_for_prompt(items[:2]))
