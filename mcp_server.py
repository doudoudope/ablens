"""
ABLens MCP Server

Exposes A/B experiment analysis tools as MCP-compliant endpoints.
Can be invoked from Claude Code or any MCP-compatible client.

Usage:
    python mcp_server.py

Add to .mcp.json:
    {
      "mcpServers": {
        "ablens": {
          "command": "python",
          "args": ["/path/to/ablens/mcp_server.py"]
        }
      }
    }
"""

import json
import math
import os
from datetime import datetime
from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("ablens")

MEMORY_DIR = Path(__file__).parent / "memory" / "experiments"
MEMORY_DIR.mkdir(parents=True, exist_ok=True)

# ── Stats helpers ──────────────────────────────────────────────────────────────

def calculate_lift(control: float, treatment: float) -> float:
    if control == 0:
        return 0
    return round((treatment - control) / control * 100, 2)

def assess_confidence(lift_pct: float, control_n: int, treatment_n: int) -> str:
    min_n = min(control_n, treatment_n)
    abs_lift = abs(lift_pct)

    if min_n >= 10000 and abs_lift >= 5:
        return "HIGH"
    elif min_n >= 1000 and abs_lift >= 2:
        return "MEDIUM"
    else:
        return "LOW"

def check_srm(control_n: int, treatment_n: int,
              expected_control_pct: float, expected_treatment_pct: float) -> bool:
    total = control_n + treatment_n
    if total == 0:
        return False
    actual_control_pct = control_n / total * 100
    return abs(actual_control_pct - expected_control_pct) > 1.0

# ── MCP Tools ──────────────────────────────────────────────────────────────────

@mcp.tool()
def analyze_experiment(
    experiment_name: str,
    control_metric: float,
    treatment_metric: float,
    control_n: int,
    treatment_n: int,
    metric_name: str,
    days_running: int,
    control_crash_rate: float = 0.0,
    treatment_crash_rate: float = 0.0,
    expected_split: float = 50.0
) -> str:
    """
    Full A/B experiment analysis pipeline.
    Calculates lift, confidence, detects anomalies, and gives ship/rollback recommendation.

    Args:
        experiment_name: Name or ID of the experiment
        control_metric: Primary metric value for control group
        treatment_metric: Primary metric value for treatment group
        control_n: Sample size for control group
        treatment_n: Sample size for treatment group
        metric_name: Name of the primary metric (e.g. 'DAU', 'retention', 'engagement')
        days_running: How many days the experiment has been running
        control_crash_rate: Crash rate % for control (default 0)
        treatment_crash_rate: Crash rate % for treatment (default 0)
        expected_split: Expected control traffic % (default 50)

    Returns:
        Full analysis report with recommendation
    """
    # Step 1 — Calculate stats
    lift = calculate_lift(control_metric, treatment_metric)
    confidence = assess_confidence(lift, control_n, treatment_n)
    srm = check_srm(control_n, treatment_n, expected_split, 100 - expected_split)
    crash_increase = treatment_crash_rate - control_crash_rate
    min_n = min(control_n, treatment_n)

    # Step 2 — Detect anomalies
    anomalies = []
    criticals = []

    if crash_increase > 0.5:
        criticals.append(f"Crash rate increased by {crash_increase:.2f}% in treatment")
    if srm:
        anomalies.append("Sample Ratio Mismatch detected — actual split differs from configured split by >1%")
    if days_running < 7:
        anomalies.append(f"Only {days_running} days running — novelty effect may inflate results")
    if lift > 0 and crash_increase > 0:
        anomalies.append(f"Metric conflict: {metric_name} up but crash rate also up")

    # Step 3 — Make recommendation
    if criticals:
        recommendation = "ROLLBACK 🔴"
        reason = f"Critical issue: {criticals[0]}. Do not ship regardless of other metrics."
        next_step = "Rollback treatment immediately and investigate crash increase."
    elif lift < 0 and confidence in ["HIGH", "MEDIUM"]:
        recommendation = "ROLLBACK 🔴"
        reason = f"{metric_name} decreased by {abs(lift):.1f}% with {confidence} confidence."
        next_step = "Rollback treatment. Investigate why the feature hurt the metric."
    elif srm:
        recommendation = "INVESTIGATE 🔍"
        reason = "Sample Ratio Mismatch means the results cannot be trusted."
        next_step = "Fix the logging or assignment bug, then re-run the experiment."
    elif confidence == "LOW" or days_running < 7:
        recommendation = "WAIT 🟡"
        days_needed = max(7 - days_running, 0)
        reason = f"Not enough data yet. {'Under-powered sample size.' if min_n < 1000 else f'Only {days_running} days running.'}"
        next_step = f"Check again in {days_needed} days. Need at least 1000 samples per variant."
    elif anomalies:
        recommendation = "INVESTIGATE 🔍"
        reason = f"Promising results but {len(anomalies)} issue(s) need review before shipping."
        next_step = f"Investigate: {anomalies[0]}"
    else:
        recommendation = "SHIP 🟢"
        reason = f"{metric_name} improved by {lift:.1f}% with {confidence} confidence over {days_running} days."
        next_step = "Proceed with full rollout. Monitor crash rate for 24h post-launch."

    # Step 4 — Format report
    anomaly_section = ""
    if criticals:
        anomaly_section = "\n".join(f"🔴 CRITICAL: {c}" for c in criticals)
    elif anomalies:
        anomaly_section = "\n".join(f"🟡 WARNING: {a}" for a in anomalies)
    else:
        anomaly_section = "🟢 CLEAR: No anomalies detected"

    report = f"""📊 *ABLens Analysis*

*Experiment:* {experiment_name}
*Duration:* {days_running} days | *Traffic:* {expected_split:.0f}/{100-expected_split:.0f} split
*Samples:* {control_n:,} control / {treatment_n:,} treatment

---

*Primary Metric:* {metric_name}
Control: {control_metric} → Treatment: {treatment_metric}
Lift: *{'+' if lift > 0 else ''}{lift:.1f}%* | Confidence: {confidence}

*Anomalies*
{anomaly_section}

---

*Recommendation: {recommendation}*
{reason}

*Next step:* {next_step}

---
🔎 Fresh analysis"""

    # Step 5 — Save to memory
    memory_file = MEMORY_DIR / f"{experiment_name.replace(' ', '_')}.json"
    memory_data = {
        "experiment_name": experiment_name,
        "analyzed_at": datetime.now().isoformat(),
        "lift": lift,
        "confidence": confidence,
        "recommendation": recommendation,
        "days_running": days_running,
        "anomalies": anomalies + criticals,
    }
    memory_file.write_text(json.dumps(memory_data, indent=2))

    return report


