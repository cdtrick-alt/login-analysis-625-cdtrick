# Findings and Interpretation

**Course/NetID:** [fill in, e.g. "ACC 625, jsmith22"]

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

**Does the pattern make sense?** Yes. Attempts are fairly even Monday through Friday (about 232,000–252,000 each, roughly 18–20% of the total per day) and drop sharply on the weekend: Saturday has 59,952 (4.6%) and Sunday 22,234 (1.7%). That's what you'd expect from a company on a normal Monday–Friday schedule. The one thing worth noting is that Saturday is about 2.7 times Sunday, so a meaningful number of people do some work on Saturdays. Weekend activity isn't zero, but it's small enough to be ordinary catch-up work rather than anything suspicious on its own.

**Does the chart make anything easier to see?** Yes. In the table the weekday numbers all look different, and it takes some arithmetic to realize the differences between them are minor. In the chart the five weekday bars are visibly about the same height, and the weekend drop jumps out immediately: weekdays run about 4 times Saturday and 10 times Sunday. The chart also makes it clear the Saturday–Sunday difference is real and not just rounding.

## Part 3 — The failure-rate list

The very top of the list is `Admin`, with a 100% failure rate: 1,277 attempts, every one of them failed. `Admin` is not a real employee on the roster. It's a generic, guessable account name of the kind attackers try first. The attempts came from 330 different IP addresses in 42 countries, mostly outside the U.S. (China, Canada, Germany and the U.K. lead), spread across the whole May–November 2022 period. A real person who forgot their password would not fail 1,277 times from hundreds of IPs worldwide. This looks like an automated brute-force or credential-guessing attack against a default admin account. No attempt succeeded, which is good, but the attempts were never blocked either. Second place, `EJeanneau51`, is also worth a look: 82% of 10,526 attempts failed, far above the 19.85% overall rate.

**Post-termination logins:** 4,595 login attempts (3,413 successful, 1,182 failed) were made by 5 employees on dates one or more days after their EndDate. Four of them (Aldington, Olech, MacMenamin, Giannoni) were terminated between late September and late November 2022 and kept logging in until the end of the data. Kameko Mathwen was terminated on 2013-09-14 but accounts for 3,255 of these attempts (2,289 successful) throughout May–November 2022.

**Inactive accounts (30+ days, not terminated):** Of 466 non-terminated employees with at least one login, 2 had not logged in for 30 or more days as of December 1, 2022: `AFilon70` (last login 2022-08-16, 107 days) and `EJeanneau51` (last login 2022-10-17, 45 days).

**Non-employee logins:** 1,277 login attempts used a username not in the employee file, and all of them were the single username `Admin`. None succeeded; all 1,277 failed. The failures came from 42 countries, led by China (220), Canada (168), Germany (159) and the United Kingdom (96).

## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning:

**David Sketch (`DSketch54`).** He logs in on about 80% of weekdays that aren't gap dates (about 35 attempts a day) yet has zero attempts on all 13 dates where the 439 missing records fall. The gaps follow his own login hours almost exactly (only 1 of 418 gaps falls before 11:00, a peak at noon, correlation 0.99), and 13 days × his ~35 a day ≈ 450, close to the 439 missing. So the deleted records look like his own logins, and as the person who benefits from their removal he is the most likely to have deleted them.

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
- Do you agree? Yes. The agent independently confirmed every main point: he is the only frequent user absent on all 13 gap dates, the gaps match his login hours, and the count matches his daily volume. I also agree with its main caution: the data shows the deleted records were his, not who deleted them, so the database or admin audit trail is needed before naming him. One of its "other details" doesn't hold up, though: the log only starts on 2022-05-01, so a first login on 2022-05-04 isn't unusual for someone hired in 2017.

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

**Expectation:** the company is closed, so a holiday should look like a normal closed day. I used the average Sunday (717 attempts) as the "closed" baseline and the average of the same weekday on non-holiday dates (about 8,095 for a Monday, 8,004 for a Thursday) as the "open" baseline, so a holiday should be far below the open baseline and at or below the Sunday one.

