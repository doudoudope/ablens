# Skill: experiment-parser

## Purpose
Parse raw experiment data into structured format.

## Input
Raw experiment data — could be JSON, CSV, or plain text description.

## Steps
1. Extract:
   - Experiment ID and name
   - Start date and duration (days running)
   - Traffic split (control % vs treatment %)
   - Sample sizes (control N, treatment N)
   - Primary metric (e.g. DAU, retention, crash rate, engagement)
   - Secondary metrics if present
   - Current metric values for control and treatment

2. Flag if anything is missing:
   - No sample size → can't assess significance
   - No primary metric defined → ask user to clarify
   - Duration < 7 days → warn about novelty effect

## Output (structured)
```
Experiment: {name} ({id})
Duration: {X} days
Traffic: {control%} control / {treatment%} treatment
Samples: {control_n} control / {treatment_n} treatment
Primary metric: {metric_name}
  Control: {control_value}
  Treatment: {treatment_value}
  Observed lift: {lift%}
Secondary metrics: {list}
```
