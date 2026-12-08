# Findings and Interpretation

**Course/NetID:** [fill in, e.g. "ACC 625, jsmith22"]

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

**Does the pattern make sense?** Yes. Weekdays are fairly even at 18–20% of attempts each, then logins drop sharply on Saturday (4.6%) and Sunday (1.7%), which fits a Monday–Friday company.

**Does the chart help?** Yes. It shows at a glance that the weekday differences are minor and the weekend drop is huge, which is hard to see from the numbers alone.

## Part 3 — The failure-rate list

At the top is `Admin`: 1,277 attempts, all failed, from 330 IPs in 42 countries. It isn't an employee, and it's the kind of generic account name attackers guess first, so this looks like an automated password-guessing attack.

**Post-termination logins:** 5 former employees made 4,595 attempts (3,413 successful) after their EndDate. Most came from Kameko Mathwen, who was terminated in 2013.

**Inactive accounts (30+ days, not terminated):** 2 employees hadn't logged in for 30+ days as of December 1, 2022: `AFilon70` (107 days) and `EJeanneau51` (45 days).

**Non-employee logins:** 1,277 attempts, all by `Admin` and all failed, mostly from China, Canada, Germany and the U.K.

## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning:

**David Sketch (`DSketch54`)**: he's the only regular user with zero logins on all 13 dates with missing records, and the gaps match his usual login hours and daily volume, so the deleted records look like his.

The agent's take:
- Agent's answer:

  > DSketch54 (David Sketch) is the strongest candidate. The data points to him, but it doesn't prove he deleted the records himself.
  >
  > What I confirmed:
  >
  > * The gaps: 439 records are missing across 418 breaks in the LogEntry sequence, all on 13 dates between 5/28 and 6/7 and between 8/2 and 8/9.
  > * His absence: DSketch54 logs in on 122 days, about 35 attempts per active day, and has zero rows on any of the 13 gap dates. No other frequent user is missing from all 13 dates; he is the only one.
  > * Chance: he's active on about 74% of weekdays (not quite your 80%), so the odds of him missing all 13 dates by chance are about 0.26¹³ ≈ 3 in 100 million.
  > * Timing: the gaps follow his hours closely. His logins run 11:00–23:00, peaking at noon. The gaps also start at 11:00 and peak at noon, except one stray gap of 1 record at 05:00 on 5/30. So "no gaps before 11:00" is almost true but not quite.
  > * Volume: 13 days × about 35 a day ≈ 450, close to the 439 missing.
  >
  > Where I'd go further than your answer:
  >
  > 1. The data shows whose records were deleted, not who deleted them. Deleting log entries takes admin or database access. "He benefits, so he did it" is a reasonable guess. But an administrator could have removed them to cover for him, or he could have used someone else's privileged account. The next step is to check the database or admin audit trail and find out who has delete rights on this table.
  > 2. Other details about him are worth flagging:
  >    * About 19% of his attempts fail (797 of 4,213).
  >    * He's been employed since 2017, yet his first login in the log isn't until 2022-05-04.
  >    * Many of his logins come late in the evening.
  >
  >    It's worth checking whether DSketch54 is really David's own activity or a compromised account. That would change "who deleted" from an insider to whoever controls the account.
  > 3. Ask what was on those 13 days. Something he wanted hidden happened then, such as a location, IP address or access that didn't fit. That's the reason the records were removed.
- Do you agree? Yes. Its checks back up my reasoning, and it's right that the data shows whose records were deleted, not who deleted them; the admin audit trail is the next step.

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

**Expectation:** a closed holiday should look like an average Sunday (717 attempts), far below a normal same weekday (about 8,000).

**What the bot found:** Memorial Day (164), Labor Day (169) and Thanksgiving (180) fit. Independence Day doesn't: 8,533 attempts, almost all of them 8,444 failed attempts on `EJeanneau51` from North Korea. Without that account, July 4 had 88.

The agent's take:
- Agent's answer:

  > Independence Day (July 4) doesn't match. The other three holidays had 164–180 logins, about 2% of a normal weekday. July 4 had 8,533, which is 105% of a normal Monday and more than a regular workday. That spike isn't employees working the holiday:
  >
  > * One account made almost all of it. EJeanneau51 (Evyn Jeanneau, a current employee hired in 2010) had 8,445 attempts. Without that account, July 4 had only 88 logins, actually quieter than the other holidays.
  > * It looks like an automated password-guessing attack from North Korea. I checked the raw log: 8,444 failed attempts came from North Korea between 04:11 and 06:31, about one per second. They used 101 IP addresses, all in the same 175.45.176.x range.
  > * None of the North Korea attempts got in. The account's only success that day was at 08:24 from a US IP in Illinois, which looks like the real employee logging in later.
  >
  > What I'd investigate:
  >
  > 1. Why the account never locked. The account wasn't locked after thousands of failures in a row. Whether the system has a lockout control at all is likely the main audit finding.
  > 2. Whether the 08:24 success was really Evyn. Compare that IP and location with the account's usual history, and check what the session did after logging in.
  > 3. Why EJeanneau51 was targeted. Find out whether the username or password was exposed (phishing, a breach dump) and what the account can access. Have the password reset either way.
  > 4. Whether the attacker tried anything else. Search the whole log for the 175.45.176.x range and any other North Korea traffic, to see if other accounts were tried. In this log it was only this account, on this one day.
  > 5. What the company did about it. Look for an alert, a ticket or a block on that IP range. 8,444 failures from a sanctioned country should not have gone unnoticed.
  > 6. A side note: EJeanneau51's last login is 2022-10-17, more than 30 days before Dec 1. So it should also show up on your Part 3 inactive-accounts list. That's worth mentioning given the attack.
