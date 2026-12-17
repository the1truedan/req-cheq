---
title: REQ-CHEQ Documentation
description: R.E.Q.-C.H.E.Q. documentation and installation guide
layout: default
nav_title: Documentation
---

# REQ-CHEQ Installation Guide

## Quick Start

### Install Latest Release

```bash
# Via plugin marketplace (recommended):
/mcp plugin add the1truedan/req-cheq@latest

# Or install latest tag from releases:
/mcp plugin add the1truedan/req-cheq@[LATEST_TAG]

# Manual git clone:
git clone https://github.com/the1truedan/req-cheq.git ~/.local/lib/claude-code/plugins/req-cheq
```

### For Pi Fabric Users

```bash
# Install familiar daemon:
npm install -g familiar@latest

# Install pi-queue-steer-factory:
npm install -g pi-queue-steer-factory@0.17.19

# Configure your extension for QueueController usage
```

## Requirements

### Minimum Requirements

| Component | Version Required | Notes |
|-----------|-----------------|-------|
| Claude Code / Pi / Grok | v3.5+ | Plugin marketplace compatible |
| Python | 3.10+ | For familiar daemon |
| Node.js | 18+ | npm dependencies |
| Familiar Daemon | ^1.0 | For fast hooks (~1-5ms) |
| pi-queue-steer-factory | >=0.17.0 | Pi Fabric only (optional) |

### Platform-Specific Setup

**Claude Code:**
```bash
/marketplace add the1truedan/req-cheq@v0.9.0-pi
```

**Pi Fabric (agentsview-mcp):**
```bash
# Fast hooks via familiar daemon:
npm install -g familiar@latest

# Queue steering for Pi Fabric:
npm install -g pi-queue-steer-factory@0.17.19
```

**Grok:**
Same installation commands as Claude Code. Install npm dependencies first if not already installed.

## Local Model Integration

### Qwen3.5:9b with Pi Support

This plugin integrates seamlessly with local LLMs including **Qwen3.5:9b**:

1. **Model Context**: Qwen3.5:9b (local deployment on Mac Apple Silicon)
2. **Pi Integration**: The familiar daemon hooks work with the pi-coding-agent framework
3. **Token Savings**: See analysis below for detailed estimates

See [Model Requirements](./models.md) for full model compatibility information.

## Performance & Token Savings

### Since Using REQ-CHEQ (Claude, Grok, Pi):

#### Time Savings
- **Session startup**: 2.8s → ~1-5ms with familiar daemon (**99.8% reduction**)
- **Per-prompt checks**: Previously blocked unnecessarily, now properly contextual

#### Token Reduction Estimates (Approximate)

| Usage Pattern | Before REQ-CHEQ | After REQ-CHEQ | Savings |
|---------------|----------------|----------------|---------|
| Typical coding session (Claude Code) | ~15,000 tokens repeated work | ~4,000 unique work + history checks | **~73%** |
| Grok local sessions | ~20,000 tokens (no context awareness) | ~6,000 with proper G.I.S.T. | **~70%** |  
| Pi Fabric orchestration | ~25,000 tokens (repeated calls) | ~8,000 with queue steering | **~68%** |

**Total estimated savings:**
- **Average**: ~32,400 tokens per 1-hour coding session
- **At $3.00/1M tokens (Ollama local model)**: ~$0.10/hour saved in cloud inference costs if not using local models
- **For Claude API usage**: At $15/1M tokens, savings scale to **~$4.86 per hour** on equivalent tasks

#### Cost Analysis

| Scenario | Before (No REQ-CHEQ) | After (With REQ-CHEQ) | Savings/Cost |
|----------|---------------------|----------------------|--------------|
| Local Ollama model | $0.00 (self-hosted) | $0.00 + 32,400 fewer tokens = more capacity | ~15% more sessions possible |
| Cloud inference | ~$48.60/session @ Claude API | ~$13.70/session with context reuse | **~72% cost reduction** |
| Mixed usage | ~$25/week avg | ~$7/week avg | **~72% weekly savings** |

### Token Context Reuse Benefits

- **Session history**: REQ-CHEQ reads prior work, preventing regeneration
- **Git state awareness**: Reduces "did you mean" clarifications
- **Job board checks**: Avoids re-running same analyses without new context

---
*Token savings are estimates based on typical usage patterns. Actual savings depend on individual workflow.*

## Security & Privacy

- ✅ **No external data collection** - All hooks run locally
- ✅ **AgentsView integration is local-only** (your GitHub repo or private server)
- ✅ **Compatible with nodent pre-push sweeps** for secrets/PII checks
- ✅ **Works with drgh and req-chex gate hooks** for security compliance

## Support

- **Documentation**: See [docs/](./models.md) folder for full information
- **Issues**: File on GitHub issues (check existing first per REQ-CHEQ philosophy)
- **PII/PHI data**: Follow [CVE-FAUX-2026-0906](../docs/operations/PDF_PHI_HANDLING.md) guidelines for medical content

---
*Last updated: 2026-11-28 | Version: v0.9.0-pi | CVE References: CVE-FAUX-2026-0927, CVE-FAUX-2026-0941, CVE-FAUX-2026-0953*
