# Screening orders: week of 2026-07-20

**DRAFT for review. Simulated weekly data on real CMS provider profiles; not real clinical activity.**

Do not trust the T04 and T06 totals this week: neither reflects a real change in ordering. T04's 788 includes 253 late-loaded orders; without them it is 535, about normal. T04's previous two weeks are understated. T06's 382 is missing all Thursday and Friday orders, normally about 191. In T03, PRV-0038's orders were loaded twice, so its 20 should be 10; the previous week is also doubled. Two changes look real. PRV-0362 in T01 has stopped ordering after a reported closure, losing about 35 mammograms a week. New practice PRV-0402 in T02 placed 40 mammograms. Check that these two are not the same provider under a new ID. T07's rise looks like normal variation.

Total orders as loaded: **4,745** (+8% vs. the previous 4-week average of 4,382).

| Finding | Label | Confidence | Where |
|---|---|---|---|
| T04's jump is late-loaded orders from the previous two weeks, not growth | Data problem | high | T04 |
| T06's drop is a file with no Thursday or Friday orders | Data problem | high | T06 |
| PRV-0362 in T01 has stopped ordering, apparently because the practice closed | Business signal | medium | PRV-0362 |
| New practice PRV-0402 in T02 is ordering about 34 mammograms a week | Business signal | medium | PRV-0402 |
| PRV-0038's stool-test orders in T03 were loaded twice in each of the last two weeks | Data problem | high | PRV-0038 |

## T04's jump is late-loaded orders from the previous two weeks, not growth

T04 shows 788 orders against about 570 expected. Of these, 253 were placed more than 3 days before they were reported, some as early as 4 July. Without them the week is 535, which is close to normal. The two previous weeks were low (410 and 416) because these orders were missing from them.

**Data problem (high confidence).** The late orders are spread over 45 providers and every weekday, and the previous three weeks had no such late orders. Counted by the date the order was placed, 6-17 July has 994 orders against 966 for 22 June-3 July, so ordering was steady and only the loading was late. The load log also mentions a backlog, which agrees with the rows.

- T04 has 788 orders recorded in the review week.
- 253 of them were placed more than 3 days before the reported date.
- 535 orders remain when the late ones are removed.
- The previous three weeks contained 0 orders that late.
- Orders placed 6-17 July now total 994.
- Orders placed 22 June-3 July total 966, almost the same.

Other possible explanation: A real surge in demand. This does not fit: orders placed in the review period are at a normal level, and the extra ones fill the gap in the two earlier weeks.

Next check: Move the 253 late orders to the weeks they belong to, restate the last three weeks, and ask the T04 feed owner why they were held back.

## T06's drop is a file with no Thursday or Friday orders

T06 shows 382 orders against about 561 expected. There are no orders reported on Thursday or Friday, when T06 normally has about 191 in total. Monday to Wednesday was healthy at 382, against an average of about 340.

**Data problem (high confidence).** Every provider in the territory stops after Wednesday, while the other territories have normal Thursday and Friday volume. None of the missing orders appear under another territory. A real slowdown would not cut all providers to zero on the same two days. The load log says OK, but the file is incomplete.

- T06 has 382 orders in the review week.
- 0 T06 orders were reported on Thursday or Friday.
- T06 averaged 190.625 Thursday and Friday orders over the previous 8 weeks.
- T06 averaged 340.125 Monday to Wednesday orders over the previous 8 weeks.
- All other territories together had 1567 Thursday and Friday orders in the review week.

Other possible explanation: A territory-wide closure on Thursday and Friday. This is very unlikely across seven states, and nothing in the field notes suggests it.

Next check: Ask the T06 feed owner to resend the full file, including 23 and 24 July, then rerun the week.

## PRV-0362 in T01 has stopped ordering, apparently because the practice closed

PRV-0362, a mammogram-only radiology provider, placed no orders in the last two weeks, against about 71 expected. Its last order was placed on or before 10 July.

**Business signal (medium confidence).** The provider had orders in every week from June 2024 until it stopped, so this is not a usual absence. The rest of T01 loaded normally, with 526 orders in total. A 15 July field note says the provider retired or the practice closed. Colleagues at the same site have not started ordering mammograms.

- PRV-0362 has 0 orders in the last two weeks.
- It had 29 orders in its last active week, starting 6 July.
- It had orders in 109 separate weeks before stopping.
- T01 as a whole recorded 526 orders in the review week.

Other possible explanation: The same provider may now be recorded as PRV-0402 in T02, which is also mammogram-only, has similar volume and started as this one stopped. The different state and site, and separate field notes for each, point to two unrelated events, but the rows alone cannot rule it out.

Next check: Confirm the closure with the T01 rep, ask where its patients are being sent, and compare the real-world identities of PRV-0362 and PRV-0402.

## New practice PRV-0402 in T02 is ordering about 34 mammograms a week

PRV-0402, a New Jersey radiology practice, placed its first orders in the week of 13 July: 28 that week and 40 in the review week, all mammograms.

**Business signal (medium confidence).** The provider record was created on 10 July and a 15 July field note says a new practice was onboarded. It is at its own site, and T02's file loaded normally. No existing T02 provider went silent at the same time.

- PRV-0402 placed 40 orders in the review week.
- It placed 28 orders in its first week.
- It had 0 orders before 13 July.
- Only 1 provider is registered at its site, so it did not take over from a colleague there.

Other possible explanation: It could be PRV-0362 from T01 under a new ID, since the timing, test type and volume are similar. The state and site differ, and the field notes describe two separate events.

Next check: Verify the practice's identity with the T02 rep and confirm it is not PRV-0362 relocated, before counting it as new business.

## PRV-0038's stool-test orders in T03 were loaded twice in each of the last two weeks

T03 received a second small file in each of the last two weeks, holding only PRV-0038's orders. The provider shows 20 orders in the review week when the true count is 10, and 18 the week before when it is 9. The scan did not flag this.

**Data problem (high confidence).** Each second file repeats the provider's orders from the main file, with the same test, order dates and reported dates, but with new source numbers. A check on source numbers alone would therefore miss it. Two sets of real orders would not match date for date two weeks running.

- PRV-0038 shows 20 orders in the review week.
- 10 of them came from the second file.
- All 10 match an order in the main file on provider, test, order date and reported date.
- All 9 orders in the previous week's second file also match the main file.

Other possible explanation: A genuine doubling of orders by this provider. This does not fit, because the second set copies the first set's dates in both weeks.

Next check: Remove the 19 repeated rows and ask the T03 feed owner why a second file is being sent. Add a duplicate check that does not rely on source numbers.

## Looked at and set aside

- T07: Looks like ordinary variation. T07's 555 orders are within its recent weekly range of 436 to 599, and below the 599 two weeks earlier. The rise is uneven: PRV-0288 alone went from an average of 48 to 76, while many providers were flat or down. Order dates, weekdays and the single file look normal. Worth another look if next week is also high.
