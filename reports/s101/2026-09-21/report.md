# Screening orders: week of 2026-09-21

**DRAFT for review. Simulated weekly data on real CMS provider profiles; not real clinical activity.**

Do not use the T05 or T03 totals this week. T05 shows 1,468 orders because the same file was loaded twice; the true figure is 734, slightly above normal. T03 shows 315 because Thursday and Friday are missing; Monday to Wednesday was normal. Any all-territory total is also wrong until both are fixed.

Two changes look real. A new T07 mammography practice (PRV-0404) placed 59 orders in its second week and explains most of T07's rise. In T08, PRV-0022 is moving from FOBT to FIT, though numbers are small.

T01 was low at 447, mainly because three mammography providers had a very quiet week on top of losses already reported. Check next week that they return.

Total orders as loaded: **5,502** (+22% vs. the previous 4-week average of 4,528).

| Finding | Label | Confidence | Where |
|---|---|---|---|
| T05 orders were loaded twice, so the week is overstated by half | Data problem | high | T05 |
| T03 is missing all Thursday and Friday orders | Data problem | high | T03 |
| New T07 mammography practice is adding about 50 to 60 orders a week | Business signal | high | PRV-0404 |
| PRV-0022 in T08 is moving from FOBT to FIT stool tests | Business signal | medium | PRV-0022 |

## T05 orders were loaded twice, so the week is overstated by half

T05 shows 1,468 orders against an average of about 653 over the previous eight weeks. Two files of 734 orders each were loaded for the week. Counting one file only gives 734, which is a little above average.

**Data problem (high confidence).** The second file repeats the first exactly: every combination of provider, test, order date and reported date appears the same number of times in both. The copies carry different source numbers, so a check on source number alone would miss them. Real growth would not produce two identical halves.

- T05 shows 1,468 orders in the review week.
- The second T05 file contains 734 orders, the same as the first.
- 0 orders are left unmatched when the two files are compared by provider, test, order date and reported date.
- T05 averaged 653.375 orders a week over the previous eight weeks.

Other possible explanation: A real surge in ordering, or a second file of additional orders. Ruled out because the second file matches the first with nothing left over.

Next check: Remove file T05_20260921_2, re-run the T05 totals, and ask the feed owner why the file was resent with new source numbers.

## T03 is missing all Thursday and Friday orders

T03 shows 315 orders against an average of about 519 over the previous eight weeks. Monday to Wednesday is normal at 315 against an average of about 323. Thursday and Friday have no orders at all, where about 196 would be usual.

**Data problem (high confidence).** A real slowdown would thin out orders across the week. Here three days are normal and two are completely empty for every provider, which fits a file that was cut short. The load log also noted a smaller file than expected.

- T03 has 0 orders reported on Thursday 24 September or later.
- T03 has 315 orders reported Monday to Wednesday.
- T03 averaged 322.75 orders for Monday to Wednesday over the previous eight weeks.
- T03 averaged 196.125 orders for Thursday and Friday over the previous eight weeks.

Other possible explanation: A territory-wide closure on Thursday and Friday. Very unlikely: every provider would have had to stop at once, and other territories have orders on both days.

Next check: Ask for the full T03 file to be resent and confirm it includes 24 and 25 September. Watch for the missing orders arriving late in next week's file.

## New T07 mammography practice is adding about 50 to 60 orders a week

PRV-0404 placed its first orders in the week of 14 September: 49 that week and 59 in the review week, all mammograms. T07 reached 674 orders against 585 expected. Without the new practice it would be 615, about 5% above expected, so the new practice accounts for most of the territory's rise.

**Business signal (high confidence).** The orders are spread across all weekdays in both weeks, and the provider record was created on 11 September, just before the first order. It is the only provider at its site, and no provider of similar size went silent when it started, so this does not look like an existing practice under a new number. A field note also records the onboarding.

- PRV-0404 placed 59 orders in the review week.
- PRV-0404 had 0 orders before the week of 14 September.
- The rest of T07 placed 615 orders in the review week.

Other possible explanation: An existing practice re-registered under a new number. No provider of similar size stopped ordering at the same time, in T07 or elsewhere.

Next check: Confirm with the T07 rep that this is a new account, and set a volume expectation after four to six weeks.

## PRV-0022 in T08 is moving from FOBT to FIT stool tests

Over the last two weeks PRV-0022 ordered 13 FIT and 5 FOBT tests. Before that it had never ordered FIT, with 967 FOBT orders on record. The total of 18 stool tests in two weeks is in line with its usual level.

**Business signal (medium confidence).** The practice kept ordering stool tests at about the same rate but chose a different type. No other provider with enough stool tests to judge shows a similar switch, which argues against a coding change in the feed. A field note says the practice moved its protocol to FIT.

- PRV-0022 ordered 13 FIT tests in the last two weeks.
- PRV-0022 ordered 0 FIT tests before the week of 14 September.
- PRV-0022 still ordered 5 FOBT tests in the last two weeks.

Other possible explanation: The practice's tests could have been recoded without any change in what was ordered. The numbers are small, and FOBT orders continue, with an even split of 3 and 3 in the review week.

Next check: Ask the practice whether the switch to FIT is complete, and check that FOBT orders fade out over the next month.

## Looked at and set aside

- T01: The expected figure still includes two providers already reported as gone (PRV-0362 and PRV-0349, about 75 orders a week). Most of the remaining gap is three mammography providers with a very quiet week: PRV-0338, PRV-0183 and PRV-0192 placed 3 orders together against about 71 usually. All three ordered normally the week before and have had similar one-week dips. The T01 file has orders on all five days. PRV-0064, at the same site as PRV-0338, rose from 23 to 45, which could be a colleague covering but replaces only part of the drop. Recheck next week if PRV-0338 stays low.
- T06: T06 FOBT orders were 44 against about 68 expected, but this count often swings: it was 37 in the week of 20 July, 47 on 7 September and 41 on 6 April, and it recovered each time. One regular FOBT provider, PRV-0252, had no orders this week after ordering the week before. T06 total volume was normal at 631 and FIT did not rise, so there is no sign of a switch between tests.
