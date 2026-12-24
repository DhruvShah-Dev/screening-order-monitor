# What I learned building this

## 1. Ask whether the data exists before designing around it
Real weekly orders by provider are not public. Real annual provider volumes are. Combining real profiles with simulated weeks was more honest than hiding the gap, as long as every output says so.

## 2. A low catch rate can be a bug, not a threshold
The first detector caught 58% of planted anomalies. Loosening thresholds barely helped. Looking at individual misses did:

| What I saw | Cause | Fix |
|---|---|---|
| Clear 30% territory drops missed | The shared weekly factor was noisy, which inflated normal variation | Smooth yearly season plus one factor pooled over all tests |
| Changes missed after a realignment | Old baseline described a different set of providers | Rebuild history on current membership |
| A new drop marked "ongoing" | One provider changing tests had moved the territory total | Track status per test, and ignore flags one provider explains |
| Cut-off files missed | Totals fell only slightly | Check for empty weekdays |

The dev catch rate reached 81%, and the untouched test data gave 82%.

I also changed the simulation, because it stacked too many territory problems on top of each other. That made the task easier as well as more realistic, so part of the gain comes from there.

## 3. Let code count and let Claude investigate
Statistics are cheap and repeatable at finding *that* something changed. Claude was better at *why*: it compared duplicate rows that carried new order numbers, and matched one provider's fall to a new ID at the same site. Fixed rules never identified a split ID.

## 4. Make the model prove its numbers
Each claim comes with a query, and the server re-runs it before accepting the draft. All 207 numbers in the scored runs were reproduced. This does not prove the conclusion, so the reviewer still matters.

## 5. Keep the test honest
- Tune on some datasets, freeze, then score on others.
- Give the agent only what was known that week, and keep the answer key out of reach.
- Add traps: harmless warnings, irrelevant field notes, holidays, time off.
- Compare with simple baselines. "82% caught" means little until you see that a 30% rule catches 70% with 140 false alarms a week.
- Report ranges. With 40 cases, 80% could plausibly be 65% to 90%.

## 6. Failing safely is a feature
A bug broke the database tool on the first run. Claude reported the error and declined to submit anything rather than guess.

## What I would do next
1. Test on real, approved order data, where problems are messier.
2. Repeat each week several times to measure how much the answers vary.
3. Improve small campaign and surge detection, the weakest area.
4. Add a check for changes that hit every territory at once.
5. Feed reviewer decisions back into the evaluation set.
