# Skill: report-formatter

## Purpose
Format the final analysis into a clean Slack or Claude Code message.

## Template

```
📊 *ABLens Analysis*

*Experiment:* {name} ({id})
*Duration:* {X} days | *Traffic:* {split}
*Samples:* {control_n} control / {treatment_n} treatment

---

*Primary Metric:* {metric_name}
Control: {control_value} → Treatment: {treatment_value}
Lift: *{+/-X%}* | Confidence: {HIGH 🟢 / MEDIUM 🟡 / LOW 🔴}

*Anomalies*
{🔴 CRITICAL / 🟡 WARNING / 🟢 CLEAR}

---

*Recommendation: SHIP / ROLLBACK / WAIT / INVESTIGATE*
{1-2 sentence reason in plain English}

*Next step:* {concrete action}

---
_{cache_status}_
```

## Notes
- Lead with the recommendation, not the numbers.
- Use plain English for the reason — PMs and non-technical stakeholders read these too.
- If ROLLBACK, make it visually obvious (🔴 at the top).
- Keep under 30 lines.
