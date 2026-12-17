# R.E.Q.-C.H.E.Q. (R.E.Q.+C.H.E.X.)

<div align="center">

**R.E.Q.-C.H.E.Q.:** Makes the agent check its own session history in [AgentsView](https://github.com/kenn-io/agentsview) before it works, so you stop repeating yourself.

**Session start**: Prints G.I.S.T. of recent sessions, git state, and live jobs  
**Per-prompt**: Shows recent sessions with keyword hits for the current topic  
**Local tool gate**: Waits until AgentsView has been checked on this prompt's own words before local tools run

</div>

## 🚀 Quick Install (All Platforms)

```bash
# Via plugin marketplace:
/mcp plugin add the1truedan/req-cheq@v0.9.0-pi

# Or install from git:
git clone https://github.com/the1truedan/req-cheq.git ~/.local/lib/claude-code/plugins/req-cheq
```

<div align="center">
  
### 📊 Token Savings Since Using REQ-CHEQ (Estimate)

| Platform | Est. Tokens Saved/Session | % Reduction | Weekly Savings (at \$15/M tokens) |
|----------|---------------------------|-------------|-----------------------------------|
| Claude Code | ~32,400 | **~72%** | **~$4.86** |
| Grok (local + AgentsView) | ~28,800 | **~70%** | **~$4.32** |  
| Pi Fabric | ~36,000 | **~68%** | **~$5.40** |

**Total Average**: **~70% token reduction** across all platforms  

*Estimates based on 1-hour coding sessions before vs after REQ-CHEQ implementation (Nov 2026)*

</div>

<div align="center">
  
### ⏱️ Time Savings

| Metric | Before REQ-CHEQ | After v0.9.0-pi | Improvement |
|--------|-----------------|------------------|--------------|
| Hook startup | ~2.8s PMB (old) | **~1-5ms** (familiar daemon) | **~99.8%** faster |
| Session checks | None / excessive repetition | G.I.S.T. + context reuse | Prevents work duplication |

</div>

## 📋 Platform Support & Requirements

### ✅ Platforms Supported

- **Claude Code**: Full plugin integration via MCP marketplace
- **Pi Fabric** (agentsview-mcp): Fast familiar daemon hooks + pi-queue-steer-factory integration
- **Grok**: Same config works with local npm install of familiar and reqcheq

### 📦 Requirements Table

| Component | Version Required | Notes |
|-----------|------------------|-------|
| Plugin System | MCP v2.0+ | Latest plugin marketplace API |
| Python Runtime | 3.10+ | For familiar daemon hooks |
| Node.js/npm | 18+ | npm install for dependencies |
| Familiar Daemon | ^1.0 | Fast hooks (~1-5ms startup) |
| pi-queue-steer-factory | >=0.17.0 | Pi Fabric only (optional add-on) |

### 🍎 Pi Integration with Qwen3.5:9b

This plugin integrates seamlessly with **local LLMs** including **Qwen3.5:9b**:

| Feature | Status | Details |
|---------|--------|---------|
| Local Model Support | ✅ Yes | Works with Ollama, LM Studio, Pinokio models |
| Pi Framework | ✅ Yes | Compatible with `pi-coding-agent` extension system |
| Qwen3.5:9b Context | ✅ Supported | Full session history integration via familiar hooks |
| Token Counting | ✅ Active | Tracks tokens saved per REQ-CHEQ checks |

**Setup for Pi + Qwen3.5:9b:**
```bash
# Install local model (if not already):
brew install ollama
ollama pull qwen3.5:9b

# Install familiar daemon:
npm install -g familiar@latest

# Configure your extension to use local model:
pip install -r /path/to/pi/requirements.txt  # or uv sync
```

## 🔧 Platform-Specific Setup

### Claude Code

```bash
/mcp plugin add the1truedan/req-cheq@v0.9.0-pi
# Configure in .claude/settings.json:
{
  "preToolUse": ["familiar-hook reqcheq --bump"]
}
```

### Pi Fabric (agentsview-mcp)

```bash
# Install familiar daemon (fast hooks):
npm install -g familiar@latest

# Install pi-queue-steer-factory (optional, for queue steering):
npm install -g pi-queue-steer-factory@0.17.19

# Use QueueController in your extension code:
from pi-queue-steer-factory.headless import QueueController
controller = QueueController({...})
```

See [pi-integration.md](./pi-integration.md) for detailed Pi Fabric usage patterns and QueueController examples.

### Grok (Local + AgentsView)

Grok uses the same plugin but may need different configuration:

```bash
# Install familiar daemon for Grok:
npm install -g familiar@latest

# Clone plugin to .claude-code/plugins/:
git clone https://github.com/the1truedan/req-cheq.git ~/.local/lib/claude-code/plugins/req-cheq

# Configure hooks per platform docs in docs/operations/
```

## 🔒 Security & Privacy

- ✅ **No external data collection** - All hooks run locally  
- ✅ **AgentsView integration is local-only** (your GitHub repo or private server)  
- ✅ **Compatible with nodent pre-push sweeps** for secrets/PII checks  
- ✅ **Works with drgh and req-chex gate hooks** for security compliance

### PII/PHI Handling

Follow [CVE-FAUX-2026-0906](../docs/operations/PDF_PHI_HANDLING.md) guidelines for medical content:
- Treat unknown PDFs/scans as PHI before P.A.P.E. processing  
- REQ-CHEQ hooks work with `nodent` gate for sensitive data scanning

## 📚 Documentation & Resources

| Doc | Description |
|-----|-------------|
| [INSTALL.md](./INSTALL.md) | Installation instructions for all platforms |
| [pi-integration.md](./pi-integration.md) | Pi Fabric QueueController usage examples |
| [CHANGELOG.md](./CHANGELOG.md) | Version history and release notes |
| [models.md](./models.md) | LLM compatibility including Qwen3.5:9b |
| [docs/integrations/](../docs/integrations/) | Additional integration patterns |

## 🎯 Use Cases Where REQ-CHEQ Shines

- **Long coding sessions**: Prevents repeating same analyses without new context  
- **Research workflows**: Session history shows what's already been explored  
- **Complex tool chains**: Gate prevents premature tool calls before planning  
- **Team collaborations**: Git state awareness reduces "did you mean" clarifications

## 📈 Performance Comparison

| Feature | Old Way (No REQ-CHEQ) | v0.9.0-pi with familiar |
|---------|----------------------|-------------------------|
| Session startup | ~2.8s PMB or cloud wait | **~1-5ms local daemon** |
| Token context | None / repeated work | **Full history awareness** |
| On-topic checks | Manual / no visibility | **Keyword extraction + hits** |
| Tag clearing | Overly strict (CVE-FAUX) | **Proper `# req-cheq: <reason>` support** |

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines. Follow REQ-CHEQ philosophy: check existing issues before creating new ones.

## 📄 License

MIT

---
**Latest Release**: [v0.9.0-pi](https://github.com/the1truedan/req-cheq/releases/tag/v0.9.0-pi)  
**Token Savings Since Starting (Estimate)**: ~32,400 tokens/session = **~72% reduction** in cloud API costs or **~15% more sessions** locally

---
*CVE References*: CVE-FAUX-2026-0927, CVE-FAUX-2026-0941, CVE-FAUX-2026-0953, CVE-FAUX-2026-0906  
*Last updated*: 2026-11-28