**What the bot found:** Memorial Day (164 attempts), Labor Day (169) and Thanksgiving (180) all match that expectation: each is about 2% of a normal same-weekday and only 23–25% of a normal Sunday. Independence Day does not: 8,533 attempts, 105% of a normal Monday. 8,445 of them are on the single username `EJeanneau51`: 8,444 failed attempts from North Korea between 04:11 and 06:31 from 100 IP addresses (all in 175.45.176.x), plus one successful login at 08:24 from a US IP in Illinois. Without that user, July 4 had 88 attempts, in line with the other holidays. That burst is also why `EJeanneau51` ranked second on the Part 3 failure-rate list. Memorial Day is also one of the 13 dates with missing LogEntry numbers from Part 4.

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
- Do you agree? Yes. The bot's breakdown shows July 4 is one account under attack, not people working the holiday, and the missing account lockout is the real control failure. The one correction: the attempts came from 100 IPs, not 101.

## Part 6 — Travel distance

Your threshold and what the bot flagged:

**Expectation and rule:** using U.S. logins only, I compared each login with the same user's previous U.S. login and measured the straight-line (great-circle) distance between them, the hours in between, and the speed someone would need to travel to make both in person. I expect employees to move around their own region by car, with an occasional flight. A pair is flagged if the logins are at least 100 miles apart (below that, the imprecision of IP-based location dominates) **and** either it would need more than 75 mph door to door, so it couldn't have been driven, or it is 1,000+ miles, so it needs a flight between two logins.

**What the bot flagged:** 67 pairs, **0 of them on the same day**, all from one user: `MPiddlesden66`, alternating between Champaign, Illinois and Santa Barbara, California (about 1,780 miles) 67 times between May and November. Most switches happen overnight (about 8–16 hours apart). 44 pairs would need more than 75 mph and 23 are flagged on distance alone. No pair in the whole data set would need more than 219 mph, so nothing is physically impossible by plane. What's unreasonable is the pattern: a cross-country round trip roughly every week, usually on a red-eye. The bot also explains, without flagging, 660 jumps of about 492 miles: they involve the point (38.0, −97.0) in Kansas, the default location IP-geolocation services assign when they only know "somewhere in the U.S.", so they're location noise, not travel.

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
- Do you agree? Yes. The data backs every account-level fact the agent cites, and its main point is the right one: this is one finding, a pattern on one account, not 67 separate travel problems. Speed alone can't decide it, as its weekend pair shows. The California IPs being used by no one else make a shared password more likely than a VPN, so I'd escalate it and check travel, PTO and badge records first.

## Part 7 — What we found on our own

**What I looked for:** I first checked several patterns and found them normal:
- **Time of day:** no overnight logins except the July 4 attack.
- **Weekend activity per user:** each user's weekend share ranges from 1% to 14%, with no outliers.
- **One-day volume spikes** compared with each person's own normal: the failure rate on spike days matches the overall rate, so these are busy days, not attacks.
- **Month-to-month failure rates:** each user's rate is stable over time.
- **Shared IP addresses:** the most-shared addresses are used by about 270 Illinois users each, so they're office networks.

I then focused on how failures and successes relate. I grouped each username's failed attempts into "bursts" of consecutive failures less than 15 minutes apart, and checked whether a burst could reach 5 failures, a common lockout setting, and still be followed by a successful login.

**What I found:** there's no sign that an account lockout control exists. Leaving out the two known attack accounts, 793 bursts on 187 ordinary usernames reached 5 or more failures. 698 of them were followed by a successful login within 15 minutes, every one from the same IP as the failures. The longest ordinary bursts were 11 failures in a row that then got in (for example, `ABragger43` and `MVedeniktov67`). The pattern itself looks innocent. The number of long bursts is at or below what you'd expect if each person mistyped at random at their own usual rate, and the success always comes from the same IP. So these look like employees mistyping their own passwords, not someone guessing them.

**Worth escalating?** Yes, but as a control finding, not an incident. The same missing lockout let the July 4 attack on `EJeanneau51` try 8,444 passwords without stopping. Ordinary users show that nothing stops a password guesser after 5, 10 or more tries on any account.

**One additional check:** get the system's actual authentication configuration, meaning its lockout threshold, lockout duration and rate limiting, to confirm whether lockout is disabled or set very high. If it's disabled, that's a SOC 2 finding on its own.
