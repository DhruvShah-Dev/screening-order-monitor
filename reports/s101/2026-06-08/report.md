# Screening orders: week of 2026-06-08

**DRAFT for review. Simulated weekly data on real CMS provider profiles; not real clinical activity.**

Do not trust the New England & NY (T01) total of 990: its file was loaded twice and the true figure is 495, a normal week. Territory totals for Southwest & Mountain (T07) and Great Lakes (T05) are also wrong. Nine T07 providers are recorded under T05, so T07 should read 595, not 521, and T05 586, not 660. T03 is overstated by one repeated order. Two changes are real: a new Kansas practice (PRV-0401) has placed 19 orders in two weeks, and PRV-0051 in T08 is moving from FOBT to FIT. Watch two usually busy providers with no orders this week, PRV-0338 (T01) and PRV-0204 (T07). One-week gaps are common among similar providers, so neither is reported as a finding.

Total orders as loaded: **4,886** (+15% vs. the previous 4-week average of 4,253).

| Finding | Label | Confidence | Where |
|---|---|---|---|
| New England & NY (T01) orders are double-counted: the weekly file was loaded twice | Data problem | high | T01 |
| Nine Southwest & Mountain (T07) providers are now recorded under Great Lakes (T05) | Data problem | high | T07, T05 |
| New gastroenterology practice in Central Plains (T06) has started ordering | Business signal | high | PRV-0401 |
| One Southeast (T03) provider's orders were sent twice, two weeks running | Data problem | high | PRV-0380 |
| Pacific (T08) provider is switching from FOBT to FIT stool tests | Business signal | high | PRV-0051 |

## New England & NY (T01) orders are double-counted: the weekly file was loaded twice

T01 shows 990 orders this week, but only 495 are distinct. The previous eight weeks averaged about 491, so true volume is normal.

**Data problem (high confidence).** Two files arrived for the week, about nine hours apart, with 495 rows each. Every order in the second file repeats one in the first: same order number, provider, test and dates. Real growth would bring new order numbers.

- T01 has 990 order rows loaded for the week.
- Only 495 of those are distinct source orders.
- All 495 rows in the second file match a first-file row on order number, provider, test and dates.
- T01 averaged 490.875 orders a week over the previous eight weeks.

Other possible explanation: A real doubling of orders. Ruled out because the second file contains no new orders.

Next check: Remove file T01_20260608_2 and rerun the T01 report. Ask the feed owner why it was sent twice.

## Nine Southwest & Mountain (T07) providers are now recorded under Great Lakes (T05)

Since the week of 1 June, all orders from nine T07 providers have been recorded under T05. This week that is 74 orders, 36 of them FOBT, which explains the T07 FOBT drop. With them put back, T07 has 595 orders rather than 521 and T05 has 586 rather than 660.

**Data problem (high confidence).** The nine providers kept ordering at their usual rate: 74 this week against about 69 a week before. Only the territory on the rows changed, for all nine in the same week. They are in AZ, NM, OK and TX, which are T07 states, and no reassignment is recorded in the territory history.

- 74 orders from T07-assigned providers were recorded under T05 this week.
- Nine T07-assigned providers have orders recorded under T05.
- The same nine providers averaged 69.125 orders a week under T07 in the eight weeks before the change.
- T07 FOBT shows 53 orders as recorded this week.
- Counting all T07-assigned providers, FOBT is 89 orders this week, in line with earlier weeks.
- The territory history table has 0 reassignments recorded.

Other possible explanation: T07 lost FOBT orders while T05 grew. Ruled out because the same providers' orders continue unchanged under the other territory. The move could be an intended realignment that was never recorded, but ordering would still be unchanged.

Next check: Ask sales operations whether the nine providers were meant to move. If not, restore T07 on their orders from 1 June. If so, record the move and restate the history.

## New gastroenterology practice in Central Plains (T06) has started ordering

PRV-0401 in Kansas placed its first orders in the week of 1 June: 15 that week and 4 this week, 19 in total. Most are COLO, with some FIT.

**Business signal (high confidence).** The provider record was created on 29 May at a site no other provider uses, and a field note on 1 June says a new practice was onboarded. Its orders have their own order numbers and arrived in the normal weekly files. No provider's orders stopped as it started.

- PRV-0401 has placed 19 orders in total.
- PRV-0401 placed 4 orders in the review week.
- PRV-0401 is the only provider (1) registered at its site.

Other possible explanation: An existing provider given a new ID. The nearest candidate, PRV-0251 (also Kansas gastroenterology), slowed at the same time, but it works from a different site, still ordered this week and never ordered FIT in recent weeks.

Next check: Have the T06 rep confirm the expected weekly volume, since orders fell from 15 to 4 in the second week.

## One Southeast (T03) provider's orders were sent twice, two weeks running

An extra T03 file repeated PRV-0380's orders: 1 this week and 9 last week. The provider's true COLO counts are 1 this week and 9 last week, against about 8 a week before.

**Data problem (high confidence).** The extra files contain only this provider, and every row repeats an order number, test and dates already in the main file.

- PRV-0380 shows 2 order rows this week.
- Only 1 of those is a distinct order.
- The two extra T03 files hold 10 repeated rows in total.
- PRV-0380 averaged 8.125 orders a week in the eight weeks before the extra files began.

Other possible explanation: Genuine repeat orders. Ruled out because the order numbers and dates are identical and the copies arrive only in the extra file.

Next check: Remove the second T03 file for both weeks and stop the extra feed. Check next week whether PRV-0380's drop to 1 true order continues.

## Pacific (T08) provider is switching from FOBT to FIT stool tests

PRV-0051 ordered no FIT before the week of 1 June. Since then it has ordered 16 FIT and 11 FOBT. This week's total of 10 is in line with its usual 9.75 a week, so the mix changed and the volume did not.

**Business signal (high confidence).** A field note dated 4 June says the practice switched its stool test protocol to FIT. Both tests still appear side by side, which fits a gradual clinical change. A test-code error would more likely convert every order at once.

- PRV-0051 had 0 FIT orders before the week of 1 June.
- PRV-0051 has placed 16 FIT orders since then.
- PRV-0051 placed 10 orders in total this week.
- PRV-0051 averaged 9.75 orders a week in the eight weeks before the switch.

Other possible explanation: A change in how the tests are coded. Unlikely given the field note and the continuing mix of both tests.

Next check: Ask the T08 rep whether the switch is permanent and whether FOBT will stop entirely.
