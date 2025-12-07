#!/usr/bin/env python3
"""
Step 4: LLM Clean + Align (Phase 2)

AI-powered cleaning and alignment in one pass for mismatched entries.
Uses parallel processing with checkpoints for resumability.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.api_handler import APIHandler
from utils.parallel_processor import ParallelProcessor
from utils.checkpoint_manager import CheckpointManager


# Enhanced prompt that does both cleaning and alignment
SYSTEM_PROMPT = """You are an expert in bilingual English-Hindi text processing.
Your task has TWO parts:

PART 1: CLEAN THE TEXT
- Fix OCR errors (common in scanned documents)
- Remove artifacts: page numbers, headers, bullets (*, •), repeated symbols
- Remove extra whitespace and newlines
- Keep the meaning intact

PART 2: ALIGN INTO CHUNKS
- The English and Hindi may have different sentence counts
- Create aligned chunks of UP TO 3 English sentences paired with their 
  corresponding Hindi translation
- Ensure semantic alignment - each chunk's English must match its Hindi in meaning
- Some sentences may need to be combined or split for proper alignment

OUTPUT FORMAT (JSON array only, no markdown):
[
  {
    "english": "Clean English sentences (1-3)",
    "hindi": "Corresponding clean Hindi sentences"
  },
  ...
]

Return ONLY the JSON array."""


def create_user_prompt(english: str, hindi: str) -> str:
    """
    Create user prompt for LLM.
    
    Args:
        english: English text
        hindi: Hindi text
    
    Returns:
        Formatted user prompt
    """
    return f"""English text:
{english}

Hindi text:
{hindi}

Clean and align these texts into chunks as specified."""


def parse_llm_response(response: str) -> Optional[List[Dict[str, str]]]:
    """
    Parse LLM response into chunks.
    
    Args:
        response: LLM response text
    
    Returns:
        List of chunks, or None if parsing failed
    """
    if not response:
        return None
    
    try:
        # Remove markdown code blocks if present
        response = response.strip()
        if response.startswith("```"):
            # Remove opening ```json or ```
            response = response.split('\n', 1)[1] if '\n' in response else response
        if response.endswith("```"):
            # Remove closing ```
            response = response.rsplit('\n', 1)[0] if '\n' in response else response
        
        response = response.strip()
        
        # Parse JSON
        chunks = json.loads(response)
        
        # Validate structure
        if not isinstance(chunks, list):
            return None
        
        for chunk in chunks:
            if not isinstance(chunk, dict):
                return None
            if "english" not in chunk or "hindi" not in chunk:
                return None
        
        return chunks
    
    except (json.JSONDecodeError, ValueError, KeyError):
        return None


def process_entry_with_llm(entry: Dict[str, Any], index: int, api_handler: APIHandler) -> Optional[Dict[str, Any]]:
    """
    Process a single entry with LLM.
    
    Args:
        entry: Entry to process
        index: Entry index
        api_handler: APIHandler instance
    
    Returns:
        Result dict with chunks, or None if failed
    """
    english = entry.get("english", "")
    hindi = entry.get("hindi", "")
    
    if not english or not hindi:
        return None
    
    # Create prompt
    user_prompt = create_user_prompt(english, hindi)
    
    # Call LLM
    response = api_handler.call_llm(SYSTEM_PROMPT, user_prompt)
    
    if not response:
        print(f"\nWarning: LLM call failed for entry {index}")
        return None
    
    # Parse response
    chunks = parse_llm_response(response)
    
    if not chunks:
        print(f"\nWarning: Failed to parse LLM response for entry {index}")
        return None
    
    return {
        "index": index,
        "chunks": chunks
    }


def main():
    """Main execution function."""
    if len(sys.argv) < 3:
        print("Usage: python step4_llm_align.py <mismatched.jsonl> <output.jsonl>")
        sys.exit(1)
    
    input_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2])
    
    if not input_file.exists():
        print(f"Error: Input file '{input_file}' not found")
        sys.exit(1)
    
    print(f"Step 4: LLM Clean + Align (Phase 2)")
    print(f"Input: {input_file}")
    print(f"Output: {output_file}")
    print()
    
    # Initialize components
    try:
        api_handler = APIHandler()
        provider_info = api_handler.get_provider_info()
        print(f"API Provider: {provider_info['provider']}")
        print(f"Model: {provider_info['model']}")
        print()
    except ValueError as e:
        print(f"Error: {e}")
        print("Please configure API credentials in .env file")
        sys.exit(1)
    
    checkpoint_manager = CheckpointManager(checkpoint_file="step4_checkpoint.json")
    parallel_processor = ParallelProcessor()
    
    checkpoint_interval = int(os.getenv("CHECKPOINT_INTERVAL", "50"))
    
    # Load mismatched entries
    with open(input_file, 'r', encoding='utf-8') as f:
        entries = [json.loads(line) for line in f if line.strip()]
    
    total_entries = len(entries)
    print(f"Loaded {total_entries} mismatched entries")
    
    # Check for existing checkpoint
    if checkpoint_manager.has_checkpoint():
        print(f"Found existing checkpoint - will resume from last saved state")
    
    # Process entries with LLM
    def process_func(entry: Dict[str, Any], index: int) -> Optional[Dict[str, Any]]:
        return process_entry_with_llm(entry, index, api_handler)
    
    results = parallel_processor.process_items_with_checkpoint(
        items=entries,
        process_func=process_func,
        checkpoint_manager=checkpoint_manager,
        checkpoint_interval=checkpoint_interval,
        desc="LLM processing"
    )
    
    # Extract all chunks from results
    all_chunks = []
    for result in results:
        if result and "chunks" in result:
            all_chunks.extend(result["chunks"])
    
    # Save chunks
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        for chunk in all_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + '\n')
    
    # Clean up checkpoint
    checkpoint_manager.clear_checkpoint()
    
    # Summary
    success_rate = (len(results) / total_entries * 100) if total_entries > 0 else 0
    avg_chunks = len(all_chunks) / len(results) if results else 0
    
    print(f"\nLLM processing complete:")
    print(f"  Input entries: {total_entries}")
    print(f"  Successfully processed: {len(results)} ({success_rate:.1f}%)")
    print(f"  Output chunks: {len(all_chunks)}")
    print(f"  Avg chunks per entry: {avg_chunks:.1f}")
    print(f"  Output: {output_file}")


if __name__ == "__main__":
    main()
