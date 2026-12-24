# Screening orders: week of 2026-08-10

**DRAFT for review. Simulated weekly data on real CMS provider profiles; not real clinical activity.**

Do not trust the T02 numbers this week: its file never arrived, so it shows 0 orders against a usual 625 or so. Any total that includes T02 is too low. T07 is overstated: PRV-0393's orders were loaded twice, so T07 should read 551, not 583. The week before is overstated by 18 for the same reason.

Two radiologists appear to have really stopped ordering: PRV-0349 in T01 and PRV-0368 in T05. Each usually places over 30 mammogram orders a week and has placed none for two weeks. Reps should call both practices. The rest of T01 is at its normal level.

First action: get the T02 file resent, then re-check five T02 providers who were already low the week before.

Total orders as loaded: **4,141** (-10% vs. the previous 4-week average of 4,625).

| Finding | Label | Confidence | Where |
|---|---|---|---|
| T02 shows zero orders because its weekly file never arrived | Data problem | high | T02 |
| PRV-0393's increase in T07 comes from orders loaded twice | Data problem | high | PRV-0393 |
| PRV-0349 in T01 has placed no orders for two weeks | Business signal | medium | PRV-0349 |
| PRV-0368 in T05 has placed no orders for two weeks | Business signal | medium | PRV-0368 |

## T02 shows zero orders because its weekly file never arrived

T02 has 0 orders this week, against an average of about 625 a week over the previous eight weeks. All 49 providers who ordered the week before dropped to zero together.

**Data problem (high confidence).** Every provider and every test stopped at once, the load log shows the file was not received, and no T02 provider's orders appear under another territory. The five T02 provider flags cover the last two weeks, so this missing week drives them. Those providers were also low the week before, but most have had similar isolated low weeks and there is no way to judge them until the file arrives.

- T02 has 0 orders loaded for the review week.
- T02 averaged 624.75 orders a week over the previous eight weeks.
- 49 T02 providers ordered in the week before.
- 1 T02 file is logged as FAILED for the review week.
- T02 providers have 0 orders under any territory this week.

Other possible explanation: A real stop in ordering would need all 49 providers to stop on the same day, which is not credible. Some individual T02 providers may still have slowed down; the missing file hides this.

Next check: Ask the T02 feed owner to resend the file, reload it, then re-check PRV-0124, PRV-0278, PRV-0287, PRV-0308 and PRV-0376, which were low the week before.

## PRV-0393's increase in T07 comes from orders loaded twice

PRV-0393 shows 64 mammogram orders this week, but only 32 are real. The week before shows 36, of which 18 are real. The provider normally places about 20 a week.

**Data problem (high confidence).** In both weeks T07 received a second file containing only this provider. Its rows match the first file one for one on order date, reported date and test, under new source numbers. The 32 genuine orders are above the usual 20 but within the provider's past range, which reaches 37.

- PRV-0393 shows 64 orders this week as loaded.
- The second T07 file this week holds 32 rows, all for PRV-0393.
- All 32 rows in the second file match a first-file row on order date, reported date and test.
- The second T07 file the week before added 18 PRV-0393 rows.
- PRV-0393 averaged 20 orders a week over the eight weeks before the repeats began.

Other possible explanation: Genuine extra orders sent in a late file would not reproduce the same dates and counts exactly, two weeks running.

Next check: Remove files T07_20260803_2 and T07_20260810_2, bringing T07 this week from 583 to 551, and ask the feed owner why this provider is being sent twice.

## PRV-0349 in T01 has placed no orders for two weeks

PRV-0349, a radiologist who placed about 31 mammogram orders a week through early July, has placed none for two full weeks. The last order was on 31 July. T01's lower total (471) reflects this loss plus PRV-0362, already reported as retired; the rest of the territory is at its usual level.

**Business signal (medium confidence).** T01's files loaded normally and colleagues at the same site still appear at their usual volume (31 orders this week). The orders have not visibly moved to those colleagues. This provider had never missed a week before.

- PRV-0349 placed 0 orders in the last two weeks.
- PRV-0349 averaged 31.25 orders a week from mid-May to early July.
- PRV-0349 ordered in all 112 weeks up to 27 July.
- Colleagues at the same site placed 31 orders this week.
- T01 without PRV-0349 and PRV-0362 has 471 orders this week.
- That same group averaged 469.875 a week over the previous eight weeks.

Other possible explanation: It could be a long holiday, or this one provider's records could be dropping out of the feed or arriving under a new ID. No field note explains it.

Next check: Have the T01 rep call the practice to ask whether the provider is away, has left or now orders elsewhere.

## PRV-0368 in T05 has placed no orders for two weeks

PRV-0368, a radiologist who placed about 32 mammogram orders a week, placed one order in the week of 27 July (dated 28 July) and none in the two weeks since.

**Business signal (medium confidence).** T05's files loaded normally and its total is steady at 652. The one colleague at the site shows no increase, so the orders have not visibly moved there. The provider's longest earlier silence was a single week.

- PRV-0368 placed 0 orders in the last two weeks.
- PRV-0368 averaged 32.375 orders a week over the eight weeks to 20 July.
- PRV-0368 placed 1 order in the week of 27 July.
- The longest earlier silence was 1 week.
- The site colleague placed 2 orders this week.
- T05 as a whole has 652 orders this week.

Other possible explanation: It could be an extended absence, or this provider's records could be missing from the feed or arriving under a new ID. No field note explains it.

Next check: Have the T05 rep confirm with the practice whether the provider is away, has left or now orders elsewhere.
