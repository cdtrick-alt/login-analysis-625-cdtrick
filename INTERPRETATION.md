# Findings and Interpretation

**Course/NetID:** [fill in, e.g. "ACC 625, jsmith22"]

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

[Does the day-of-week pattern make sense? Does the chart make anything easier to see than the numbers alone?]

## Part 3 — The failure-rate list

The very top of the list is `Admin`, with a 100% failure rate: 1,277 attempts, every one of them failed. `Admin` is not a real employee on the roster. It's a generic, guessable account name of the kind attackers try first. The attempts came from 330 different IP addresses in 42 countries, mostly outside the U.S. (China, Canada, Germany and the U.K. lead), spread across the whole May–November 2022 period. A real person who forgot their password would not fail 1,277 times from hundreds of IPs worldwide. This looks like an automated brute-force or credential-guessing attack against a default admin account. No attempt succeeded, which is good, but the attempts were never blocked either. Second place, `EJeanneau51`, is also worth a look: 82% of 10,526 attempts failed, far above the 19.85% overall rate.

**Post-termination logins:** 4,595 login attempts (3,413 successful, 1,182 failed) were made by 5 employees on dates one or more days after their EndDate. Four of them (Aldington, Olech, MacMenamin, Giannoni) were terminated between late September and late November 2022 and kept logging in until the end of the data. Kameko Mathwen was terminated on 2013-09-14 but accounts for 3,255 of these attempts (2,289 successful) throughout May–November 2022.

**Inactive accounts (30+ days, not terminated):** Of 466 non-terminated employees with at least one login, 2 had not logged in for 30 or more days as of December 1, 2022: `AFilon70` (last login 2022-08-16, 107 days) and `EJeanneau51` (last login 2022-10-17, 45 days).

**Non-employee logins:** 1,277 login attempts used a username not in the employee file, and all of them were the single username `Admin`. None succeeded; all 1,277 failed. The failures came from 42 countries, led by China (220), Canada (168), Germany (159) and the United Kingdom (96).

## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning:

**David Sketch (`DSketch54`).** He logs in on about 80% of normal weekdays (about 35 attempts a day) yet has zero attempts on all 13 dates where the 439 missing records fall. The gaps follow his own login hours almost exactly (no gaps before 11:00, a peak at noon, correlation 0.99), and 13 days × his ~35 a day ≈ 450, close to the 439 missing. So the deleted records look like his own logins, and as the person who benefits from their removal he is the most likely to have deleted them.

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

**Expectation:** the company is closed, so a holiday should look like a normal closed day. I used the average Sunday (717 attempts) as the "closed" baseline and the average of the same weekday on non-holiday dates (about 8,095 for a Monday, 8,004 for a Thursday) as the "open" baseline, so a holiday should be far below the open baseline and at or below the Sunday one.

**What the bot found:** Memorial Day (164 attempts), Labor Day (169) and Thanksgiving (180) all match that expectation: each is about 2% of a normal same-weekday and only 23–25% of a normal Sunday. Independence Day does not: 8,533 attempts, 105% of a normal Monday. 8,445 of them are on the single username `EJeanneau51`: 8,444 failed attempts from North Korea between 04:11 and 08:24 from 101 different IP addresses. Without that user, July 4 had 88 attempts, in line with the other holidays. That burst is also why `EJeanneau51` ranked second on the Part 3 failure-rate list. Memorial Day is also one of the 13 dates with missing LogEntry numbers from Part 4.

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
