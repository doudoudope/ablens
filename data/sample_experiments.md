# Sample A/B Experiment Data for Demo

## Experiment 1: Camera Timer Feature (SHIP scenario)
experiment_name: "camera-timer-v2"
control_metric: 0.42        # engagement rate
treatment_metric: 0.457     # engagement rate  
control_n: 15420
treatment_n: 15380
metric_name: "engagement_rate"
days_running: 14
control_crash_rate: 0.8
treatment_crash_rate: 0.82
expected_split: 50

## Experiment 2: Aspect Ratio UI (ROLLBACK scenario)
experiment_name: "aspect-ratio-redesign"
control_metric: 0.38
treatment_metric: 0.41
control_n: 8200
treatment_n: 8150
metric_name: "engagement_rate"
days_running: 10
control_crash_rate: 1.2
treatment_crash_rate: 2.8      # crash rate spiked → ROLLBACK
expected_split: 50

## Experiment 3: Lens Filter Suggestions (WAIT scenario)
experiment_name: "lens-suggestions"
control_metric: 0.31
treatment_metric: 0.33
control_n: 450              # under-powered → WAIT
treatment_n: 443
metric_name: "lens_engagement"
days_running: 3
control_crash_rate: 0.5
treatment_crash_rate: 0.5
expected_split: 50