- Do you agree? Yes. July 4 is one account under attack, not people working, and the missing lockout is the real problem. One correction: 100 IPs, not 101.

## Part 6 — Travel distance

Your threshold and what the bot flagged:

**Rule:** I compared each U.S. login with the same user's previous one. A pair is flagged if the logins are 100+ miles apart and either too fast to drive (over 75 mph) or 1,000+ miles apart (a flight).

**What the bot flagged:** 67 pairs, 0 on the same day, all `MPiddlesden66` switching between Illinois and California about once a week, usually overnight. Nothing is impossible by plane; the repetition is what's unreasonable.

The agent's take:
- Agent's answer:

  > All 67 flagged pairs belong to one account: MPiddlesden66 (Marney Piddlesden, a current employee hired in 2017). No individual pair settles it. What matters is the pattern across the whole account, so I checked the full log for this user before judging pairs.
  >
  > What the account looks like:
  >
  > - Two fixed locations. The account switches back and forth between central Illinois (around 40.13, −88.28) and the Santa Barbara, California area (around 34.5, −120.1). They are about 1,780 miles apart.
  > - It switches between days, never within one. 75 days are Illinois only, 59 are California only, and no day has both.
  > - Both sides keep the same hours. The first login is around 07:50 in both places and the last around 23:45. The failure rates are almost the same: 12% in Illinois and 13% in California.
  > - The Illinois side includes what looks like the company office. IP 165.254.183.26 is used by 274 different users, all in Illinois.
  > - The California IPs are used only by this account. No other user logged in from any of them.
  >
  > What makes a flagged pair worth investigating:
  >
  > - Too fast even by plane. Allowing for airport time, 1,800 miles in under about 8–10 hours doesn't work, especially overnight.
  > - It repeats. One trip is travel. An A→B→A→B pattern dozens of times over seven months is not.
  > - The IPs look like real locations, not a VPN. The unexplained end uses home-internet IPs that nobody else in the company shares. A VPN or corporate network would show one exit IP shared by many users.
  > - There's no travel to match. Check expense reports, PTO and badge records.
  >
  > What makes a pair explainable:
  >
  > - Enough time to travel. A single move with a weekend or several days in between is plausible.
  > - A small distance. Shifts of a few miles are just imprecise IP location data. Here the Illinois coordinates vary between 40.07 and 40.13, and that's noise.
  > - A shared exit IP. If many users show up from the same IP or city (a VPN, corporate exit point or mobile carrier), the location isn't where the person is.
  > - It matches a known event. Examples are approved travel or a holiday trip home.
  >
  > Three pairs:
  >
  > 1. 6/13 23:10 California → 6/14 07:49 Illinois, from the office IP. 1,766 miles in 8.6 hours (204 mph). Investigate. Someone was at the shared office network the next morning, so the Illinois login looks like the real Marney. A red-eye could explain it once, but this account makes overnight switches like this dozens of times. The question is who was logging in from California the night before.
  > 2. 6/24 17:09 Illinois → 6/28 07:52 California. 86.7 hours over a weekend (20 mph). Explainable on its own. Flying to California over a weekend is normal. I'd clear this pair if it stood alone. It only matters as part of the account's overall pattern, and it shows why speed alone isn't enough.
  > 3. 10/4 21:36 California → 10/5 07:49 Illinois, and the Illinois attempt failed. 10.2 hours (172 mph). Investigate as part of the pattern. The trip is too fast to have been a flight, and the first attempt at the new location failed. Compare how often failures fall right after a location switch with the account's usual 12% rate. A higher rate would suggest a second person with the wrong password, rather than one person typing it wrong.
  >
  > Overall call: this is one finding, not 67. Most likely, two people are using one set of credentials. Someone in California works the days Marney isn't in Illinois. The other possibilities are that the California logins are a VPN or remote-desktop exit point, or that the account is compromised. A VPN is the least likely: the California IPs come from several home ISPs and nobody else at the company uses them.
  >
  > Next checks:
  >
  > - Ask IT whether those California IPs belong to a known VPN or remote-access service.
  > - Compare the days with HR travel and PTO records and with office badge records.
  > - Find out what the account accessed on California days.
  > - Check the log's time zone. If timestamps are in Central time, the California side starts at about 5:50 a.m. Pacific every day, which is an odd routine for a real person there.
- Do you agree? Yes. It's one pattern on one account, not 67 problems, and the California IPs no one else uses point to a shared password more than a VPN.

## Part 7 — What we found on our own

**What I looked for:** timing, weekend activity, one-day volume spikes, shared IPs, and how failures relate to successes. All looked normal except one thing.

**What I found:** nothing locks an account after repeated failures. 793 runs of 5+ failures in a row on ordinary accounts, 698 of which then logged in. They look like people mistyping their own passwords, at normal rates and from the same IP.

**Worth escalating?** Yes, as a control gap: the same missing lockout let the July 4 attack try 8,444 passwords.

**One additional check:** the system's actual lockout and rate-limit settings.
