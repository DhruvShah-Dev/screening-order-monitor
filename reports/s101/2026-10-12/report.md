# Screening orders: week of 2026-10-12

**DRAFT for review. Simulated weekly data on real CMS provider profiles; not real clinical activity.**

Do not trust T07's zero this week: its file never arrived, and the territory normally has about 544 orders. Do not compare T01 or T04 with earlier weeks either. Nine providers moved from T01 to T04 on 5 October, taking about 86 orders a week with them. T04's original providers are also up, 690 against about 604, but that is within past peaks. The apparent drops at PRV-0299 (T02) and PRV-0030 (T08) are probably not lost business, because new provider IDs at the same sites picked up the orders. The one clear real gain is PRV-0406, a new T05 practice with 32 mammogram orders this week. First action: get the T07 file resent.

Total orders as loaded: **4,068** (-17% vs. the previous 4-week average of 4,918).

| Finding | Label | Confidence | Where |
|---|---|---|---|
| T07 shows zero orders because its weekly file never arrived | Data problem | high | T07 |
| Nine providers moved from T01 to T04, shifting about 86 orders a week between them | Data problem | high | T01, T04 |
| PRV-0299's orders are now mostly recorded under new colleague PRV-0405 at the same T02 site | Data problem | medium | PRV-0299, PRV-0405 |
| PRV-0030's orders are now mostly recorded under new colleague PRV-0407 at the same T08 site | Data problem | medium | PRV-0030, PRV-0407 |
| New practice PRV-0406 in T05 is adding about 30 mammogram orders a week | Business signal | high | PRV-0406 |

## T07 shows zero orders because its weekly file never arrived

T07 has 0 orders this week, against an average of about 544 a week over the previous eight weeks. All providers and all test types stopped at once.

**Data problem (high confidence).** There is no T07 entry in the load log for this week, while every other territory has one file. 40 T07 providers ordered the week before, and they would not all stop together. The orders do not appear under another territory. The PRV-0336 flag is mostly this same gap: it had 25 orders the week before, low but not alarming.

- T07 has 0 orders in the review week.
- 0 files were logged for T07 in the review week.
- T07 averaged 544.375 orders a week over the previous eight weeks.
- 40 T07 providers placed orders the week before.
- PRV-0336 had 25 orders in the week before the gap.

Other possible explanation: A real stop in ordering would need every provider in the territory to stop in the same week, and a file would still normally be logged.

Next check: Ask the T07 feed owner to resend the file for the week of 12 October, then rerun the T07 review, including PRV-0336.

## Nine providers moved from T01 to T04, shifting about 86 orders a week between them

Nine providers were reassigned from T01 to T04 on 5 October. They placed 86 orders this week, now counted in T04, against about 89 a week before the move. This lowers T01 and raises T04 with no change in those providers' ordering. It explains only part of T04's rise: T04's original providers also placed 690 orders, against an average of about 604.

**Data problem (high confidence).** The territory history lists the nine moves, and their orders switch from T01 to T04 in that same week at an unchanged level. T04's additional 86 orders from its original providers are spread over many providers and match earlier peak weeks, so they are not treated as a separate event. T01's earlier decline, reported before, also reflects two large providers silent since July.

- 9 providers were reassigned from T01 to T04 on 5 October.
- The moved providers placed 86 orders this week, all recorded in T04.
- The same providers averaged 89.125 orders a week in the eight weeks before the move.
- T04's original providers placed 690 orders this week.
- T04's original providers averaged 604.125 orders a week in the eight weeks before the move.

Other possible explanation: Real growth in T04 may add to the picture, since its original providers are about 14% above their recent average. One week at a level seen before is not enough to call it growth.

Next check: Restate T01 and T04 history on the new territory boundaries, then see whether T04's original providers stay near 690 next week.

## PRV-0299's orders are now mostly recorded under new colleague PRV-0405 at the same T02 site

PRV-0299 fell to 11 mammogram orders over the last two weeks, from about 39 a week. PRV-0405, a new provider ID at the same site, recorded 65 over the same two weeks. Together they average 38 a week, so the site lost nothing.

**Data problem (medium confidence).** The fall and the rise happen in the same week, at the same site, for the same test, and cancel out. That points to orders being credited to a different provider, not to lost or new demand.

- PRV-0299 averaged 38.67 orders a week in the six weeks before the switch.
- PRV-0299 had 11 orders over the last two weeks.
- PRV-0405 had 65 orders over the last two weeks.
- The two IDs together averaged 38 orders a week over the last two weeks.

Other possible explanation: A new clinician may really have joined and taken over most of PRV-0299's patients. Site demand would still be unchanged, but the person to call on would be different.

Next check: Ask the site whether PRV-0405 is a new clinician or a new ID for PRV-0299, and view the two together until confirmed.

## PRV-0030's orders are now mostly recorded under new colleague PRV-0407 at the same T08 site

PRV-0030 fell to 23 mammogram orders over the last two weeks, from about 36 a week. PRV-0407, a new provider ID at the same site, recorded 77. Together they had 64 orders in the first week and 36 this week, which is back to PRV-0030's old level.

**Data problem (medium confidence).** The fall and the rise start in the same week, at the same site, for the same test, and this week's combined total matches the old level. That points to orders being credited to a different provider.

- PRV-0030 averaged 35.5 orders a week in the six weeks before the switch.
- PRV-0030 had 23 orders over the last two weeks.
- PRV-0407 had 77 orders over the last two weeks.
- The two IDs together had 64 orders in the week of 5 October.
- The two IDs together had 36 orders in the review week.

Other possible explanation: A new clinician may really have joined, taken over patients and briefly added some volume, which would fit the high first week.

Next check: Ask the site whether PRV-0407 is a new clinician or a new ID for PRV-0030, and watch whether the combined total stays near 36 a week.

## New practice PRV-0406 in T05 is adding about 30 mammogram orders a week

PRV-0406 began ordering in the week of 5 October with 28 mammograms, followed by 32 this week. It had no orders before that.

**Business signal (high confidence).** It is the only provider at its site, so it is not taking over a colleague's orders. No T05 provider dropped away at the moment it started. The order rows agree with a field note that a new practice was onboarded on 7 October.

- PRV-0406 had 28 orders in its first week.
- PRV-0406 had 32 orders in the review week.
- PRV-0406 had 0 orders before 5 October.
- Only 1 provider is registered at this site.

Other possible explanation: It could be an existing provider under a new ID. The large T05 provider that went silent, PRV-0368, stopped in July and is in a different state, so it is not a match.

Next check: Confirm onboarding details with the T05 field team and track whether volume holds near 30 a week.

## Looked at and set aside

- PRV-0190: PRV-0190 was nearly absent for two weeks (3 and 2 orders), then returned to 24 this week, with orders on every weekday. No colleague at the site shows a lasting matching rise. This looks like a short absence. Check that it returns to its usual level of about 40.
- PRV-0403: PRV-0403 is a small provider that started in mid-September and has stayed between 4 and 10 orders a week. This week's 7 is in that range, and no colleague at the site shows a matching drop.
- PRV-0012: PRV-0012 is a small provider that missed two weeks and has ordered again this week. It also missed two weeks in a row in May 2026, so this gap is within its own history.
