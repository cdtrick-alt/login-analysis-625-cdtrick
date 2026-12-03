# Findings and Interpretation

**Course/NetID:** [fill in, e.g. "ACC 625, jsmith22"]

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

[Does the day-of-week pattern make sense? Does the chart make anything easier to see than the numbers alone?]

## Part 3 — The failure-rate list

[What did you notice at the very top of the username failure-rate ranking, and why is it suspicious?]

**Post-termination logins:** [A sentence or two describing what you found.]

**Inactive accounts (30+ days, not terminated):** [A sentence or two describing what you found.]

**Non-employee logins:** [A sentence or two describing what you found.]

## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning:

David Sketch (DSketch54). He logs in on about 74% of weekdays (about 35 attempts per active day) yet has zero attempts on all 13 dates where the 439 missing records fall. The gaps follow his own login hours almost exactly (essentially none before 11:00, a peak at noon), and 13 days × his ~35 a day ≈ 450, close to the 439 missing. So the deleted records look like his own logins, and as the person who benefits from their removal he is the most likely to have deleted them.

The agent's take:
- Agent's answer: DSketch54 is the strongest candidate. He is the only frequent user absent on all 13 gap dates, and the odds of that happening by chance are about 3 in 100 million (0.26^13). His hourly login profile (11:00–23:00, peak at noon) matches the hourly profile of the gaps, and the volume matches. The caveat: the log shows *whose* records were deleted, not *who* deleted them. Deleting log entries requires admin or database access, so an administrator covering for him, or someone using his credentials, can't be ruled out. Supporting red flags: about 19% of his attempts fail (797 of 4,213), and despite a 2017 hire date his first logged attempt isn't until 2022-05-04. That raises the possibility the account is compromised. Next steps: review the database/admin audit trail and who holds delete rights on the log table, and look at what DSketch54 was doing on the 13 deleted days.
- Do you agree? Yes. The agent's numbers confirm my reasoning on every main point. I'd refine my conclusion to: the deleted records are almost certainly DSketch54's, which makes him the prime suspect, but confirming who actually deleted them requires the admin audit trail and a check of who has delete privileges.

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

[What did you expect, and what did the bot compute?]

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 6 — Travel distance

Your threshold and what the bot flagged:

[What threshold or rule did you use, and how many pairs did it flag?]

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 7 — What we found on our own

[What did you look for? What (if anything) did you find? Do you think it's worth escalating? What's one additional check that would help you decide?]
