#!/usr/bin/env python3
"""
Step 1: Basic Text Cleaning

Fast text normalization without LLM calls.
Removes extra whitespace, fixes encoding, normalizes punctuation,
and removes obvious artifacts.
"""

import json
import re
import sys
from pathlib import Path
from typing import Dict, Any
from tqdm import tqdm


def clean_text(text: str) -> str:
    """
    Clean text using regex-based rules.
    
    Args:
        text: Input text to clean
    
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove common OCR artifacts and page markers
    text = re.sub(r'\bPage\s+\d+\b', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\d+\s*/\s*\d+', '', text)  # Page numbers like "1/10"
    
    # Remove bullet points and list markers
    text = re.sub(r'^[\s•\*\-]+', '', text, flags=re.MULTILINE)
    
    # Remove repeated symbols
    text = re.sub(r'([•\*\-_=])\1{2,}', '', text)
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single
    text = re.sub(r'\n\s*\n+', '\n', text)  # Multiple newlines to single
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    # Normalize punctuation
    text = re.sub(r'\s+([.,!?;:])', r'\1', text)  # Remove space before punctuation
    text = re.sub(r'([.,!?;:])\s*', r'\1 ', text)  # Ensure single space after punctuation
    
    # Fix common encoding issues
    replacements = {
        ''': "'",
        ''': "'",
        '"': '"',
        '"': '"',
        '–': '-',
        '—': '-',
        '…': '...',
    }
    
    for old, new in replacements.items():
        text = text.replace(old, new)
    
    # Final cleanup
    text = text.strip()
    
    return text


def clean_entry(entry: Dict[str, str]) -> Dict[str, str]:
    """
    Clean a single bilingual entry.
    
    Args:
        entry: Dictionary with 'english' and 'hindi' fields
    
    Returns:
        Cleaned entry
    """
    return {
        "english": clean_text(entry.get("english", "")),
        "hindi": clean_text(entry.get("hindi", ""))
    }


def main():
    """Main execution function."""
    if len(sys.argv) < 3:
        print("Usage: python step1_basic_clean.py <input.jsonl> <output.jsonl>")
        sys.exit(1)
    
    input_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2])
    
    if not input_file.exists():
        print(f"Error: Input file '{input_file}' not found")
        sys.exit(1)
    
    print(f"Step 1: Basic Text Cleaning")
    print(f"Input: {input_file}")
    print(f"Output: {output_file}")
    print()
    
    # Load input data
    with open(input_file, 'r', encoding='utf-8') as f:
        entries = [json.loads(line) for line in f if line.strip()]
    
    total_entries = len(entries)
    print(f"Loaded {total_entries} entries")
    
    # Clean entries
    cleaned_entries = []
    for entry in tqdm(entries, desc="Cleaning"):
        cleaned = clean_entry(entry)
        
        # Only keep entries with non-empty text
        if cleaned["english"] and cleaned["hindi"]:
            cleaned_entries.append(cleaned)
    
    # Save output
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        for entry in cleaned_entries:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    # Summary
    removed = total_entries - len(cleaned_entries)
    print(f"\nCleaning complete:")
    print(f"  Kept: {len(cleaned_entries)} entries")
    if removed > 0:
        print(f"  Removed: {removed} entries (empty after cleaning)")
    print(f"  Output: {output_file}")


if __name__ == "__main__":
    main()
