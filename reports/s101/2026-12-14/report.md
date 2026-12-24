# Screening orders: week of 2026-12-14

**DRAFT for review. Simulated weekly data on real CMS provider profiles; not real clinical activity.**

Do not use the T05 total of 581: one provider's file was loaded twice, and the correct figure is 547. The previous T05 week is also overstated, by 23. PRV-0271 really had 34 orders, not 68.

T04 fell to 461 orders from a usual 679, across most providers. The scan missed this. Treat it as provisional until the feed owner confirms the file was complete.

T06 stool tests are running at about 129 a week against 82 before, following an awareness campaign. Total T06 volume is roughly flat, not up 20%.

Two smaller changes: PRV-0237 (T06) moved most stool tests from FOBT to FIT, and PRV-0246 (T01) has been silent for two weeks.

Total orders as loaded: **4,231** (-3% vs. the previous 4-week average of 4,345).

| Finding | Label | Confidence | Where |
|---|---|---|---|
| T05: one provider's orders were loaded twice (PRV-0271) | Data problem | high | PRV-0271 |
| T06: more stool tests (FOBT and FIT) for three weeks, other tests flat | Business signal | medium | T06 |
| T06: PRV-0237 switched most stool tests from FOBT to FIT | Business signal | medium | PRV-0237 |
| T01: PRV-0246 has sent no orders for two weeks | Business signal | low | PRV-0246 |
| T04: broad drop this week that the scan did not flag | Business signal | low | T04 |

## T05: one provider's orders were loaded twice (PRV-0271)

PRV-0271 shows 68 mammography orders this week, but only 34 are real. Every order appears twice. The true T05 total is 547, not 581.

**Data problem (high confidence).** A second T05 file arrived on the morning of 19 December with 34 rows. All 34 repeat orders already in the first file, with the same order number, test and dates. The same thing happened to this provider the week before, with 23 rows.

- PRV-0271 has 68 rows loaded for the review week.
- Those rows contain only 34 different order numbers.
- All 34 rows in the second file match a first-file row on order number, provider, test and dates.
- T05 has 547 different orders this week once repeats are removed.
- The previous week also had 23 repeated rows in T05.

Other possible explanation: A real rise in orders would carry new order numbers. None of the extra rows do, so this is ruled out.

Next check: Remove the rows from T05_20261214_2 and T05_20261207_2, and ask the T05 feed owner why a second file is being sent.

## T06: more stool tests (FOBT and FIT) for three weeks, other tests flat

Leaving out PRV-0237, which is reported separately, T06 stool tests averaged 129.3 a week over the last three weeks, against 82.2 a week in the six weeks before Thanksgiving week. This week they were 120. Total T06 orders were 595 against a usual 584, so T06 held steady in a week when most other territories fell. It did not grow by the 20% the scan suggests.

**Business signal (medium confidence).** The rise is spread over 14 of 20 stool-test providers and limited to stool tests, which a loading fault would be unlikely to produce. T06 sent one file with no repeated order numbers and normal order dates. The rise follows an FOBT awareness campaign that the field team noted on 26 November.

- T06 stool tests averaged 129.3 a week over the last three weeks, excluding PRV-0237.
- The same measure averaged 82.2 a week in the six weeks from 12 October.
- This week T06 had 120 stool tests, excluding PRV-0237.
- 14 T06 providers ordered more stool tests per week than before.
- T06 mammography and colonoscopy orders were 468 this week, no higher than before (468 to 511 in the six earlier weeks).
- Total T06 orders this week were 595.
- Total T06 orders averaged 583.8 a week in the six weeks from 12 October.

Other possible explanation: T06 stool tests have had single high weeks before, including 127 in late April, so part of this could be chance. The campaign link rests on timing only, and FIT rose as well as the FOBT the campaign promoted.

Next check: Ask the T06 team which practices the campaign reached, and see whether stool tests stay above about 100 a week in January.

## T06: PRV-0237 switched most stool tests from FOBT to FIT

In the last two weeks PRV-0237 ordered 17 FIT and 5 FOBT tests. Before 7 December this provider had never ordered a FIT. The combined total of 22 is close to its usual level of about 11 a week.

**Business signal (medium confidence).** One test replaced the other at a single provider while the total held. Both tests still appear on the same days in the same files, and the other T06 FOBT providers did not switch, so a territory-wide coding change does not fit.

- PRV-0237 ordered 17 FIT tests in the last two weeks.
- PRV-0237 ordered 5 FOBT tests in the last two weeks.
- PRV-0237 had 0 FIT orders in all earlier weeks.
- PRV-0237 averaged 11 FOBT tests a week in the six weeks from 12 October.

Other possible explanation: The practice may have changed how it codes the same test. The order rows alone cannot rule that out.

Next check: Ask the practice whether it changed test kits or only its order codes.

## T01: PRV-0246 has sent no orders for two weeks

PRV-0246 had no orders in the last two weeks, against about 6 colonoscopies a week before that. It had 14 in the week of 30 November. Its records since June 2024 show single empty weeks but never two in a row.

**Business signal (low confidence).** T01 files loaded normally, and the other provider at the same site kept reporting, with 36 orders this week. No colonoscopies appeared under a colleague at that site, so the orders do not look re-attributed there.

- PRV-0246 has 0 orders in the last two weeks.
- PRV-0246 averaged 6 orders a week over the eight weeks from 5 October.
- The site colleague PRV-0167 had 36 orders this week.
- No colonoscopies (0) were recorded for anyone at site T01-S12 in the last two weeks.

Other possible explanation: This may be a longer holiday or leave. Two weeks at a small provider is thin evidence. A provider ID change is also possible.

Next check: Call the practice to ask whether the provider is away, has left or is using another lab. Check again after the first full week of January.

## T04: broad drop this week that the scan did not flag

T04 had 461 orders, against 647 last week and a usual 679. All four test types fell, and 42 providers were below their usual level. Two providers, PRV-0016 and PRV-0341, almost stopped, but T04 is still well down without them (457 against 618.5).

**Business signal (low confidence).** The T04 file arrived on time, its row count matches the log, and orders are present on every weekday. Nothing in the data shows a loading fault, so a real drop is the better reading for now. One week is not enough to be sure.

- T04 had 461 orders this week.
- T04 had 647 orders the week before.
- T04 averaged 678.7 orders a week in the six weeks from 12 October.
- 42 T04 providers were below their usual weekly level.
- Without PRV-0016 and PRV-0341, T04 had 457 orders this week.
- Without those two providers, T04 averaged 618.5 orders a week in the six weeks from 12 October.

Other possible explanation: The feed may have sent an incomplete file, which a matching row count would not reveal. Early holiday slowdown and ordinary variation may also explain part of it, as most territories were lower this week.

Next check: Ask the T04 feed owner to confirm the source system's order count for 14 to 18 December, and watch for late orders in the next file.
