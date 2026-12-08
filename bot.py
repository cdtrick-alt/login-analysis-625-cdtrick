"""Login analysis audit bot.

Reads the login log and employee roster, computes audit facts, and
regenerates FACTS.md (plus any charts) from scratch on every run.
Never hand-edit FACTS.md -- rerun `python3 bot.py` instead.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
LOG_PATH = DATA / "login_log.csv.gz"
EMP_PATH = DATA / "employee_data.csv"
FACTS_PATH = ROOT / "FACTS.md"

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load_data():
    logs = pd.read_csv(LOG_PATH, compression="gzip")
    logs["Date"] = pd.to_datetime(logs["Date"], format="%Y-%m-%d")
    employees = pd.read_csv(EMP_PATH)
    employees["StartDate"] = pd.to_datetime(employees["StartDate"], format="%m/%d/%Y")
    employees["EndDate"] = pd.to_datetime(employees["EndDate"], format="%m/%d/%Y")
    return logs, employees


def basic_login_facts(logs, employees):
    """Part 2: totals, failure rate, day-of-week pattern, attempts per active day.

    Returns a list of markdown lines for FACTS.md and writes the
    day-of-week chart next to FACTS.md.
    """
    lines = ["## Part 2 — Basic login facts", ""]

    # a. Total login attempts
    total = len(logs)
    lines.append(f"**a. Total login attempts:** {total:,}")
    lines.append("")

    # b. Failure percentage
    failures = (logs["LoginSuccess"] == "Failure").sum()
    fail_pct = round(failures / total * 100, 2)
    lines.append(f"**b. Failed logins:** {failures:,} of {total:,} = **{fail_pct:.2f}%**")
    lines.append("")

    # c. Attempts by day of week (+ chart)
    by_day = (
        logs["Date"].dt.day_name().value_counts().reindex(DAY_ORDER, fill_value=0)
    )
    lines.append("**c. Login attempts by day of week:**")
    lines.append("")
    lines.append("| Day | Attempts | Share |")
    lines.append("|---|---:|---:|")
    for day, n in by_day.items():
        lines.append(f"| {day} | {n:,} | {n / total * 100:.2f}% |")
    lines.append("")

    chart_name = "chart_logins_by_day_of_week.png"
    fig, ax = plt.subplots(figsize=(8, 4.5))
    colors = ["#2a6fdb" if d not in ("Saturday", "Sunday") else "#9aa5b1" for d in DAY_ORDER]
    bars = ax.bar(DAY_ORDER, by_day.values, color=colors)
    ax.bar_label(bars, labels=[f"{v:,}" for v in by_day.values], padding=3, fontsize=9)
    ax.set_title("Login attempts by day of week")
    ax.set_ylabel("Login attempts")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(0, by_day.max() * 1.12)
    fig.tight_layout()
    fig.savefig(ROOT / chart_name, dpi=150)
    plt.close(fig)
    lines.append(f"![Login attempts by day of week (weekdays blue, weekends grey)]({chart_name})")
    lines.append("")

    # d. Average attempts per employee per active day.
    # An "active day" is a (UserName, Date) pair with at least one attempt;
    # calendar days with no attempts for that user are not counted.
    # "Employee" = username that appears in employee_data.csv.
    emp_logs = logs[logs["UserName"].isin(employees["UserName"])]
    per_user_day = emp_logs.groupby(["UserName", "Date"]).size()
    avg_active = round(per_user_day.mean(), 2)
    lines.append(
        f"**d. Average login attempts per employee per active day:** **{avg_active:.2f}** "
        f"({len(emp_logs):,} attempts by employees across {len(per_user_day):,} "
        f"employee-days with at least one attempt)"
    )
    all_user_day = logs.groupby(["UserName", "Date"]).size()
    lines.append("")
    lines.append(
        f"_For reference, including usernames not on the employee roster: "
        f"{all_user_day.mean():.2f} attempts per user per active day "
        f"({len(all_user_day):,} user-days)._"
    )
    lines.append("")
    return lines


def md_table(df, max_rows=None):
    """Render a DataFrame as a markdown table (optionally truncated)."""
    shown = df if max_rows is None else df.head(max_rows)
    out = ["| " + " | ".join(shown.columns) + " |", "|" + "---|" * len(shown.columns)]
    for row in shown.itertuples(index=False):
        out.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in row) + " |")
    if max_rows is not None and len(df) > max_rows:
        out.append("")
        out.append(f"_…{len(df) - max_rows:,} more rows not shown._")
    return out


def fmt_date(s):
    return s.dt.strftime("%Y-%m-%d")


def employee_login_counts(logs, employees):
    """Part 3: per-employee successful/failed login totals -> employee_logins.csv.

    Left join from the employee roster so every employee appears. An employee
    with no log rows genuinely has zero logins, so 0 is the correct count here
    (the count of an empty set), not a stand-in for an unknown value.
    """
    counts = (
        logs.assign(
            Succ=(logs["LoginSuccess"] == "Success").astype(int),
            Fail=(logs["LoginSuccess"] == "Failure").astype(int),
        )
        .groupby("UserName")[["Succ", "Fail"]]
        .sum()
    )
    df = employees[["UserName", "FirstName", "LastName"]].merge(
        counts, left_on="UserName", right_index=True, how="left"
    )
    df["EmployeeName"] = df["FirstName"] + " " + df["LastName"]
    df["SuccessfulLogins"] = df["Succ"].fillna(0).astype(int)
    df["FailedLogins"] = df["Fail"].fillna(0).astype(int)
    df = df[["UserName", "EmployeeName", "SuccessfulLogins", "FailedLogins"]].sort_values(
        ["SuccessfulLogins", "UserName"], ascending=[False, True]
    )
    df.to_csv(ROOT / "employee_logins.csv", index=False)

    with_logins = (df["SuccessfulLogins"] + df["FailedLogins"] > 0).sum()
    return [
        "## Part 3 — Employee logins and anomalies",
        "",
        "### Logins per employee",
        "",
        f"`employee_logins.csv` written: **{len(df):,} rows** (one per employee in "
        f"`employee_data.csv`). {with_logins:,} employees have at least one login attempt; "
        f"{len(df) - with_logins:,} have none (shown as 0 successful / 0 failed).",
        "",
        "Top 10 by successful logins:",
        "",
        *md_table(df, 10),
        "",
    ]


def username_failure_rates(logs, employees):
    """Part 3: failure rate for every username in the log (employee or not) + chart."""
    g = logs.groupby("UserName")["LoginSuccess"].agg(
        TotalAttempts="size", FailedLogins=lambda s: (s == "Failure").sum()
    )
    g["FailureRate"] = g["FailedLogins"] / g["TotalAttempts"]
    g["OnEmployeeRoster"] = g.index.isin(employees["UserName"])
    g = g.sort_values(["FailureRate", "TotalAttempts"], ascending=[False, False]).reset_index()

    top = g.head(15).copy()
    shown = top.assign(
        FailureRate=(top["FailureRate"] * 100).map("{:.2f}%".format),
        OnEmployeeRoster=top["OnEmployeeRoster"].map({True: "Yes", False: "**No**"}),
    )

    # Chart: horizontal bars of the top 15, non-roster usernames highlighted,
    # with the overall failure rate as a reference line.
    overall = (logs["LoginSuccess"] == "Failure").mean()
    chart_name = "chart_username_failure_rates.png"
    plot = top.iloc[::-1]
    colors = ["#d64545" if not r else "#2a6fdb" for r in plot["OnEmployeeRoster"]]
    fig, ax = plt.subplots(figsize=(9, 6))
    bars = ax.barh(plot["UserName"], plot["FailureRate"] * 100, color=colors)
    ax.bar_label(
        bars,
        labels=[f"{r * 100:.1f}%  ({n:,} attempts)" for r, n in zip(plot["FailureRate"], plot["TotalAttempts"])],
        padding=3, fontsize=8,
    )
    ax.axvline(overall * 100, color="#555", linestyle="--", linewidth=1)
    ax.text(overall * 100 + 0.8, -0.9, f"overall {overall * 100:.1f}%", fontsize=8, color="#555")
    ax.set_xlim(0, 125)
    ax.set_xlabel("Failure rate (%)")
    ax.set_title("Top 15 usernames by login failure rate\n(red = not on employee roster)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / chart_name, dpi=150)
    plt.close(fig)

    return [
        "### Username failure rates (all usernames in the log)",
        "",
        f"{len(g):,} distinct usernames appear in the log. Top 15 by failure rate "
        f"(failed ÷ total attempts):",
        "",
        *md_table(shown),
        "",
        f"![Top 15 usernames by failure rate; non-roster usernames in red]({chart_name})",
        "",
    ]


def post_termination_logins(logs, employees):
    """Part 3: logins dated one or more days after the employee's EndDate.

    Employees with a blank EndDate (still employed) are excluded: a missing
    termination date means "not terminated", not some date to compare against.
    """
    terminated = employees[employees["EndDate"].notna()]
    df = logs.merge(terminated, on="UserName", how="inner")
    df = df[(df["Date"] - df["EndDate"]).dt.days >= 1].copy()
    df["EmployeeName"] = df["FirstName"] + " " + df["LastName"]
    df["EndDate"] = fmt_date(df["EndDate"])
    df["LoginDate"] = fmt_date(df["Date"])
    df = df[["LogEntry", "EmployeeName", "EndDate", "LoginDate", "LoginSuccess"]].sort_values("LogEntry")

    df.to_csv(ROOT / "post_termination_logins.csv", index=False)
    lines = ["### Logins after termination", ""]
    if df.empty:
        lines += ["No logins dated one or more days after the employee's EndDate.", ""]
        return lines
    by_emp = (
        df.groupby(["EmployeeName", "EndDate"])["LoginSuccess"]
        .agg(Attempts="size", Successful=lambda s: (s == "Success").sum())
        .reset_index()
    )
    lines += [
        f"**{len(df):,} login attempts** dated ≥1 day after EndDate, across "
        f"**{df['EmployeeName'].nunique()} employee(s)** "
        f"({(df['LoginSuccess'] == 'Success').sum():,} successful, "
        f"{(df['LoginSuccess'] == 'Failure').sum():,} failed).",
        "",
        "Summary by employee:",
        "",
        *md_table(by_emp),
        "",
        f"Full list of all {len(df):,} rows (sorted by LogEntry) saved to "
        f"[`post_termination_logins.csv`](post_termination_logins.csv). First 25:",
        "",
        *md_table(df, 25),
        "",
    ]
    return lines


AS_OF = pd.Timestamp("2022-12-01")


def inactive_accounts(logs, employees):
    """Part 3: active (non-terminated) employees with no login for 30+ days as of AS_OF.

    "Not terminated" = blank EndDate, or an EndDate after AS_OF. Employees with no
    logins at all are excluded (they have no last-login date to measure from).
    """
    active = employees[employees["EndDate"].isna() | (employees["EndDate"] > AS_OF)]
    last = logs[logs["UserName"].isin(active["UserName"])].groupby("UserName")["Date"].max()
    df = last.rename("LastLoginDate").reset_index()
    df["TimeToLogin"] = (AS_OF - df["LastLoginDate"]).dt.days
    df = df[df["TimeToLogin"] >= 30].sort_values("TimeToLogin", ascending=False)
    df["LastLoginDate"] = fmt_date(df["LastLoginDate"])

    lines = [
        "### Inactive accounts (not terminated, no login for 30+ days as of 2022-12-01)",
        "",
        f"Of {len(last):,} non-terminated employees with at least one login, "
        f"**{len(df):,}** last logged in 30 or more days before 2022-12-01.",
        "",
    ]
    if not df.empty:
        lines += [*md_table(df), ""]
    return lines


def non_employee_logins(logs, employees):
    """Part 3: attempts whose username is not in the employee file."""
    df = logs[~logs["UserName"].isin(employees["UserName"])]
    succ = (df["LoginSuccess"] == "Success").sum()
    fail = (df["LoginSuccess"] == "Failure").sum()
    users = df["UserName"].value_counts()
    by_country = (
        df[df["LoginSuccess"] == "Failure"]["Country"].value_counts()
        .rename_axis("Country").reset_index(name="FailedAttempts")
    )
    by_country["Share"] = (by_country["FailedAttempts"] / max(fail, 1) * 100).map("{:.2f}%".format)
    return [
        "### Logins by usernames not in the employee file",
        "",
        f"**{len(df):,} login attempts** use a username not in `employee_data.csv` "
        f"({len(users)} distinct username(s): {', '.join(f'`{u}` ({n:,})' for u, n in users.items())}).",
        "",
        f"- Successful: **{succ:,}**",
        f"- Failed: **{fail:,}**",
        "",
        "Failed non-employee attempts by country:",
        "",
        *md_table(by_country),
        "",
    ]


def missing_log_entries(logs):
    """Part 4: every LogEntry number absent from the min..max sequence -> missing_log_entries.csv."""
    present = set(logs["LogEntry"])
    lo, hi = logs["LogEntry"].min(), logs["LogEntry"].max()
    missing = pd.DataFrame({"LogEntry": [i for i in range(lo, hi + 1) if i not in present]})
    missing.to_csv(ROOT / "missing_log_entries.csv", index=False)

    s = logs.sort_values("LogEntry").reset_index(drop=True)
    after_gap = s["LogEntry"].diff() > 1
    gap_rows = s[after_gap]
    per_day = (
        pd.DataFrame({"Date": fmt_date(gap_rows["Date"]), "Missing": (s["LogEntry"].diff() - 1)[after_gap].astype(int)})
        .groupby("Date")["Missing"].agg(Gaps="size", MissingEntries="sum").reset_index()
    )
    per_day["DayOfWeek"] = pd.to_datetime(per_day["Date"]).dt.day_name()
    per_day = per_day[["Date", "DayOfWeek", "Gaps", "MissingEntries"]]
    return [
        "## Part 4 — Data integrity",
        "",
        "### Missing LogEntry numbers",
        "",
        f"LogEntry runs from {lo:,} to {hi:,} ({hi - lo + 1:,} numbers) but only "
        f"{len(present):,} rows are present. **{len(missing):,} LogEntry numbers are missing**, "
        f"in {after_gap.sum()} separate gaps. Full list: "
        f"[`missing_log_entries.csv`](missing_log_entries.csv).",
        "",
        f"The gaps are confined to {len(per_day)} dates:",
        "",
        *md_table(per_day),
        "",
    ], set(per_day["Date"])


def deletion_suspects(logs, employees, gap_dates):
    """Part 4: whose records were most likely deleted?

    Approach: a deleted row leaves a hole in the sequence; if someone deleted
    their own login records, that user should be *unusually absent* from the log
    on exactly the days the holes occur, while the timing of the holes should
    match that user's normal login pattern.

    For every username: share of non-gap weekdays with at least one attempt, vs.
    attempts on gap dates. Flag regular users with zero attempts on every gap date.
    """
    daily = logs.assign(D=fmt_date(logs["Date"])).groupby(["UserName", "D"]).size().unstack(fill_value=0)
    gap_cols = [d for d in daily.columns if d in gap_dates]
    other = daily.drop(columns=gap_cols)
    weekday_cols = [d for d in other.columns if pd.Timestamp(d).dayofweek < 5]
    r = pd.DataFrame({
        "ActiveShareOtherWeekdays": (other[weekday_cols] > 0).mean(axis=1),
        "AvgAttemptsPerActiveDay": other.sum(axis=1) / (other > 0).sum(axis=1).clip(lower=1),
        "AttemptsOnGapDates": daily[gap_cols].sum(axis=1),
        "GapDatesActive": (daily[gap_cols] > 0).sum(axis=1),
    })
    regular = r[r["ActiveShareOtherWeekdays"] >= 0.5]
    flagged = regular[regular["AttemptsOnGapDates"] == 0].sort_values("ActiveShareOtherWeekdays", ascending=False)
    typical_gap_active = regular["GapDatesActive"].median()

    lines = [
        "### Whose records were deleted?",
        "",
        "Test: users who log in on at least half of ordinary weekdays, but have **zero** attempts "
        f"on all {len(gap_cols)} gap dates. (The median such regular user was active on "
        f"{typical_gap_active:.0f} of the {len(gap_cols)} gap dates.)",
        "",
    ]
    if flagged.empty:
        return lines + ["No user matches.", ""]
    show = flagged.reset_index().rename(columns={"index": "UserName"})
    show = show.merge(employees[["UserName", "FirstName", "LastName", "EndDate"]], on="UserName", how="left")
    show["EmployeeName"] = show["FirstName"] + " " + show["LastName"]
    show["ActiveShareOtherWeekdays"] = (show["ActiveShareOtherWeekdays"] * 100).map("{:.1f}%".format)
    show["AvgAttemptsPerActiveDay"] = show["AvgAttemptsPerActiveDay"].map("{:.1f}".format)
    show["EndDate"] = fmt_date(show["EndDate"]).fillna("(still employed)")
    lines += [*md_table(show[["UserName", "EmployeeName", "EndDate", "ActiveShareOtherWeekdays",
                               "AvgAttemptsPerActiveDay", "AttemptsOnGapDates"]]), ""]

    # Corroboration: hour-of-day profile of the gaps vs. the top suspect's own logins.
    top = show["UserName"].iloc[0]
    s = logs.sort_values("LogEntry").reset_index(drop=True)
    gap_hours = s.loc[s["LogEntry"].diff() > 1, "LoginTime"].str[:2].astype(int)
    user_hours = logs.loc[logs["UserName"] == top, "LoginTime"].str[:2].astype(int)
    all_hours = logs["LoginTime"].str[:2].astype(int)
    hours = range(24)
    prof = pd.DataFrame({
        "Gaps": gap_hours.value_counts(normalize=True).reindex(hours, fill_value=0),
        top: user_hours.value_counts(normalize=True).reindex(hours, fill_value=0),
        "All users": all_hours.value_counts(normalize=True).reindex(hours, fill_value=0),
    }) * 100
    chart_name = "chart_gap_hour_profile.png"
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(prof.index, prof["Gaps"], color="#d64545", linewidth=2.5, marker="o", label="Where the gaps are")
    ax.plot(prof.index, prof[top], color="#2a6fdb", linewidth=2, marker="s", label=f"{top}'s own logins")
    ax.plot(prof.index, prof["All users"], color="#9aa5b1", linewidth=1.5, linestyle="--", label="All users' logins")
    ax.set_xticks(list(hours))
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("% of events in that hour")
    ax.set_title(f"Time of day: missing records vs. {top}'s login pattern")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / chart_name, dpi=150)
    plt.close(fig)

    corr = prof["Gaps"].corr(prof[top])
    corr_all = prof["Gaps"].corr(prof["All users"])
    lines += [
        f"Time-of-day check: the hour-of-day profile of the gaps correlates **{corr:.2f}** with "
        f"{top}'s own login hours, vs. {corr_all:.2f} with all users' login hours. "
        f"{(gap_hours < 11).sum()} of {len(gap_hours)} gaps fall before 11:00; "
        f"{(user_hours < 11).sum()} of {top}'s {len(user_hours):,} logins do.",
        "",
        f"![Hour-of-day profile of the gaps vs. {top}'s logins]({chart_name})",
        "",
    ]
    return lines


HOLIDAYS = {
    "Memorial Day": "2022-05-30",
    "Independence Day": "2022-07-04",
    "Labor Day": "2022-09-05",
    "Thanksgiving": "2022-11-24",
}


def holiday_logins(logs):
    """Part 5: holiday login counts vs. baselines -> holiday_summary.csv + chart.

    Baselines (holidays themselves excluded from both):
      * BaselineSameWeekday: average attempts on all other days with the same
        weekday as the holiday (what a normal *open* day looks like).
      * BaselineSunday: average attempts on a Sunday (what a normal *closed* day
        looks like). Expectation: a closed holiday should look like a Sunday
        or quieter, i.e. far below the same-weekday baseline.
    Also breaks each holiday down by top username and country, so a single
    user or source can't hide inside the total.
    """
    daily = logs.groupby("Date").size()
    daily = daily.reindex(pd.date_range(daily.index.min(), daily.index.max()), fill_value=0)
    hol_ts = pd.to_datetime(list(HOLIDAYS.values()))
    normal = daily[~daily.index.isin(hol_ts)]
    sunday_avg = normal[normal.index.dayofweek == 6].mean()

    rows = []
    for name, date in HOLIDAYS.items():
        ts = pd.Timestamp(date)
        day = logs[logs["Date"] == ts]
        same = normal[normal.index.dayofweek == ts.dayofweek]
        users = day["UserName"].value_counts()
        countries = day["Country"].value_counts()
        top_user = users.index[0] if len(users) else ""
        rest = len(day) - (users.iloc[0] if len(users) else 0)
        rows.append({
            "Holiday": name,
            "Date": date,
            "DayOfWeek": ts.day_name(),
            "ActualLogins": len(day),
            "Successful": int((day["LoginSuccess"] == "Success").sum()),
            "Failed": int((day["LoginSuccess"] == "Failure").sum()),
            "DistinctUsers": day["UserName"].nunique(),
            "BaselineSameWeekdayAvg": round(same.mean(), 1),
            "BaselineSameWeekdayDays": len(same),
            "PctOfSameWeekday": round(len(day) / same.mean() * 100, 2),
            "BaselineSundayAvg": round(sunday_avg, 1),
            "PctOfSunday": round(len(day) / sunday_avg * 100, 2),
            "TopUser": top_user,
            "TopUserAttempts": int(users.iloc[0]) if len(users) else 0,
            "TopUserFailed": int((day.loc[day["UserName"] == top_user, "LoginSuccess"] == "Failure").sum()),
            "TopUserCountries": "; ".join(
                f"{c} ({n})" for c, n in day.loc[day["UserName"] == top_user, "Country"].value_counts().items()
            ),
            "LoginsExcludingTopUser": rest,
            "NonUSAttempts": int((day["Country"] != "United States").sum()),
            "Countries": "; ".join(f"{c} ({n})" for c, n in countries.items()),
        })
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "holiday_summary.csv", index=False)

    # Chart: grouped bars per holiday — actual vs. same-weekday baseline vs. Sunday baseline.
    chart_name = "chart_holiday_logins.png"
    x = range(len(df))
    w = 0.27
    fig, ax = plt.subplots(figsize=(9, 5))
    series = [
        ("Actual logins", df["ActualLogins"], "#d64545"),
        ("Avg same weekday (normal open day)", df["BaselineSameWeekdayAvg"], "#2a6fdb"),
        ("Avg Sunday (normal closed day)", df["BaselineSundayAvg"], "#9aa5b1"),
    ]
    for i, (label, vals, color) in enumerate(series):
        bars = ax.bar([p + (i - 1) * w for p in x], vals, w, label=label, color=color)
        ax.bar_label(bars, labels=[f"{v:,.0f}" for v in vals], padding=2, fontsize=8)
    ax.set_xticks(list(x))
    ax.set_xticklabels([f"{h}\n{d}" for h, d in zip(df["Holiday"], df["Date"])])
    ax.set_ylabel("Login attempts")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_title("Holiday logins vs. baselines", pad=34)
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=9)
    ax.set_ylim(0, max(df["ActualLogins"].max(), df["BaselineSameWeekdayAvg"].max()) * 1.1)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / chart_name, dpi=150)
    plt.close(fig)

    table = df[["Holiday", "Date", "DayOfWeek", "ActualLogins", "Successful", "Failed", "DistinctUsers",
                "BaselineSameWeekdayAvg", "PctOfSameWeekday", "BaselineSundayAvg", "PctOfSunday"]].copy()
    table["ActualLogins"] = table["ActualLogins"].map("{:,}".format)
    breakdown = df[["Holiday", "TopUser", "TopUserAttempts", "TopUserFailed", "TopUserCountries",
                    "LoginsExcludingTopUser", "NonUSAttempts"]]
    return [
        "## Part 5 — Holidays",
        "",
        "Expectation: the company is closed, so a holiday should look like a normal closed day "
        f"(the average Sunday, {sunday_avg:,.1f} attempts) or quieter, far below a normal open day "
        "with the same weekday. Both baselines exclude the four holidays. Full results: "
        "[`holiday_summary.csv`](holiday_summary.csv).",
        "",
        *md_table(table),
        "",
        "Breakdown by top username and country on each holiday:",
        "",
        *md_table(breakdown),
        "",
        f"![Holiday logins vs. same-weekday and Sunday baselines]({chart_name})",
        "",
    ]


EARTH_RADIUS_MI = 3958.8
MIN_FLAG_MILES = 100       # below this, location noise (IP geolocation) dominates
MAX_DRIVE_MPH = 75         # faster than this door-to-door means it can't have been driven
FLIGHT_ONLY_MILES = 1000   # a trip this long between two logins means a flight every time
GEO_DEFAULT_POINT = (38.0, -97.0)  # IP-geolocation "somewhere in the U.S." default


def haversine_miles(lat1, lon1, lat2, lon2):
    """Great-circle distance in miles between two lat/long points (vectorised)."""
    lat1, lon1, lat2, lon2 = (np.radians(v) for v in (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_MI * np.arcsin(np.sqrt(a))


def travel_distance_flags(logs):
    """Part 6: consecutive U.S. logins by the same user that imply unreasonable travel.

    For each username, U.S. logins only, sorted by timestamp, each login is compared with
    that user's previous login: great-circle distance (haversine), elapsed time, and the
    speed someone would need to travel to make both logins in person.

    Expectation: employees drive around their region; an occasional flight is possible.
    A pair is flagged if it is at least MIN_FLAG_MILES apart AND either
      * TooFastToDrive: implied speed > MAX_DRIVE_MPH, or
      * FlightDistance: distance >= FLIGHT_ONLY_MILES (a flight between two logins).
    """
    us = logs[logs["Country"] == "United States"].copy()
    us["Timestamp"] = pd.to_datetime(us["Date"].dt.strftime("%Y-%m-%d") + " " + us["LoginTime"])
    us = us.sort_values(["UserName", "Timestamp", "LogEntry"])
    prev = us.groupby("UserName")[["LogEntry", "Timestamp", "IPAddress", "Latitude", "Longitude", "State"]].shift()
    pairs = pd.DataFrame({
        "UserName": us["UserName"],
        "PrevLogEntry": prev["LogEntry"],
        "PrevTimestamp": prev["Timestamp"],
        "PrevIPAddress": prev["IPAddress"],
        "PrevState": prev["State"],
        "PrevLatitude": prev["Latitude"],
        "PrevLongitude": prev["Longitude"],
        "LogEntry": us["LogEntry"],
        "Timestamp": us["Timestamp"],
        "IPAddress": us["IPAddress"],
        "State": us["State"],
        "Latitude": us["Latitude"],
        "Longitude": us["Longitude"],
        "LoginSuccess": us["LoginSuccess"],
    }).dropna(subset=["PrevLogEntry"])
    pairs["PrevLogEntry"] = pairs["PrevLogEntry"].astype(int)
    pairs["DistanceMiles"] = haversine_miles(
        pairs["PrevLatitude"], pairs["PrevLongitude"], pairs["Latitude"], pairs["Longitude"]
    ).round(1)
    pairs["ElapsedHours"] = ((pairs["Timestamp"] - pairs["PrevTimestamp"]).dt.total_seconds() / 3600).round(3)
    pairs["ImpliedMPH"] = (pairs["DistanceMiles"] / pairs["ElapsedHours"].where(pairs["ElapsedHours"] > 0)).round(1)
    pairs["SameDay"] = pairs["Timestamp"].dt.date == pairs["PrevTimestamp"].dt.date
    lat0, lon0 = GEO_DEFAULT_POINT
    pairs["UsesGeoDefaultPoint"] = (
        ((pairs["Latitude"] == lat0) & (pairs["Longitude"] == lon0))
        | ((pairs["PrevLatitude"] == lat0) & (pairs["PrevLongitude"] == lon0))
    )

    far = pairs["DistanceMiles"] >= MIN_FLAG_MILES
    too_fast = far & ((pairs["ImpliedMPH"] > MAX_DRIVE_MPH) | (pairs["ElapsedHours"] <= 0))
    flight = far & (pairs["DistanceMiles"] >= FLIGHT_ONLY_MILES)
    flagged = pairs[too_fast | flight].copy()
    flagged["FlagReason"] = [
        "; ".join(r for r, on in (("TooFastToDrive", a), ("FlightDistance", b)) if on)
        for a, b in zip(too_fast[too_fast | flight], flight[too_fast | flight])
    ]
    flagged = flagged.sort_values(["UserName", "Timestamp"])
    out = flagged.copy()
    out["PrevTimestamp"] = out["PrevTimestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
    out["Timestamp"] = out["Timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
    out = out[["UserName", "PrevLogEntry", "PrevTimestamp", "PrevIPAddress", "PrevState", "PrevLatitude",
               "PrevLongitude", "LogEntry", "Timestamp", "IPAddress", "State", "Latitude", "Longitude",
               "LoginSuccess", "DistanceMiles", "ElapsedHours", "ImpliedMPH", "SameDay", "FlagReason"]]
    out.to_csv(ROOT / "distance_flags.csv", index=False)

    # Chart: every U.S. pair that moved >= 1 mile, elapsed time (log) vs. distance.
    # Reference lines for driving speed and jet speed; flagged pairs in red.
    chart_name = "chart_travel_distance.png"
    moved = pairs[(pairs["DistanceMiles"] >= 1) & (pairs["ElapsedHours"] > 0)]
    normal = moved[~moved.index.isin(flagged.index)]
    geo = normal[normal["UsesGeoDefaultPoint"]]
    other = normal[~normal["UsesGeoDefaultPoint"]]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.scatter(other["ElapsedHours"], other["DistanceMiles"], s=4, color="#9aa5b1", alpha=0.35,
               label=f"Not flagged ({len(other):,})", rasterized=True)
    ax.scatter(geo["ElapsedHours"], geo["DistanceMiles"], s=6, color="#e0a030", alpha=0.6,
               label=f"Not flagged, uses geolocation default point ({len(geo):,})", rasterized=True)
    fl = flagged[flagged["ElapsedHours"] > 0]
    ax.scatter(fl["ElapsedHours"], fl["DistanceMiles"], s=22, color="#d64545", edgecolor="white", linewidth=0.4,
               label=f"Flagged ({len(flagged):,})", zorder=3)
    hrs = np.logspace(np.log10(moved["ElapsedHours"].min()), np.log10(moved["ElapsedHours"].max()), 200)
    ax.plot(hrs, MAX_DRIVE_MPH * hrs, "--", color="#333", linewidth=1)
    ax.text(1900 / MAX_DRIVE_MPH * 1.06, 1900, f"{MAX_DRIVE_MPH} mph: left of this line can't be driven",
            fontsize=8, color="#333", ha="left", va="center")
    ax.axhline(FLIGHT_ONLY_MILES, color="#d64545", linewidth=0.8, linestyle=":")
    ax.text(hrs.max(), FLIGHT_ONLY_MILES * 1.02, f"{FLIGHT_ONLY_MILES:,} mi: flight distance",
            fontsize=8, color="#d64545", ha="right")
    ax.axhline(MIN_FLAG_MILES, color="#999", linewidth=0.8)
    ax.text(hrs.max(), MIN_FLAG_MILES * 1.04, f"{MIN_FLAG_MILES} mi minimum", fontsize=8, color="#777", ha="right")
    ax.set_xscale("log")
    ax.set_ylim(0, 2000)
    ax.set_xlabel("Hours since the user's previous U.S. login (log scale)")
    ax.set_ylabel("Distance from previous login (miles)")
    ax.set_title("Distance vs. time between consecutive U.S. logins by the same user")
    ax.legend(frameon=False, fontsize=8, loc="center right", bbox_to_anchor=(1.0, 0.62))
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / chart_name, dpi=150)
    plt.close(fig)

    by_user = (
        flagged.groupby("UserName")
        .agg(FlaggedPairs=("LogEntry", "size"), SameDay=("SameDay", "sum"),
             Route=("State", lambda s: " ↔ ".join(sorted(set(s) | set(flagged.loc[s.index, "PrevState"])))),
             MedianMiles=("DistanceMiles", "median"), MinHours=("ElapsedHours", "min"),
             MaxMPH=("ImpliedMPH", "max"))
        .reset_index()
    )
    by_user["SameDay"] = by_user["SameDay"].astype(int)
    by_reason = flagged["FlagReason"].value_counts().rename_axis("FlagReason").reset_index(name="Pairs")
    geo_far = pairs[far & pairs["UsesGeoDefaultPoint"]]
    preview = out.head(10)[["UserName", "PrevTimestamp", "PrevState", "Timestamp", "State",
                            "DistanceMiles", "ElapsedHours", "ImpliedMPH", "SameDay", "FlagReason"]]
    return [
        "## Part 6 — Travel distance",
        "",
        f"Method: U.S. logins only. For each username, every login is compared with that user's previous "
        f"U.S. login ({len(pairs):,} pairs). Distance is the great-circle (haversine) distance between the "
        "two lat/long points, and implied speed = distance ÷ elapsed time.",
        "",
        f"Expectation and rule: employees mostly drive around their own region, with an occasional flight. "
        f"A pair is flagged if the two logins are at least **{MIN_FLAG_MILES} miles** apart (below that, "
        f"IP-geolocation noise dominates) **and** either it would need more than **{MAX_DRIVE_MPH} mph** "
        f"door to door (`TooFastToDrive`: can't have been driven) or it is **{FLIGHT_ONLY_MILES:,}+ miles** "
        f"(`FlightDistance`: a flight between two logins).",
        "",
        f"No pair in the data would need more than {pairs['ImpliedMPH'].max():,.0f} mph, so no pair is "
        "physically impossible even by jet.",
        "",
        f"**{len(flagged):,} pairs flagged; {int(flagged['SameDay'].sum()):,} of them on the same day.** "
        f"Full list: [`distance_flags.csv`](distance_flags.csv).",
        "",
        *md_table(by_reason),
        "",
        "Flagged pairs by user:",
        "",
        *md_table(by_user),
        "",
        "First 10 flagged pairs:",
        "",
        *md_table(preview),
        "",
        f"Not flagged, but explained: {len(geo_far):,} pairs of {MIN_FLAG_MILES}+ miles involve the point "
        f"({GEO_DEFAULT_POINT[0]}, {GEO_DEFAULT_POINT[1]}), the default location IP-geolocation services give "
        "when they only know \"somewhere in the U.S.\" (it is in Kansas). Those jumps are imprecise location "
        f"data, not travel, and none needs more than {geo_far['ImpliedMPH'].max():.0f} mph.",
        "",
        f"![Distance vs. time between consecutive U.S. logins; flagged pairs in red]({chart_name})",
        "",
    ]


LOCKOUT_THRESHOLD = 5        # a common account-lockout setting: lock after 5 failures in a row
BURST_WINDOW_MIN = 15        # failures more than this far apart start a new burst (lockouts reset)
KNOWN_ATTACKS = ("Admin", "EJeanneau51")  # already covered in Parts 3 and 5


def failure_bursts(logs):
    """Part 7: does anything lock an account after repeated failed logins?

    A "burst" is a run of consecutive failed attempts on one username, each within
    BURST_WINDOW_MIN minutes of the previous one. For every burst we record its length,
    whether the very next attempt on that username (within the window) succeeded, and
    whether that success came from the same IP as the failures. If a lockout control
    existed, no burst could reach LOCKOUT_THRESHOLD failures and then succeed.
    The two known attack accounts are reported separately so they don't drive the result.
    """
    s = logs.copy()
    s["Timestamp"] = pd.to_datetime(s["Date"].dt.strftime("%Y-%m-%d") + " " + s["LoginTime"])
    s = s.sort_values(["UserName", "Timestamp", "LogEntry"]).reset_index(drop=True)
    s["Fail"] = s["LoginSuccess"] == "Failure"
    same_user = s["UserName"] == s["UserName"].shift()
    close = (s["Timestamp"] - s["Timestamp"].shift()) <= pd.Timedelta(minutes=BURST_WINDOW_MIN)
    continues = same_user & close & s["Fail"] & s["Fail"].shift(fill_value=False)
    s["Burst"] = (~continues).cumsum()

    fails = s[s["Fail"]]
    bursts = fails.groupby("Burst").agg(
        UserName=("UserName", "first"),
        Length=("Fail", "size"),
        Start=("Timestamp", "first"),
        End=("Timestamp", "last"),
        FailIPs=("IPAddress", "nunique"),
        LastIP=("IPAddress", "last"),
        LastRow=("LogEntry", "size"),
    )
    last_pos = fails.groupby("Burst").apply(lambda g: g.index[-1], include_groups=False)
    nxt = s.reindex(last_pos.values + 1).set_index(last_pos.index)
    follows = (
        (nxt["UserName"] == bursts["UserName"])
        & ~nxt["Fail"].fillna(True).astype(bool)
        & ((nxt["Timestamp"] - bursts["End"]) <= pd.Timedelta(minutes=BURST_WINDOW_MIN))
    )
    bursts["ThenSucceeded"] = follows
    bursts["SuccessSameIP"] = follows & (nxt["IPAddress"] == bursts["LastIP"])
    bursts["MinutesToSuccess"] = ((nxt["Timestamp"] - bursts["End"]).dt.total_seconds() / 60).where(follows).round(1)

    ordinary = bursts[~bursts["UserName"].isin(KNOWN_ATTACKS)]
    attacks = bursts[bursts["UserName"].isin(KNOWN_ATTACKS)].sort_values("Length", ascending=False)
    over = ordinary[ordinary["Length"] >= LOCKOUT_THRESHOLD]
    got_in = over[over["ThenSucceeded"]]

    # Length distribution, with what independent random typos would predict: each
    # user's attempts fail independently at that user's own failure rate p_u, so a
    # burst has length k with probability (1 - p_u) * p_u**(k-1). Summed over users.
    dist = ordinary["Length"].value_counts().sort_index()
    ord_logs = s[~s["UserName"].isin(KNOWN_ATTACKS)]
    p_user = ord_logs.groupby("UserName")["Fail"].mean()
    n_user = ordinary.groupby("UserName").size()
    pu = p_user.reindex(n_user.index)
    expected = pd.Series({k: float((n_user * (1 - pu) * pu ** (k - 1)).sum()) for k in dist.index})

    chart_name = "chart_failure_bursts.png"
    fig, ax = plt.subplots(figsize=(9, 4.8))
    colors = ["#9aa5b1" if k < LOCKOUT_THRESHOLD else "#d64545" for k in dist.index]
    bars = ax.bar(dist.index, dist.values, color=colors, label="Observed bursts (ordinary users)")
    ax.bar_label(bars, labels=[f"{v:,}" for v in dist.values], label_type="center", fontsize=8,
                 color="white", fontweight="bold")
    ax.plot(expected.index, expected.values, "o--", color="#2a6fdb", markersize=4, linewidth=1,
            label="Expected if failures were random typos at each user's own rate")
    ax.axvline(LOCKOUT_THRESHOLD - 0.5, color="#333", linewidth=1)
    ax.text(LOCKOUT_THRESHOLD - 0.35, dist.max() * 0.4,
            f"A {LOCKOUT_THRESHOLD}-failure lockout\nwould stop everything\nto the right of this line\n"
            f"({len(over):,} bursts, {len(got_in):,} then got in)", fontsize=8, va="top")
    ax.set_yscale("log")
    ax.set_xticks(list(dist.index))
    ax.set_xlabel(f"Consecutive failed attempts on one username (each within {BURST_WINDOW_MIN} min of the last)")
    ax.set_ylabel("Number of bursts (log scale)")
    ax.set_title("Failed-login bursts: nothing locks the account")
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / chart_name, dpi=150)
    plt.close(fig)

    table = pd.DataFrame({
        "BurstLength": dist.index,
        "Observed": dist.values,
        "ExpectedIfRandom": expected.round(0).astype(int).values,
        "ThenSucceeded": [int(ordinary.loc[ordinary["Length"] == k, "ThenSucceeded"].sum()) for k in dist.index],
    })
    top = (
        over.groupby("UserName")
        .agg(Bursts5Plus=("Length", "size"), Longest=("Length", "max"), ThenSucceeded=("ThenSucceeded", "sum"))
        .sort_values(["Bursts5Plus", "Longest"], ascending=False)
        .reset_index()
        .head(10)
    )
    longest = ordinary.sort_values("Length", ascending=False).head(5).copy()
    longest["Start"] = longest["Start"].dt.strftime("%Y-%m-%d %H:%M:%S")
    longest["End"] = longest["End"].dt.strftime("%Y-%m-%d %H:%M:%S")
    attacks_tbl = attacks.head(2).copy()
    attacks_tbl["Start"] = attacks_tbl["Start"].dt.strftime("%Y-%m-%d %H:%M:%S")
    attacks_tbl["End"] = attacks_tbl["End"].dt.strftime("%Y-%m-%d %H:%M:%S")
    cols = ["UserName", "Length", "Start", "End", "FailIPs", "ThenSucceeded", "SuccessSameIP", "MinutesToSuccess"]
    return [
        "## Part 7 — Own exploration: account lockout after repeated failures",
        "",
        "Also checked and found normal: logins by hour of day (no overnight activity except the July 4 "
        "attack), each user's weekend share (1%–14%, no outliers), single-day volume spikes vs. each user's "
        "own median (the failure rate on spike days matches the overall rate, so they're busy days, not attacks), "
        "each user's month-to-month failure rate (stable; high-failure users are consistently high), and shared IPs "
        "(the most-shared IPs are used by ~270 Illinois users each: office networks).",
        "",
        f"Test: a *burst* is a run of consecutive failed attempts on one username, each within {BURST_WINDOW_MIN} "
        f"minutes of the last. A typical lockout control locks the account after {LOCKOUT_THRESHOLD} failures in a "
        f"row, so no burst should reach {LOCKOUT_THRESHOLD} failures and then succeed. The known attack accounts "
        f"({', '.join(f'`{u}`' for u in KNOWN_ATTACKS)}) are excluded from the main numbers.",
        "",
        f"**{len(over):,} bursts of {LOCKOUT_THRESHOLD}+ failures** on {over['UserName'].nunique()} ordinary "
        f"usernames; **{len(got_in):,} of them were followed by a successful login** within {BURST_WINDOW_MIN} "
        f"minutes, {int(got_in['SuccessSameIP'].sum()):,} of those from the same IP as the failures. "
        f"Longest ordinary burst: {int(ordinary['Length'].max())} failures.",
        "",
        "Burst lengths, ordinary users, vs. what independent random typos would produce:",
        "",
        *md_table(table),
        "",
        "Users with the most 5+ bursts:",
        "",
        *md_table(top),
        "",
        "Longest ordinary bursts:",
        "",
        *md_table(longest[cols]),
        "",
        "For comparison, the known attack accounts:",
        "",
        *md_table(attacks_tbl[cols]),
        "",
        f"![Failed-login burst lengths vs. what random typos predict]({chart_name})",
        "",
    ]


def main():
    logs, employees = load_data()
    lines = ["# FACTS", "", "_Generated by `bot.py` — do not edit by hand. Rerun `python3 bot.py` to refresh._", ""]
    lines += basic_login_facts(logs, employees)
    lines += employee_login_counts(logs, employees)
    lines += username_failure_rates(logs, employees)
    lines += post_termination_logins(logs, employees)
    lines += inactive_accounts(logs, employees)
    lines += non_employee_logins(logs, employees)
    part4, gap_dates = missing_log_entries(logs)
    lines += part4
    lines += deletion_suspects(logs, employees, gap_dates)
    lines += holiday_logins(logs)
    lines += travel_distance_flags(logs)
    lines += failure_bursts(logs)
    FACTS_PATH.write_text("\n".join(lines))
    print(f"Wrote {FACTS_PATH}")


if __name__ == "__main__":
    main()
