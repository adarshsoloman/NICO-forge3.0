# BilingualForge

**Clean, optimized pipeline for processing bilingual English-Hindi JSONL files into aligned sentence chunks for machine learning training data.**

## Features

✨ **Optimized 5-Step Pipeline** - Minimizes LLM calls by routing matched entries through fast auto-chunking  
🚀 **Multi-Provider Support** - Works with OpenAI, Gemini (via OpenRouter), and OpenRouter  
💾 **Resumable Processing** - Checkpoint system allows recovery from interruptions  
⚡ **Parallel Processing** - Concurrent LLM calls with configurable workers  
📊 **Performance Tracking** - Real-time metrics for speed, cost, and success rates  
🎯 **High Quality Output** - AI-powered cleaning and semantic alignment

## Quick Start

```bash
# 1. Clone and setup
git clone <your-repo-url>
cd BilingualForge
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Configure API credentials
cp .env.example .env
# Edit .env and add your API key

# 3. Run pipeline
./run_pipeline.sh input.jsonl
```

Your final dataset will be in `output/input_final.jsonl`

## Installation

### Prerequisites

- Python 3.7+
- API key from OpenAI or OpenRouter

### Setup

1. **Create virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API credentials:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and choose ONE configuration:

## Configuration

### API Provider Setup

Edit `.env` file with your credentials:

#### Option 1: OpenAI
```bash
LLM_API_KEY=sk-proj-your-openai-key-here
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

#### Option 2: OpenRouter (Recommended for Speed)
```bash
LLM_API_KEY=sk-or-v1-your-openrouter-key-here
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=google/gemini-flash-1.5
```

#### Option 3: Gemini via OpenRouter
```bash
LLM_API_KEY=sk-or-v1-your-openrouter-key-here
LLM_BASE_URL=https://openrouter.ai/api/v1
LLM_MODEL=google/gemini-2.0-flash-exp
```

### Performance Settings (Optional)

```bash
LLM_MAX_WORKERS=15          # Parallel workers (15-20 for OpenRouter, 5-10 for OpenAI)
LLM_RATE_LIMIT=100          # Requests per minute
CHECKPOINT_INTERVAL=50      # Save checkpoint every N entries
```

## Usage

### Automated Pipeline (Recommended)

Run the entire pipeline with one command:

```bash
./run_pipeline.sh input.jsonl
```

This will:
1. Clean text (remove artifacts, normalize)
2. Split sentences and route by match status
3. Auto-chunk matched entries (no LLM)
4. LLM clean + align mismatched entries
5. Merge all results into final dataset

### Manual Step-by-Step

Run individual steps for more control:

```bash
# Step 1: Basic cleaning
python3 pipeline/step1_basic_clean.py input.jsonl output/cleaned.jsonl

# Step 2: Split & route
python3 pipeline/step2_split_route.py output/cleaned.jsonl output/matched.jsonl output/mismatched.jsonl

# Step 3: Auto-chunk matched entries
python3 pipeline/step3_auto_chunk.py output/matched.jsonl output/chunks_matched.jsonl

# Step 4: LLM align mismatched entries
python3 pipeline/step4_llm_align.py output/mismatched.jsonl output/chunks_llm.jsonl

# Step 5: Merge results
python3 pipeline/step5_merge.py output/chunks_matched.jsonl output/chunks_llm.jsonl output/final.jsonl
```

## Input Format

JSONL file with English-Hindi pairs:

```json
{"english": "This is a sample sentence.", "hindi": "यह एक नमूना वाक्य है।"}
{"english": "Another example here.", "hindi": "यहाँ एक और उदाहरण है।"}
```

## Output Format

JSONL file with aligned chunks (1-3 sentences each):

```json
{"english": "Clean English sentence 1. Sentence 2. Sentence 3.", "hindi": "साफ हिंदी वाक्य 1। वाक्य 2। वाक्य 3।"}
{"english": "Another aligned chunk.", "hindi": "एक और संरेखित खंड।"}
```

## Performance

See [PERFORMANCE.md](PERFORMANCE.md) for detailed benchmarks.

### Quick Estimates (5,000 entries)

| Provider | Time | Cost |
|----------|------|------|
| OpenRouter (Gemini) | ~6-7 min | $3-5 |
| OpenAI (gpt-4o-mini) | ~3.5 hours | $6-8 |

**Tip:** Use OpenRouter with Gemini models for best speed/cost ratio!

## Pipeline Steps

### Step 1: Basic Cleaning
- Remove extra whitespace and newlines
- Fix encoding issues
- Normalize punctuation
- Remove artifacts (page numbers, headers)
- **Speed:** ~10 sec for 5000 entries

### Step 2: Split & Route
- Split text into sentences (language-aware)
- Route by sentence count match:
  - **Matched** (~4%) → Auto-chunk (no LLM)
  - **Mismatched** (~96%) → LLM alignment
- **Speed:** ~5 sec for 5000 entries

### Step 3: Auto-Chunk (Phase 1)
- 1-to-1 sentence pairing
- Group into 3-sentence chunks
- No API calls needed
- **Speed:** ~2 sec for 200 entries

### Step 4: LLM Clean + Align (Phase 2)
- AI-powered cleaning AND alignment in ONE call
- Parallel processing with checkpoints
- Handles complex misalignment cases
- **Speed:** ~6 min (OpenRouter) for 5000 entries

### Step 5: Merge
- Combine Phase 1 + Phase 2 results
- Deduplicate chunks
- Generate quality statistics
- **Speed:** ~1 sec

## Troubleshooting

### API Key Error
```
Error: API key and base URL must be provided
```
**Solution:** Create `.env` file from `.env.example` and add your API credentials

### Rate Limit Errors
```
Rate limit hit. Waiting...
```
**Solution:** Reduce `LLM_MAX_WORKERS` in `.env` or wait for automatic retry

### Checkpoint Recovery
If pipeline is interrupted, simply re-run the same command. It will resume from the last checkpoint.

To start fresh:
```bash
rm -rf checkpoints/
```

### Empty Output
**Solution:** Check that input file has valid JSON on each line with both `english` and `hindi` fields

## Repository Structure

```
BilingualForge/
├── pipeline/              # Core pipeline scripts
│   ├── step1_basic_clean.py
│   ├── step2_split_route.py
│   ├── step3_auto_chunk.py
│   ├── step4_llm_align.py
│   └── step5_merge.py
├── utils/                 # Utility modules
│   ├── checkpoint_manager.py
│   ├── parallel_processor.py
│   ├── api_handler.py
│   └── performance_tracker.py
├── examples/              # Sample files
│   ├── sample_input.jsonl
│   └── sample_output.jsonl
├── run_pipeline.sh        # Automation script
├── requirements.txt       # Dependencies
├── .env.example          # API config template
├── README.md             # This file
└── PERFORMANCE.md        # Benchmarks
```

## Contributing

Contributions welcome! Please ensure code follows clean code principles:
- Single responsibility
- Type hints on all functions
- Docstrings for modules and functions
- Proper error handling

## License

MIT License - feel free to use for your projects!

## Credits

Built with ❤️ for the bilingual NLP community
