# Claude agent results: 10 held-out weeks, 40 planted anomalies

One simulated dataset, one run per week. Not a real-world accuracy figure.

| Method | Caught | Label right, of caught | Caught and labeled right | False alarms per week | in quiet weeks |
|---|---|---|---|---|---|
| Claude agent | 82% (33/40, 95% CI 68%-91%) | 97% (32/33, 95% CI 85%-99%) | 80% (32/40, 95% CI 65%-90%) | 0.2 | 0.5 |
| Detector + fixed rules | 75% (30/40, 95% CI 60%-86%) | 80% (24/30, 95% CI 63%-90%) | 60% (24/40, 95% CI 45%-74%) | 1.7 | 1.5 |
| Simple 30% rule + fixed rules | 70% (28/40, 95% CI 55%-82%) | 75% (21/28, 95% CI 57%-87%) | 52% (21/40, 95% CI 37%-67%) | 140.5 | 123.0 |

On the 30 anomalies both reported: Claude labeled 29 right, the fixed rules 24.

## By type

| label | kind | planted | caught | labeled_right |
|---|---|---|---|---|
| business_signal | campaign_surge | 2 | 0 | 0 |
| business_signal | mix_shift | 4 | 4 | 4 |
| business_signal | new_provider | 4 | 4 | 4 |
| business_signal | provider_stop | 4 | 3 | 3 |
| business_signal | provider_surge | 4 | 2 | 2 |
| business_signal | territory_decline | 2 | 2 | 1 |
| business_signal | territory_drop | 2 | 1 | 1 |
| data_problem | duplicate_provider | 4 | 4 | 4 |
| data_problem | duplicate_territory | 2 | 2 | 2 |
| data_problem | late_orders | 2 | 2 | 2 |
| data_problem | missing_feed | 2 | 2 | 2 |
| data_problem | partial_feed | 2 | 2 | 2 |
| data_problem | provider_split | 4 | 3 | 3 |
| data_problem | territory_remap | 2 | 2 | 2 |

## With and without a helpful log or event entry

| trace | planted | caught | labeled_right |
|---|---|---|---|
| log/event entry exists | 22 | 18 | 17 |
| no log/event entry | 18 | 15 | 15 |

## Missed or mislabeled

| week | planted | size | truth | Claude | detector flagged it |
|---|---|---|---|---|---|
| 2026-08-10 | campaign_surge | medium | business_signal | not reported | no |
| 2026-09-21 | provider_split | small | data_problem | not reported | no |
| 2026-11-02 | provider_surge | medium | business_signal | not reported | no |
| 2026-11-23 | territory_decline | large | business_signal | data_problem | yes |
| 2026-11-23 | campaign_surge | small | business_signal | not reported | no |
| 2026-11-23 | provider_surge | small | business_signal | not reported | no |
| 2026-12-14 | territory_drop | small | business_signal | not reported | no |
| 2026-12-14 | provider_stop | small | business_signal | not reported | no |

## False alarms

| week | finding | label | confidence |
|---|---|---|---|
| 2026-08-31 | PRV-0256, T03's largest colonoscopy provider, placed no orders this week | business_signal | low |
| 2026-12-14 | T01: PRV-0246 has sent no orders for two weeks | business_signal | low |
