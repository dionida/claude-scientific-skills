# Claude API Models Guide — 2026 March

> **Latest Update**: March 14, 2026 | Haiku 4.5 & Opus 4.6 now available

---

## 📊 Current Model Portfolio

### ✅ Latest (Recommended)

| Model | ID | Context | Input | Output | Use Case |
|-------|-----|---------|-------|--------|----------|
| **Opus 4.6** | `claude-opus-4-6` | 200K | $15/M | $75/M | Complex reasoning, R&D, multi-step workflows |
| **Sonnet 4.6** | `claude-sonnet-4-6` | 200K | $3/M | $15/M | ✅ **BEST FOR MOST TASKS** |
| **Haiku 4.5** | `claude-haiku-4-5-20251001` | 200K | $0.80/M | $4/M | Bulk processing, simple classification |

### ⚠️ Legacy (Migration Required by April 19, 2026)

| Model | ID | Sunset Date | Action |
|-------|-----|-------------|--------|
| Claude Haiku 3 | `claude-3-haiku-20240307` | Apr 19, 2026 | **MIGRATE TO HAIKU 4.5** |
| Sonnet 4.5 | `claude-sonnet-4-5-20250929` | TBD | Migrate to Sonnet 4.6 |

---

## 🎯 Model Selection Guide

### When to Use Each Model

**Claude Opus 4.6** — Advanced Reasoning
- Complex multi-step reasoning
- Novel research problems
- Architecture/system design decisions
- Cost: ~5x more than Sonnet

**Claude Sonnet 4.6** — Balanced (RECOMMENDED)
- General development & coding
- Document generation
- Data transformation pipelines
- Agent/team workflows
- **Cost**: $3-15/M tokens (baseline)
- **Speed**: Fast (2-3s typical)

**Claude Haiku 4.5** — Fast & Cheap
- Classification & categorization
- Summarization (small docs)
- Batch processing (10K+ items)
- Real-time chat/API responses
- **Cost**: 1/10th of Sonnet
- **Speed**: <1s typical

---

## 🔄 Migration Path: Haiku 3 → Haiku 4.5

### Why Migrate?
- Haiku 3 **retires April 19, 2026** (36 days)
- Haiku 4.5 is **faster** (2-3x) & **cheaper** ($0.80 vs $0.80 input, but smarter output)
- Better quality for classification/summarization tasks

### Steps
```python
# OLD (retiring)
client.messages.create(
    model="claude-3-haiku-20240307",
    ...
)

# NEW (use this now)
client.messages.create(
    model="claude-haiku-4-5-20251001",
    ...
)
```

### Testing Checklist
- [ ] Run integration tests with new model ID
- [ ] Verify output quality (manual spot-check 10-20 samples)
- [ ] Monitor latency (should improve or stay similar)
- [ ] Check token usage (usually decreases)

---

## 💰 Cost Comparison (per 1M tokens)

### Input Prices
```
Haiku 4.5:    $0.80    ✅ CHEAPEST
Sonnet 4.6:   $3.00    (4x more than Haiku)
Opus 4.6:     $15.00   (19x more than Haiku)
```

### Output Prices
```
Haiku 4.5:    $4.00    ✅ CHEAPEST
Sonnet 4.6:   $15.00   (4x more than Haiku)
Opus 4.6:     $75.00   (19x more than Haiku)
```

### Batch API Discount
- **50% off** when using Batch API (daily processing)
- Best for: Summarization, classification of 1K+ docs
- Latency: 24h typical (acceptable for batch jobs)

### Cost Example: 1M Document Classification
```
Haiku 4.5:
  Input:  1M docs × 500 tokens = 500M tokens → $400
  Output: 500M tokens × $4/M = $2,000
  Total: $2,400 (with batch: $1,200)

Sonnet 4.6:
  Input:  500M × $3/M = $1,500
  Output: 500M × $15/M = $7,500
  Total: $9,000 (with batch: $4,500)
  Difference: 3.75x more expensive
```

---

## 🛠️ Available Features (All Models)

✅ Vision (image input)
✅ Tool use (function calling)
✅ Streaming
✅ System prompts
✅ Extended thinking (Opus/Sonnet)
✅ 200K context window
✅ Batch API
✅ Vision API

---

## 📋 Quick Decision Table

```
Task                              Recommended Model     Why
───────────────────────────────────────────────────────────────
Simple classification             Haiku 4.5            Fastest, cheapest
Summarization (short docs)        Haiku 4.5            Good quality, cheap
General coding                    Sonnet 4.6 ✅        Best balance
Complex algorithm design          Opus 4.6             Best reasoning
Bulk batch processing (1K+ items) Haiku 4.5 + Batch    50% discount
```

---

## 🔍 Implementation Notes

### For claude-scientific-skills Repo

**Skills using Haiku 3** (must migrate):
- [ ] Document classifier
- [ ] Batch summarizer
- [ ] Laboratory notebook analyzer

**Skills using Sonnet 4.5** (should upgrade):
- [ ] Code reviewer
- [ ] Hypothesis generator
- [ ] Experiment planner

### Testing After Migration

```bash
# Run skill tests with new model
pytest scientific-skills/*/tests/ -k "classification or summarization"

# Compare quality metrics
# - Precision/recall for classifiers
# - Summary ROUGE scores
# - User feedback on output
```

---

## 📞 Support & Resources

- **Anthropic Docs**: https://docs.anthropic.com/claude/reference/models-overview
- **Pricing Calculator**: https://www.anthropic.com/pricing
- **Migration Checklist**: See "Migration Path" section above

---

*Last Updated: March 14, 2026*
*Status: All information current as of this date*
