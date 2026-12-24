# Held-out detector results: 20 simulated datasets, 800 planted anomalies

Simulated data. These are not real-world accuracy figures.

| Method | Caught | Label right, of caught | Caught and labeled right | False alarms per week | in quiet weeks |
|---|---|---|---|---|---|
| Detector + fixed rules | 82% (657/800, 95% CI 79%-85%) | 81% (529/657, 95% CI 77%-83%) | 66% (529/800, 95% CI 63%-69%) | 1.9 | 1.4 |
| Simple 30% rule + fixed rules | 68% (547/800, 95% CI 65%-72%) | 77% (421/547, 95% CI 73%-80%) | 53% (421/800, 95% CI 49%-56%) | 136.6 | 123.4 |

## Detector catch rate by type and size

| label | kind | small | medium | large | all | labeled right (rules), of caught |
|---|---|---|---|---|---|---|
| business_signal | campaign_surge | 40% | 44% | 92% | 57% | 100% |
| business_signal | mix_shift | 59% | 100% | 100% | 82% | 100% |
| business_signal | new_provider | 100% | 100% | 100% | 100% | 100% |
| business_signal | provider_stop | 83% | 100% | 96% | 91% | 100% |
| business_signal | provider_surge | 16% | 61% | 67% | 45% | 100% |
| business_signal | territory_decline | 75% | 75% | 75% | 75% | 90% |
| business_signal | territory_drop | 42% | 65% | 91% | 65% | 100% |
| data_problem | duplicate_provider | 75% | 56% | 63% | 65% | 69% |
| data_problem | duplicate_territory | 75% | 100% | 100% | 95% | 61% |
| data_problem | late_orders | 92% | 100% | 100% | 98% | 100% |
| data_problem | missing_feed | 100% | 100% | 100% | 100% | 100% |
| data_problem | partial_feed | 100% | 100% | 100% | 100% | 100% |
| data_problem | provider_split | 85% | 97% | 100% | 94% | 0% |
| data_problem | territory_remap | 92% | 100% | 100% | 98% | 51% |
