# Skill: stats-analyzer

## Purpose
Calculate statistical significance and assess result reliability.

## Input
Parsed experiment data from experiment-parser.

## Steps

### 1. Calculate relative lift
lift = (treatment - control) / control * 100

### 2. Assess sample size adequacy
Minimum recommended per variant: 1000 samples for most mobile metrics.
For rare events (crash rate < 1%): need 10,000+ per variant.
Flag if under-powered.

### 3. Check for Sample Ratio Mismatch (SRM)
Expected split vs actual split should be within 1%.
Example: 50/50 split but getting 48/52 → SRM detected → results unreliable.

### 4. Estimate confidence level
- Large lift (>5%) + large samples (>10k) → HIGH confidence
- Moderate lift (2-5%) + adequate samples → MEDIUM confidence  
- Small lift (<2%) or small samples → LOW confidence
- Negative lift → flag immediately

### 5. Check for metric conflicts
Primary metric up but secondary metric (e.g. crash rate) also up → conflict.
Must flag before recommending ship.

## Output
```
Lift: {+/-X%} on {metric}
Confidence: HIGH / MEDIUM / LOW
Sample size: ADEQUATE / UNDER-POWERED ({n} per variant, need {min})
SRM detected: YES / NO
Metric conflicts: {list or none}
```
