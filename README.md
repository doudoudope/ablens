# ABLens 📊

AI-powered A/B experiment monitoring agent.
Paste experiment data → get statistical analysis + ship/rollback recommendation.

## Architecture

Same instruction-first agentic design as CrashLens:
- `SOUL.md` — pipeline orchestration
- `skills/` — modular analysis capabilities
- `memory/experiments/` — persistent experiment history
- `mcp_server.py` — MCP-compliant server for Claude Code

## MCP Tools

| Tool | Purpose |
|---|---|
| `analyze_experiment` | Full pipeline: stats + anomaly detection + recommendation |
| `check_experiment_history` | Look up previous analysis for an experiment |
| `list_active_experiments` | Dashboard of all tracked experiments |
| `quick_significance_check` | Fast sanity check before full analysis |

## Setup

```bash
pip install mcp requests
```

Add `.mcp.json` to your project root, then:

```bash
claude
```

## Demo Scenarios

### SHIP 🟢 — Camera Timer Feature
```
analyze experiment "camera-timer-v2":
control engagement: 0.42, treatment: 0.457
15,420 control / 15,380 treatment samples
running 14 days, crash rate: 0.8% vs 0.82%
```

### ROLLBACK 🔴 — Aspect Ratio Redesign  
```
analyze experiment "aspect-ratio-redesign":
control engagement: 0.38, treatment: 0.41
8,200 control / 8,150 treatment samples
running 10 days, crash rate: 1.2% vs 2.8%
```

### WAIT 🟡 — Lens Suggestions
```
analyze experiment "lens-suggestions":
control lens engagement: 0.31, treatment: 0.33
450 control / 443 treatment samples
running 3 days
```

## Project Structure
```
ablens/
├── SOUL.md
├── mcp_server.py
├── skills/
│   ├── experiment-parser.md
│   ├── stats-analyzer.md
│   ├── anomaly-detector.md
│   ├── decision-suggester.md
│   └── report-formatter.md
├── data/
│   └── sample_experiments.md
└── memory/
    └── experiments/
```
