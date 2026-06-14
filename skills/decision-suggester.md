# Skill: decision-suggester

## Purpose
Synthesize stats + anomaly results into a clear ship/rollback/wait recommendation.

## Decision Tree

### SHIP 🟢
- Confidence: HIGH or MEDIUM
- No CRITICAL anomalies
- No crash rate increase
- Primary metric positive lift
- Experiment running > 7 days

### ROLLBACK 🔴
- Crash rate increased > 0.5%
- Primary metric negative lift with HIGH confidence
- CRITICAL anomaly detected

### WAIT 🟡
- Confidence: LOW (under-powered)
- Experiment running < 7 days (novelty effect risk)
- SRM detected (fix logging first, then re-run)
- Recommendation: check again in {X} days

### INVESTIGATE 🔍
- Metric conflicts detected
- Inconsistent results across segments
- Something looks wrong but not clearly bad

## Output
```
Recommendation: SHIP / ROLLBACK / WAIT / INVESTIGATE
Reason: {1-2 sentence plain English explanation}
Next step: {concrete action}
Check again: {date, if WAIT}
```