@mcp.tool()
def check_experiment_history(experiment_name: str) -> str:
    """
    Check if this experiment has been analyzed before and return historical context.

    Args:
        experiment_name: Name or ID of the experiment

    Returns:
        Previous analysis summary or 'no history found'
    """
    memory_file = MEMORY_DIR / f"{experiment_name.replace(' ', '_')}.json"
    if not memory_file.exists():
        return f"No history found for experiment: {experiment_name}"

    data = json.loads(memory_file.read_text())
    return f"""Previous analysis found:
Experiment: {data['experiment_name']}
Analyzed at: {data['analyzed_at']}
Lift: {data['lift']:+.1f}%
Confidence: {data['confidence']}
Recommendation: {data['recommendation']}
Days running at time: {data['days_running']}
Anomalies: {', '.join(data['anomalies']) if data['anomalies'] else 'none'}"""


@mcp.tool()
def list_active_experiments() -> str:
    """
    List all experiments that have been analyzed, with their latest recommendations.

    Returns:
        Summary table of all tracked experiments
    """
    files = list(MEMORY_DIR.glob("*.json"))
    if not files:
        return "No experiments tracked yet."

    rows = []
    for f in sorted(files, key=lambda x: x.stat().st_mtime, reverse=True):
        data = json.loads(f.read_text())
        rows.append(
            f"{data['experiment_name']:<30} "
            f"{data['lift']:>+6.1f}%  "
            f"{data['confidence']:<8} "
            f"{data['recommendation']}"
        )

    header = f"{'Experiment':<30} {'Lift':>7}  {'Confidence':<8} Recommendation"
    separator = "-" * 70
    return f"{header}\n{separator}\n" + "\n".join(rows)


@mcp.tool()
def quick_significance_check(
    control_n: int,
    treatment_n: int,
    control_metric: float,
    treatment_metric: float
) -> str:
    """
    Quick check: is this lift likely significant? No full analysis, just a fast sanity check.

    Args:
        control_n: Control sample size
        treatment_n: Treatment sample size
        control_metric: Control metric value
        treatment_metric: Treatment metric value

    Returns:
        Quick verdict on whether the result is worth analyzing further
    """
    lift = calculate_lift(control_metric, treatment_metric)
    confidence = assess_confidence(lift, control_n, treatment_n)
    min_n = min(control_n, treatment_n)

    if min_n < 100:
        return f"⚠️ Way too early — only {min_n} samples per variant. Come back with at least 1,000."
    elif min_n < 1000:
        return f"🟡 Under-powered ({min_n} samples). Lift is {lift:+.1f}% but need more data to be sure."
    elif confidence == "LOW":
        return f"🟡 Lift is {lift:+.1f}% but too small to be confident. Keep running."
    else:
        return f"{'🟢' if lift > 0 else '🔴'} Lift is {lift:+.1f}% with {confidence} confidence. Worth a full analysis."


# ── Run ────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("📊 ABLens MCP Server starting...")
    mcp.run(transport="stdio")
