# Performance Benchmarks

This document provides detailed performance metrics, cost estimates, and optimization recommendations for the BilingualForge pipeline.

## Benchmark Results

### 5,000 Entries

**With OpenRouter (Gemini Flash 1.5):**

| Step | Duration | Items Processed | Items/sec |
|------|----------|----------------|-----------|
| Step 1: Basic Clean | ~10 sec | 5,000 | 500 |
| Step 2: Split/Route | ~5 sec | 5,000 | 1,000 |
| Step 3: Auto-Chunk | ~2 sec | 200 (4%) | 100 |
| Step 4: LLM Align | ~6 min | 4,800 (96%) | 13-15 |
| Step 5: Merge | ~1 sec | 5,000 chunks | 5,000 |
| **Total** | **~6-7 min** | 5,000 | **12-14** |

**Cost:** ~$3-5 USD

---

**With OpenAI (gpt-4o-mini):**

| Step | Duration | Items Processed | Items/sec |
|------|----------|----------------|-----------|
| Step 1: Basic Clean | ~10 sec | 5,000 | 500 |
| Step 2: Split/Route | ~5 sec | 5,000 | 1,000 |
| Step 3: Auto-Chunk | ~2 sec | 200 (4%) | 100 |
| Step 4: LLM Align | ~3.5 hours | 4,800 (96%) | 0.4 |
| Step 5: Merge | ~1 sec | 5,000 chunks | 5,000 |
| **Total** | **~3.5 hours** | 5,000 | **0.4** |

**Cost:** ~$6-8 USD

---

### 50,000 Entries

**With OpenRouter (Gemini Flash 1.5):**

- **Duration:** ~1 hour
- **Cost:** ~$30-50 USD
- **Throughput:** 13-14 items/sec

**With OpenAI (gpt-4o-mini):**

- **Duration:** ~35 hours (1.5 days)
- **Cost:** ~$60-80 USD
- **Throughput:** 0.4 items/sec

---

### 100,000 Entries

**With OpenRouter (Gemini Flash 1.5):**

- **Duration:** ~2 hours
- **Cost:** ~$60-100 USD
- **Throughput:** 13-14 items/sec

**With OpenAI (gpt-4o-mini):**

- **Duration:** ~70 hours (3 days)
- **Cost:** ~$120-160 USD
- **Throughput:** 0.4 items/sec

---

## Cost Breakdown

### Per-Entry Costs

| Provider | Model | Cost/Entry | Notes |
|----------|-------|------------|-------|
| OpenRouter | Gemini Flash 1.5 | $0.0006-0.001 | Fastest, best value |
| OpenRouter | Gemini 2.0 Flash Exp | $0.0004-0.0008 | Experimental, cheapest |
| OpenAI | gpt-4o-mini | $0.0012-0.0016 | Slower due to rate limits |
| OpenAI | gpt-4o | $0.008-0.012 | Not recommended |

> **Note:** Only ~96% of entries need LLM processing. ~4% are auto-chunked for free.

### Cost Factors

1. **Input Length:** Longer texts = higher cost
2. **Complexity:** More misaligned sentences = longer prompts
3. **Provider Pricing:** Changes over time, check current rates
4. **Retry Rate:** Failed requests that need retries

---

## Speed Comparison

### Provider Speed Analysis

**OpenRouter Advantages:**
- Higher rate limits (100+ requests/min)
- Better parallel processing support
- Faster model responses (Gemini Flash)
- More stable API

**OpenAI Limitations:**
- Stricter rate limits (20-50 requests/min for tier 1-2)
- Longer queue times during peak hours
- Conservative retry policies

### Optimization Impact

| Optimization | Speed Gain | Notes |
|--------------|------------|-------|
| Matched auto-chunking | 4% faster | Skips LLM for matched entries |
| Parallel workers (15) | 15x faster | vs sequential processing |
| Checkpointing | No overhead | <1% impact on speed |
| Combined prompt | 2x faster | vs separate clean + align calls |

---

## Recommended Settings

### OpenRouter Configuration

```bash
# .env settings for OpenRouter
LLM_MAX_WORKERS=15-20        # High parallelism
LLM_RATE_LIMIT=100           # Generous limit
CHECKPOINT_INTERVAL=50       # Balance safety/speed
```

**Best for:**
- Large datasets (>10,000 entries)
- Time-sensitive projects
- Budget-conscious users

---

