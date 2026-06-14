# Skill: anomaly-detector

## Purpose
Detect red flags that would invalidate or complicate the experiment results.

## Checks

### 1. Crash Rate Increase
If treatment crash rate > control crash rate by more than 0.5% → CRITICAL
Never ship a feature that increases crash rate, regardless of other metrics.

### 2. Novelty Effect
If experiment has been running < 7 days → warn that early lift may not hold.
Users often engage more with anything new; check if lift is stable over time.

### 3. Sample Ratio Mismatch (SRM)
If actual traffic split deviates >1% from configured split → results are unreliable.
Common causes: logging bug, bot traffic, cache issues.

### 4. Metric Conflicts
Primary metric up + retention down → short-term gain, long-term risk.
Engagement up + crash rate up → feature is engaging but unstable.
Always flag conflicts explicitly.

### 5. Segment Anomalies
If you have segment data: check if lift is consistent across OS versions, devices.
A feature that works on Pixel but crashes on Samsung is not ready to ship.

## Output
```
🔴 CRITICAL: {issue} — do not ship
🟡 WARNING: {issue} — investigate before shipping
🟢 CLEAR: No anomalies detected
```
