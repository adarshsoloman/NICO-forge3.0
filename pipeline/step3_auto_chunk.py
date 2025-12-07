#!/usr/bin/env python3
"""
Step 3: Auto-Chunk (Phase 1)

Fast 1-to-1 chunking for matched entries (no LLM needed).
Groups sentences into chunks of up to 3 sentences each.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Any
from tqdm import tqdm


def create_chunks(english_sentences: List[str], hindi_sentences: List[str], chunk_size: int = 3) -> List[Dict[str, str]]:
    """
    Create aligned chunks from matched sentences.
    
    Args:
        english_sentences: List of English sentences
        hindi_sentences: List of Hindi sentences
        chunk_size: Maximum sentences per chunk
    
    Returns:
        List of chunks with 'english' and 'hindi' fields
    """
    if len(english_sentences) != len(hindi_sentences):
        raise ValueError("Sentence counts must match for auto-chunking")
    
    chunks = []
    total_sentences = len(english_sentences)
    
    for i in range(0, total_sentences, chunk_size):
        # Get sentences for this chunk
        eng_chunk = english_sentences[i:i + chunk_size]
        hin_chunk = hindi_sentences[i:i + chunk_size]
        
        # Join sentences
        english_text = " ".join(eng_chunk)
        hindi_text = " ".join(hin_chunk)
        
        chunks.append({
            "english": english_text,
            "hindi": hindi_text
        })
    
    return chunks


def process_entry(entry: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    Process a matched entry into chunks.
    
    Args:
        entry: Entry with sentence lists
    
    Returns:
        List of chunks
    """
    english_sentences = entry.get("english_sentences", [])
    hindi_sentences = entry.get("hindi_sentences", [])
    
    if not english_sentences or not hindi_sentences:
        return []
    
    return create_chunks(english_sentences, hindi_sentences)


def main():
    """Main execution function."""
    if len(sys.argv) < 3:
        print("Usage: python step3_auto_chunk.py <matched.jsonl> <output.jsonl>")
        sys.exit(1)
    
    input_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2])
    
    if not input_file.exists():
        print(f"Error: Input file '{input_file}' not found")
        sys.exit(1)
    
    print(f"Step 3: Auto-Chunk (Phase 1)")
    print(f"Input: {input_file}")
    print(f"Output: {output_file}")
    print()
    
    # Load matched entries
    with open(input_file, 'r', encoding='utf-8') as f:
        entries = [json.loads(line) for line in f if line.strip()]
    
    total_entries = len(entries)
    print(f"Loaded {total_entries} matched entries")
    
    # Process entries into chunks
    all_chunks = []
    
    for entry in tqdm(entries, desc="Auto-chunking"):
        chunks = process_entry(entry)
        all_chunks.extend(chunks)
    
    # Save chunks
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        for chunk in all_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + '\n')
    
    # Summary
    avg_chunks = len(all_chunks) / total_entries if total_entries > 0 else 0
    print(f"\nAuto-chunking complete:")
    print(f"  Input entries: {total_entries}")
    print(f"  Output chunks: {len(all_chunks)}")
    print(f"  Avg chunks per entry: {avg_chunks:.1f}")
    print(f"  Output: {output_file}")


if __name__ == "__main__":
    main()