### OpenAI Configuration

```bash
# .env settings for OpenAI
LLM_MAX_WORKERS=5-10         # Lower to avoid rate limits
LLM_RATE_LIMIT=20            # Conservative (tier 1)
CHECKPOINT_INTERVAL=25       # More frequent saves
```

**Best for:**
- Small datasets (<5,000 entries)
- When OpenRouter is unavailable
- Enterprise API users with higher tiers

---

## Rate Limits by Tier

### OpenAI Tiers

| Tier | RPM Limit | Recommended Workers |
|------|-----------|---------------------|
| Free (Tier 0) | 3 | 1-2 |
| Tier 1 | 20 | 5-8 |
| Tier 2 | 50 | 10-15 |
| Tier 3+ | 100+ | 15-20 |

### OpenRouter

- **Default:** 100+ RPM
- **With credits:** Higher limits available
- **Recommended:** 15-20 workers for all users

---

## Optimization Tips

### 1. Input Preprocessing

**DO:**
- Remove empty entries before pipeline
- Deduplicate input data
- Filter out very short entries (<10 chars)

**DON'T:**
- Include test data in production runs
- Mix multiple sources without validation

### 2. Worker Configuration

**Formula:** `workers = min(rate_limit * 0.8, 20)`

**Examples:**
- Rate limit 100 → 20 workers (max)
- Rate limit 50 → 15 workers
- Rate limit 20 → 8 workers

### 3. Checkpoint Strategy

**High frequency (every 25):**
- More disk I/O
- Better recovery for unstable connections
- Recommended for OpenAI

**Low frequency (every 100):**
- Less overhead
- Faster overall processing
- Recommended for OpenRouter

### 4. Model Selection

**For Speed:**
1. `google/gemini-2.0-flash-exp` (fastest, experimental)
2. `google/gemini-flash-1.5` (fast, stable)
3. `gpt-4o-mini` (slower, reliable)

**For Quality:**
1. `gpt-4o` (best quality, expensive)
2. `gpt-4o-mini` (good quality, fast enough)
3. `google/gemini-flash-1.5` (good quality, fastest)

---

## Real-World Examples

### Example 1: News Article Dataset
- **Size:** 75,000 entries
- **Provider:** OpenRouter (Gemini Flash 1.5)
- **Settings:** 18 workers, checkpoint every 50
- **Duration:** 1 hour 25 minutes
- **Cost:** $45 USD
- **Success Rate:** 99.2%

### Example 2: Book Translation Dataset
- **Size:** 12,000 entries
- **Provider:** OpenAI (gpt-4o-mini)
- **Settings:** 8 workers, checkpoint every 25
- **Duration:** 8 hours 15 minutes
- **Cost:** $18 USD
- **Success Rate:** 98.8%

### Example 3: Small Legal Corpus
- **Size:** 3,500 entries
- **Provider:** OpenRouter (Gemini 2.0 Flash Exp)
- **Settings:** 15 workers, checkpoint every 50
- **Duration:** 4 minutes 30 seconds
- **Cost:** $2.10 USD
- **Success Rate:** 99.7%

---

## Monitoring Performance

### During Execution

Watch for these indicators:

**Good Performance:**
- Progress bar moving steadily
- Few retry messages
- Success rate >95%

**Poor Performance:**
- Many "Rate limit hit" messages
- Frequent retries
- Success rate <90%

**Solutions:**
1. Reduce `LLM_MAX_WORKERS`
2. Increase `retry_delay` in code
3. Switch to OpenRouter
4. Check internet connection

### After Execution

Review metrics:
- **Items/sec:** Should be 10-15 (OpenRouter) or 0.3-0.5 (OpenAI)
- **Success rate:** Should be >95%
- **Cost per entry:** Should match estimates above

---

## Future Optimizations

### Planned Improvements

1. **Batch Processing:** Group multiple entries per API call (2-3x speedup)
2. **Smart Caching:** Cache similar translations (reduce costs)
3. **Local Models:** Option for offline processing (free, slower)
4. **Adaptive Workers:** Auto-adjust based on rate limits

### Community Contributions

Help improve performance:
- Share your benchmarks
- Test new models
- Suggest optimizations

---

## Questions?

If your performance differs significantly from these benchmarks:

1. Check API tier/credits
2. Verify `.env` settings
3. Test with sample data
4. Open an issue with metrics

**Happy chunking! 🚀**
