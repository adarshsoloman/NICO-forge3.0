#!/bin/bash
# BilingualForge Pipeline Automation Script
# Usage: ./run_pipeline.sh <input.jsonl>

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Print colored message
print_msg() {
    echo -e "${GREEN}[BilingualForge]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check arguments
if [ "$#" -ne 1 ]; then
    print_error "Usage: ./run_pipeline.sh <input.jsonl>"
    exit 1
fi

INPUT_FILE="$1"

# Check if input file exists
if [ ! -f "$INPUT_FILE" ]; then
    print_error "Input file '$INPUT_FILE' not found"
    exit 1
fi

# Get input filename without extension
BASENAME=$(basename "$INPUT_FILE" .jsonl)

# Output directory
OUTPUT_DIR="output"
mkdir -p "$OUTPUT_DIR"

# Intermediate files
CLEANED="$OUTPUT_DIR/${BASENAME}_cleaned.jsonl"
MATCHED="$OUTPUT_DIR/${BASENAME}_matched.jsonl"
MISMATCHED="$OUTPUT_DIR/${BASENAME}_mismatched.jsonl"
CHUNKS_MATCHED="$OUTPUT_DIR/${BASENAME}_chunks_matched.jsonl"
CHUNKS_LLM="$OUTPUT_DIR/${BASENAME}_chunks_llm.jsonl"
FINAL="$OUTPUT_DIR/${BASENAME}_final.jsonl"

print_msg "BilingualForge Pipeline - Starting"
print_msg "Input: $INPUT_FILE"
print_msg "Output: $FINAL"
echo ""

# Check for Python
if ! command -v python3 &> /dev/null; then
    print_error "python3 not found. Please install Python 3.7+"
    exit 1
fi

# Check for virtual environment
if [ ! -d ".venv" ]; then
    print_warning "Virtual environment not found. Creating..."
    python3 -m venv .venv
fi

# Activate virtual environment
print_msg "Activating virtual environment..."
source .venv/bin/activate

# Install dependencies
if [ ! -f ".venv/.deps_installed" ]; then
    print_msg "Installing dependencies..."
    pip install -q -r requirements.txt
    touch .venv/.deps_installed
fi

# Check for .env file
if [ ! -f ".env" ]; then
    print_error ".env file not found. Please copy .env.example to .env and configure your API credentials"
    exit 1
fi

# Track start time
START_TIME=$(date +%s)

echo ""
print_msg "=== Step 1: Basic Text Cleaning ==="
python3 pipeline/step1_basic_clean.py "$INPUT_FILE" "$CLEANED"

echo ""
print_msg "=== Step 2: Split & Route ==="
python3 pipeline/step2_split_route.py "$CLEANED" "$MATCHED" "$MISMATCHED"

echo ""
print_msg "=== Step 3: Auto-Chunk (Phase 1) ==="
python3 pipeline/step3_auto_chunk.py "$MATCHED" "$CHUNKS_MATCHED"

echo ""
print_msg "=== Step 4: LLM Clean + Align (Phase 2) ==="
python3 pipeline/step4_llm_align.py "$MISMATCHED" "$CHUNKS_LLM"

echo ""
print_msg "=== Step 5: Merge Results ==="
python3 pipeline/step5_merge.py "$CHUNKS_MATCHED" "$CHUNKS_LLM" "$FINAL"

# Calculate duration
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
MINUTES=$((DURATION / 60))
SECONDS=$((DURATION % 60))

echo ""
print_msg "========================================="
print_msg "Pipeline Complete!"
print_msg "========================================="
print_msg "Total time: ${MINUTES}m ${SECONDS}s"
print_msg "Final output: $FINAL"
print_msg "========================================="
echo ""

# Deactivate virtual environment
deactivate
