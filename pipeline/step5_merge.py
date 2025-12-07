#!/usr/bin/env python3
"""
Step 5: Merge Results

Combine Phase 1 (auto-chunked) and Phase 2 (LLM-aligned) results
into final dataset.
"""

import json
import sys
from pathlib import Path
from typing import Dict, Set


def load_chunks(filepath: Path) -> list:
    """
    Load chunks from JSONL file.
    
    Args:
        filepath: Path to JSONL file
    
    Returns:
        List of chunks
    """
    if not filepath.exists():
        print(f"Warning: File '{filepath}' not found, skipping")
        return []
    
    with open(filepath, 'r', encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]


def deduplicate_chunks(chunks: list) -> list:
    """
    Remove duplicate chunks based on content.
    
    Args:
        chunks: List of chunks
    
    Returns:
        Deduplicated list
    """
    seen: Set[str] = set()
    unique_chunks = []
    
    for chunk in chunks:
        # Create signature from both English and Hindi
        signature = f"{chunk.get('english', '')}||{chunk.get('hindi', '')}"
        
        if signature not in seen and signature != "||":
            seen.add(signature)
            unique_chunks.append(chunk)
    
    return unique_chunks


def main():
    """Main execution function."""
    if len(sys.argv) < 4:
        print("Usage: python step5_merge.py <matched_chunks.jsonl> <llm_chunks.jsonl> <output.jsonl>")
        sys.exit(1)
    
    matched_file = Path(sys.argv[1])
    llm_file = Path(sys.argv[2])
    output_file = Path(sys.argv[3])
    
    print(f"Step 5: Merge Results")
    print(f"Phase 1 (auto-chunked): {matched_file}")
    print(f"Phase 2 (LLM-aligned): {llm_file}")
    print(f"Output: {output_file}")
    print()
    
    # Load chunks from both phases
    print("Loading chunks...")
    matched_chunks = load_chunks(matched_file)
    llm_chunks = load_chunks(llm_file)
    
    print(f"  Phase 1 chunks: {len(matched_chunks)}")
    print(f"  Phase 2 chunks: {len(llm_chunks)}")
    
    # Combine
    all_chunks = matched_chunks + llm_chunks
    total_before = len(all_chunks)
    
    print(f"  Combined total: {total_before}")
    
    # Deduplicate
    print("\nDeduplicating...")
    final_chunks = deduplicate_chunks(all_chunks)
    duplicates_removed = total_before - len(final_chunks)
    
    if duplicates_removed > 0:
        print(f"  Removed {duplicates_removed} duplicates")
    else:
        print(f"  No duplicates found")
    
    # Save final dataset
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        for chunk in final_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + '\n')
    
    # Quality stats
    phase1_pct = (len(matched_chunks) / len(final_chunks) * 100) if final_chunks else 0
    phase2_pct = (len(llm_chunks) / len(final_chunks) * 100) if final_chunks else 0
    
    print(f"\nMerge complete:")
    print(f"  Final dataset size: {len(final_chunks)} chunks")
    print(f"  Phase 1 contribution: {phase1_pct:.1f}%")
    print(f"  Phase 2 contribution: {phase2_pct:.1f}%")
    print(f"  Output: {output_file}")


if __name__ == "__main__":
    main()
