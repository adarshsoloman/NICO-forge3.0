#!/usr/bin/env python3
"""
Step 2: Split & Route

Language-aware sentence splitting and routing.
Routes entries based on sentence count matching:
- Equal counts → matched.jsonl (for auto-chunking)
- Unequal counts → mismatched.jsonl (for LLM alignment)
"""

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Any
from tqdm import tqdm


def split_english_sentences(text: str) -> List[str]:
    """
    Split English text into sentences.
    
    Args:
        text: English text
    
    Returns:
        List of sentences
    """
    # Simple sentence splitting using common sentence boundaries
    # This is a lightweight alternative to NLTK for better portability
    
    # Add spaces after periods if missing
    text = re.sub(r'\.([A-Z])', r'. \1', text)
    
    # Split on sentence boundaries
    sentences = re.split(r'[.!?]+\s+', text)
    
    # Clean and filter
    sentences = [s.strip() for s in sentences if s.strip()]
    
    return sentences


def split_hindi_sentences(text: str) -> List[str]:
    """
    Split Hindi text into sentences.
    
    Args:
        text: Hindi text
    
    Returns:
        List of sentences
    """
    # Hindi sentence boundaries: । (purna viram), ? (question), ! (exclamation)
    # Also handle English-style periods in transliterated text
    
    sentences = re.split(r'[।.!?]+\s+', text)
    
    # Clean and filter
    sentences = [s.strip() for s in sentences if s.strip()]
    
    return sentences


def process_entry(entry: Dict[str, str], index: int) -> Dict[str, Any]:
    """
    Process a single entry: split sentences and determine routing.
    
    Args:
        entry: Dictionary with 'english' and 'hindi' fields
        index: Entry index (for tracking)
    
    Returns:
        Dictionary with sentence info and routing decision
    """
    english_text = entry.get("english", "")
    hindi_text = entry.get("hindi", "")
    
    # Split into sentences
    english_sentences = split_english_sentences(english_text)
    hindi_sentences = split_hindi_sentences(hindi_text)
    
    english_count = len(english_sentences)
    hindi_count = len(hindi_sentences)
    
    # Determine routing
    is_matched = (english_count == hindi_count and english_count > 0)
    
    return {
        "index": index,
        "english": english_text,
        "hindi": hindi_text,
        "english_sentences": english_sentences,
        "hindi_sentences": hindi_sentences,
        "english_count": english_count,
        "hindi_count": hindi_count,
        "is_matched": is_matched
    }


def main():
    """Main execution function."""
    if len(sys.argv) < 4:
        print("Usage: python step2_split_route.py <input.jsonl> <matched.jsonl> <mismatched.jsonl>")
        sys.exit(1)
    
    input_file = Path(sys.argv[1])
    matched_file = Path(sys.argv[2])
    mismatched_file = Path(sys.argv[3])
    
    if not input_file.exists():
        print(f"Error: Input file '{input_file}' not found")
        sys.exit(1)
    
    print(f"Step 2: Split & Route")
    print(f"Input: {input_file}")
    print(f"Matched output: {matched_file}")
    print(f"Mismatched output: {mismatched_file}")
    print()
    
    # Load input data
    with open(input_file, 'r', encoding='utf-8') as f:
        entries = [json.loads(line) for line in f if line.strip()]
    
    total_entries = len(entries)
    print(f"Loaded {total_entries} entries")
    
    # Process entries
    matched_entries = []
    mismatched_entries = []
    
    for idx, entry in enumerate(tqdm(entries, desc="Splitting & routing")):
        processed = process_entry(entry, idx)
        
        if processed["is_matched"]:
            matched_entries.append(processed)
        else:
            mismatched_entries.append(processed)
    
    # Save matched entries
    matched_file.parent.mkdir(parents=True, exist_ok=True)
    with open(matched_file, 'w', encoding='utf-8') as f:
        for entry in matched_entries:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    # Save mismatched entries
    mismatched_file.parent.mkdir(parents=True, exist_ok=True)
    with open(mismatched_file, 'w', encoding='utf-8') as f:
        for entry in mismatched_entries:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    # Summary
    matched_pct = (len(matched_entries) / total_entries * 100) if total_entries > 0 else 0
    mismatched_pct = (len(mismatched_entries) / total_entries * 100) if total_entries > 0 else 0
    
    print(f"\nRouting complete:")
    print(f"  Matched: {len(matched_entries)} entries ({matched_pct:.1f}%) → Phase 1 (auto-chunk)")
    print(f"  Mismatched: {len(mismatched_entries)} entries ({mismatched_pct:.1f}%) → Phase 2 (LLM align)")
    print(f"  Matched output: {matched_file}")
    print(f"  Mismatched output: {mismatched_file}")


if __name__ == "__main__":
    main()
