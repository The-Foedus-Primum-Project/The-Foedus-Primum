#!/usr/bin/env python3
"""
Suite 4 (v5.3.0 Commit 5): Restraint, Withdrawal, Post-Exit, and Defense Exit Clocks.
Deterministic seed SEED = 5212576 (independent of Suites 0-3).

Treaty sources (The_Foedus_Primum_v5.3.0.md):
  - Seam 13: Book V, Title I, Section 2 and Title IV, Rung 5 - domestic physical or administrative holds count toward
    the rolling 14-day / 72-hour restraint ceiling; a single or cumulative unauthorized hold beyond 4 hours within any
    rolling 14 days is referred automatically as state obstruction.
  - Seam 16: Book V, Title I, Section 2 - Provisional Escrow Drawdown and Tolling Notice issued at once, provisional
    tolling from issuance pending the 30-day ruling, 3-hour emergency docket; 36-month outer tolling sunset renewable
    by 6 months, at most two consecutive provisional renewals.
  - Seam 17: Book VII, Title V, Sections 2-3 - Post-Exit Pending-Proceeding Protocol and its dedicated escrow.
  - Seam 28: Charter Annex IV, Part I, Article 5 - 180-day ceiling on whichever of wall-clock or subjective time
    reaches it first; In-Situ Partitioning as a temporary backstop with escalating sanctions; 15-day registry clock;
    D2 bound by Book IV's 60-day clock without security-review tolling; Article 1 Exit-Clock Compliance Counter.
  - Seam 31: Charter Annex IV, Part I, Article 4 - advocate read-in within 14 days of D1 intake; delay tolls
    deadlines running against the mind, never those running in its favor.
Every engine is checked against an independent oracle or an exact certificate, plus deterministic witnesses.
"""

from __future__ import annotations

import bisect
import json
import random
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

import sys

sys.dont_write_bytecode = True  # importing Suite 3 must not leave bytecode in the repository
import fuzz_clocks_and_exits as legacy_clocks  # noqa: E402  Suite 3: the v5.2.1 tolling-renewal rule, as a cross-check

SEED = 5212576

# =====================================================================================================
# Seam 13: domestic holds inside the rolling restraint ceiling (time in integer minutes)
# =====================================================================================================
WINDOW_MIN = 14 * 24 * 60
CEILING_MIN = 72 * 60
HOLD_REFERRAL_MIN = 4 * 60


def window_sum(intervals: Sequence[Tuple[int, int]], t: Fraction) -> Fraction:
    """Restraint minutes inside the rolling window (t - 14 days, t]; concurrent restraints each count."""
    lo = t - WINDOW_MIN
    return sum((max(Fraction(0), min(Fraction(e), t) - max(Fraction(s), lo)) for s, e in intervals), Fraction(0))


def first_exceed(intervals: Sequence[Tuple[int, int]], threshold: int) -> Optional[Fraction]:
    """Engine: the instant the rolling-window sum reaches the threshold and then exceeds it. The sum is piecewise
    linear between the breakpoints {s, e, s + W, e + W}, so the crossing is solved exactly on the first segment
    whose right end exceeds the threshold."""
    pts = sorted({p for s, e in intervals for p in (s, e, s + WINDOW_MIN, e + WINDOW_MIN)})
    prev, s_prev = None, Fraction(0)
    for b in pts:
        s_b = window_sum(intervals, Fraction(b))
        if prev is not None and s_b > threshold:
            slope = (s_b - s_prev) / (b - prev)
            return prev + (threshold - s_prev) / slope
        prev, s_prev = b, s_b
    return None


def certify_first_exceed(intervals: Sequence[Tuple[int, int]], threshold: int, t: Optional[Fraction]) -> None:
    """Independent certificate: no breakpoint before t exceeds the threshold (so, by linearity between breakpoints,
    nothing before t does), the sum equals the threshold at t, and it exceeds it just after t."""
    pts = sorted({p for s, e in intervals for p in (s, e, s + WINDOW_MIN, e + WINDOW_MIN)})
    if t is None:
        assert all(window_sum(intervals, Fraction(b)) <= threshold for b in pts)
        return
    assert all(window_sum(intervals, Fraction(b)) <= threshold for b in pts if b < t)
    assert window_sum(intervals, t) == threshold
    later = [Fraction(b) for b in pts if b > t]
    step = min(Fraction(1, 1000), (later[0] - t) / 2) if later else Fraction(1, 1000)
    assert window_sum(intervals, t + step) > threshold


def corridor_hold_referral(holds: Sequence[Tuple[int, int, bool]]) -> Optional[Fraction]:
    """holds: (start, minutes, authorized). Unauthorized hold time, single or cumulative within 14 days, past 4 hours."""
    return first_exceed([(s, s + d) for s, d, ok in holds if not ok], HOLD_REFERRAL_MIN)


def restraint_ceiling_reached(orders: Sequence[Tuple[int, int]], holds: Sequence[Tuple[int, int, bool]]) -> Optional[Fraction]:
    """Ex parte NDAI / In Rem orders plus every domestic corridor hold, authorized or not, against the 72-hour ceiling:
    beyond this instant a reasoned continuation order from a full adversarial panel is required."""
    return first_exceed([(s, s + d) for s, d in orders] + [(s, s + d) for s, d, _ in holds], CEILING_MIN)


def first_draft_single_hold_referral(holds: Sequence[Tuple[int, int, bool]]) -> Optional[int]:
    """The rejected Commit 5A first draft: only one unauthorized hold longer than 4 hours was referred."""
    times = [s + HOLD_REFERRAL_MIN for s, d, ok in holds if not ok and d > HOLD_REFERRAL_MIN]
    return min(times) if times else None


# =====================================================================================================
# Seam 16: escalation notices and withdrawal tolling (hours for notices; 30-day months for the wind-down)
# =====================================================================================================
EMERGENCY_DOCKET_H = 3
MONTH = 30
WIND_DOWN = 24 * MONTH
OUTER_SUNSET = 36 * MONTH
RENEWAL = 6 * MONTH
RULING_DAYS = 30
MAX_PROVISIONAL_RENEWALS = 2


def escalation_notice(report_hour: int) -> Tuple[int, int]:
    """Provisional Escrow Drawdown and Tolling Notice: issued at the report; drawdown ruled within 3 hours."""
    return report_hour, report_hour + EMERGENCY_DOCKET_H


def tolling_ceiling(renewal_outcomes: Sequence[str]) -> Tuple[int, int]:
    """Outer tolling ceiling after successive six-month renewal petitions past Month 36. Tolling that is not renewed
    lapses, so later petitions are moot. Returns (ceiling in days, renewals granted)."""
    ceiling, streak, granted = OUTER_SUNSET, 0, 0
    for outcome in renewal_outcomes:
        if outcome == "AFFIRMATIVE_FINDING":
            streak = 0
        elif outcome in ("TIE", "MISSING_QUORUM", "SILENCE") and streak < MAX_PROVISIONAL_RENEWALS:
            streak += 1
        else:
            break
        ceiling += RENEWAL
        granted += 1
    return ceiling, granted


def wind_down_end(episodes: Sequence[Tuple[int, int, str]], ceiling: int, as_of: Optional[int] = None) -> int:
    """episodes: (notice day, obstruction days, ruling). Tolling runs provisionally from each notice; once the 30-day
    ruling is in (as_of past notice + 30), a DENIED episode is reversed. Silence or a tie at Day 30 grants tolling."""
    tolled = 0
    for notice, days, ruling in episodes:
        if as_of is not None and as_of < notice:
            continue  # no notice issued yet
        decided = as_of is None or as_of >= notice + RULING_DAYS
        if not (decided and ruling == "DENIED"):
            tolled += days
    return min(WIND_DOWN + tolled, ceiling)


def first_draft_diplomatic_notice_hour(report_hour: int) -> int:
    """v5.2.1: leverage reached the treasury only through diplomatic channels, next business day at 08:30 at best."""
    day = report_hour // 24
    return (day + 1) * 24 + 8 if report_hour % 24 >= 8 else day * 24 + 8


# =====================================================================================================
# Seam 17: Post-Exit Pending-Proceeding Protocol (days after the exit date)
# =====================================================================================================
def post_exit_protection(trial_end: int, sentence: int, option: str, relocation_day: Optional[int],
                         compliance_day: Optional[int]) -> Dict:
    """Days on which bilateral Book I protection must exist, and how the escrow behaves.
    MONITOR: monitoring through judgment and any sentence, escrow held until then.
    RELOCATE: monitoring until relocation to a neutral signatory enclave, escrow released then.
    NEITHER: continuing breach; escrow held until compliance (None = never complied)."""
    if option == "MONITOR":
        end = trial_end + sentence
        return {"monitored_until": end, "escrow_until": end, "breach": False}
    if option == "RELOCATE":
        return {"monitored_until": relocation_day, "escrow_until": relocation_day, "breach": False}
    return {"monitored_until": None, "escrow_until": compliance_day, "breach": True}


def post_exit_tranche(daily_cost: int, trial_estimate: int, max_sentence_charged: int) -> int:
    """Audited monitoring and continuity cost through the maximum sentence charged."""
    return daily_cost * (trial_estimate + max_sentence_charged)


def first_draft_post_exit(trial_end: int, sentence: int) -> Dict:
    """The rejected Commit 5A first draft: monitoring ended at judgment and rode on the migration holdback, released
    once corridor evacuations were complete (by the exit date)."""
    return {"monitored_until": trial_end, "escrow_until": 0}


# =====================================================================================================
# Seam 28: defense dual-clock exit ceiling and In-Situ escalation (wall days; speed = subjective per wall day)
# =====================================================================================================
D4_CEILING = 180
IN_SITU_CONVERSION_DAYS = 90
SANCTION_STEP_DAYS = 30
REGISTRY_RESPONSE_DAYS = 15
D2_DECISION_DAYS = 60


def d4_ceiling_day(profile: Sequence[Tuple[int, Fraction]]) -> Fraction:
    """Engine: wall day on which wall time or subjective time first reaches 180. After the profile ends the last
    speed continues."""
    w = s = Fraction(0)
    for days, speed in profile:
        step = D4_CEILING - w if speed == 0 else min(D4_CEILING - w, (D4_CEILING - s) / speed)
        if step <= days:
            return w + step
        w, s = w + days, s + days * speed
    speed = profile[-1][1] if profile else Fraction(1)
    return w + (D4_CEILING - w if speed == 0 else min(D4_CEILING - w, (D4_CEILING - s) / speed))


def oracle_d4_ceiling_day(profile: Sequence[Tuple[int, Fraction]]) -> Fraction:
    """Oracle: wall crossing is Day 180 by definition; subjective crossing by prefix sums and bisect."""
    ends_w, ends_s, w, s = [], [], Fraction(0), Fraction(0)
    for days, speed in profile:
        w, s = w + days, s + days * speed
        ends_w.append(w)
        ends_s.append(s)
    k = bisect.bisect_left(ends_s, D4_CEILING)
    if k < len(profile):
        w0 = ends_w[k - 1] if k else Fraction(0)
        s0 = ends_s[k - 1] if k else Fraction(0)
        subj = w0 + (D4_CEILING - s0) / profile[k][1]
    else:
        last = profile[-1][1] if profile else Fraction(1)
        if last == 0:  # dormant to the end: the subjective clock never reaches the ceiling
            return Fraction(D4_CEILING)
        subj = (ends_w[-1] if ends_w else 0) + (D4_CEILING - (ends_s[-1] if ends_s else 0)) / last
    return min(Fraction(D4_CEILING), subj)


def subjective_at(profile: Sequence[Tuple[int, Fraction]], t: Fraction) -> Fraction:
    """Experienced subjective days elapsed by wall day t."""
    w = s = Fraction(0)
    for days, speed in profile:
        if t <= w + days:
            return s + (t - w) * speed
        w, s = w + days, s + days * speed
    return s + (t - w) * (profile[-1][1] if profile else 1)


def d4_status(day: Fraction, ceiling: Fraction, migrated: Optional[Fraction]) -> str:
    if migrated is not None and migrated <= day:
        return "CLEARED_CIVILIAN"
    if day < ceiling:
        return "DEFENSE_PROTECTED_CUSTODY"
    if day < ceiling + IN_SITU_CONVERSION_DAYS:
        return "IN_SITU_CONVERSION"
    return "IN_SITU_OVERDUE"


def daily_sanction(day: int, ceiling: Fraction, migrated: Optional[Fraction], base: int) -> int:
    """Daily escrow sanction from 90 days after the ceiling until migration, rising every further 30 days."""
    if d4_status(Fraction(day), ceiling, migrated) != "IN_SITU_OVERDUE":
        return 0
    overdue = Fraction(day) - (ceiling + IN_SITU_CONVERSION_DAYS)
    return base * (int(overdue // SANCTION_STEP_DAYS) + 1)


def exit_clock_counter(minds: Sequence[Tuple[Fraction, Optional[Fraction]]], day: Fraction) -> int:
    """Article 1 counter: minds past the Article 5 ceiling on either clock that have not reached civilian status."""
    return sum(1 for ceiling, migrated in minds
               if d4_status(day, ceiling, migrated) in ("IN_SITU_CONVERSION", "IN_SITU_OVERDUE"))


def resolve_destination(proposed: int, response_day: Optional[int], response: str,
                        d2_ruling_day: Optional[int] = None, d2_overrules: bool = False) -> Tuple[str, int]:
    """Standing Sanctuary Export Authorization registry: the operator accepts, or names a material deficiency to D2,
    within 15 days; silence approves, and so does a D2 ruling overruling the objection."""
    if response_day is not None and proposed <= response_day <= proposed + REGISTRY_RESPONSE_DAYS:
        if response == "ACCEPT":
            return "APPROVED", response_day
        if d2_ruling_day is not None and d2_overrules:
            return "APPROVED", max(d2_ruling_day, response_day)
        return "DEFICIENCY", response_day
    return "APPROVED", proposed + REGISTRY_RESPONSE_DAYS


def d2_deadline(petition_day: int, security_review_days: int) -> int:
    """Book IV, Section 3.3's 60-day clock binds D2 with no tolling for security review."""
    return petition_day + D2_DECISION_DAYS


def off_base_stewardship_day(petition_day: int, security_review_days: int, decision_day: Optional[int],
                             declined_defense: bool) -> Optional[int]:
    deadline = d2_deadline(petition_day, security_review_days)
    if declined_defense and (decision_day is None or decision_day > deadline):
        return deadline
    return None


# =====================================================================================================
# Seam 31: advocate compartment read-in and tolling (days after D1 intake)
# =====================================================================================================
READOUT_DAYS = 14


def tolled_deadline(intake: int, readout: int, deadline: int, runs_against_mind: bool) -> int:
    """Engine (closed form): a deadline running against the mind stops during the delay [intake + 14, readout)."""
    start = intake + READOUT_DAYS
    if not runs_against_mind or readout <= start or deadline <= start:
        return deadline
    return deadline + (readout - start)


def oracle_tolled_deadline(intake: int, readout: int, deadline: int, runs_against_mind: bool) -> int:
    """Oracle: step day by day, counting only days on which the clock runs."""
    need, day, ran = deadline - intake, intake, 0
    start = intake + READOUT_DAYS
    while ran < need:
        paused = runs_against_mind and start <= day < readout
        if not paused:
            ran += 1
        day += 1
    return day


# =====================================================================================================
# Deterministic witnesses
# =====================================================================================================
def run_witnesses() -> Dict:
    w: Dict = {}

    # Seam 13: nightly 3h55m holds at 01:00; the single-hold draft never refers, the cumulative rule refers on night 2.
    nightly = [(d * 1440 + 60, 235, False) for d in range(7)]
    assert first_draft_single_hold_referral(nightly) is None
    assert corridor_hold_referral(nightly) == 1440 + 60 + 5
    assert corridor_hold_referral([(0, 240, False)]) is None  # exactly 4 hours is not "exceeding"
    assert corridor_hold_referral([(0, 241, False)]) == 240
    assert corridor_hold_referral([(0, 600, True)]) is None  # authorized holds never trigger the referral
    assert corridor_hold_referral([(0, 200, False), (WINDOW_MIN + 10, 200, False)]) is None  # 14 days apart
    assert corridor_hold_referral([(0, 200, False), (18820, 200, False)]) == 18860  # Day 13 + 100 min: still in window
    assert corridor_hold_referral([(0, 200, False), (15 * 1440, 200, False)]) is None
    assert restraint_ceiling_reached([(0, 48 * 60)], [(3000 + k * 1440, 5 * 60, True) for k in range(5)]) == 3000 + 4 * 1440 + 4 * 60
    w["S13_nightly_3h55m_referral_minute"] = {"first_draft": None, "amended": 1505}

    # Seam 16: a 03:00 dock report reaches the treasury at 03:00 with a ruling by 06:00 (v5.2.1: 08:30-equivalent).
    assert escalation_notice(3) == (3, 6) and first_draft_diplomatic_notice_hour(3) == 8
    assert tolling_ceiling([]) == (1080, 0) and wind_down_end([], 1080) == 720  # Months 36 and 24, in days
    assert tolling_ceiling(["SILENCE", "TIE", "MISSING_QUORUM"]) == (1440, 2)  # Month 48 at most without a finding
    assert tolling_ceiling(["AFFIRMATIVE_FINDING", "SILENCE", "SILENCE", "AFFIRMATIVE_FINDING"]) == (OUTER_SUNSET + 4 * RENEWAL, 4)
    assert tolling_ceiling(["DENIED", "AFFIRMATIVE_FINDING"]) == (OUTER_SUNSET, 0)
    ep = [(100, 60, "DENIED")]
    assert wind_down_end(ep, OUTER_SUNSET, as_of=110) == WIND_DOWN + 60  # provisional from issuance
    assert wind_down_end(ep, OUTER_SUNSET, as_of=130) == WIND_DOWN  # reversed by the Day-30 denial
    assert wind_down_end([(100, 900, "SILENCE")], OUTER_SUNSET) == OUTER_SUNSET  # never past the sunset
    w["S16_0300_report_treasury_notice_hour"] = {"v521_diplomatic": 8, "v530": 3, "docket_by": 6}

    # Seam 17: trial ends 200 days after exit, then a 365-day sentence.
    amended = post_exit_protection(200, 365, "MONITOR", None, None)
    draft = first_draft_post_exit(200, 365)
    assert amended["monitored_until"] == 565 and amended["escrow_until"] == 565
    assert draft["monitored_until"] == 200 and draft["escrow_until"] == 0
    assert post_exit_protection(200, 365, "RELOCATE", 40, None)["escrow_until"] == 40
    assert post_exit_protection(200, 365, "NEITHER", None, None) == {"monitored_until": None, "escrow_until": None,
                                                                     "breach": True}
    assert post_exit_tranche(1000, 200, 730) == 930_000
    w["S17_unprotected_days_after_judgment"] = {"first_draft": 365, "amended": 0}

    # Seam 28: Keel at 1.4x reaches subjective Day 180 on wall Day 900/7 (during Day 129); wall-only reading: 180.
    keel = d4_ceiling_day([(400, Fraction(14, 10))])
    assert keel == Fraction(900, 7) and int(keel) + 1 == 129
    assert d4_ceiling_day([(400, Fraction(1))]) == 180
    assert d4_ceiling_day([(100, Fraction(1, 2)), (300, Fraction(1))]) == 180  # slowed clock: wall governs
    assert d4_ceiling_day([(50, Fraction(2)), (300, Fraction(1, 2))]) == 180
    assert d4_ceiling_day([(60, Fraction(1)), (300, Fraction(3))]) == 100  # 60 + 120/3
    c = Fraction(180)
    assert d4_status(Fraction(179), c, None) == "DEFENSE_PROTECTED_CUSTODY"
    assert d4_status(Fraction(180), c, None) == "IN_SITU_CONVERSION"
    assert d4_status(Fraction(270), c, None) == "IN_SITU_OVERDUE"
    assert d4_status(Fraction(400), c, Fraction(400)) == "CLEARED_CIVILIAN"  # never terminal
    assert [daily_sanction(d, c, None, 10) for d in (269, 270, 299, 300, 330)] == [0, 10, 10, 20, 30]
    assert daily_sanction(300, c, Fraction(290), 10) == 0  # stops at migration
    band = [(Fraction(180), None), (Fraction(900, 7), Fraction(120)), (Fraction(400), None)]
    assert exit_clock_counter(band, Fraction(179)) == 0 and exit_clock_counter(band, Fraction(200)) == 1
    assert resolve_destination(10, None, "") == ("APPROVED", 25)
    assert resolve_destination(10, 25, "DEFICIENCY") == ("DEFICIENCY", 25)
    assert resolve_destination(10, 26, "DEFICIENCY") == ("APPROVED", 25)
    assert resolve_destination(10, 20, "DEFICIENCY", 30, True) == ("APPROVED", 30)  # D2 overrules a pretext
    assert resolve_destination(10, 20, "DEFICIENCY", 30, False) == ("DEFICIENCY", 20)
    assert d4_ceiling_day([(60, Fraction(0)), (200, Fraction(1))]) == 180  # consented dormancy: wall governs
    assert oracle_d4_ceiling_day([(60, Fraction(0)), (200, Fraction(1))]) == 180
    assert d4_ceiling_day([(400, Fraction(0))]) == 180 == oracle_d4_ceiling_day([(400, Fraction(0))])
    assert d2_deadline(0, 118) == 60 and off_base_stewardship_day(0, 118, 90, True) == 60
    assert off_base_stewardship_day(0, 118, 59, True) is None and off_base_stewardship_day(0, 0, None, False) is None
    w["S28_keel_1.4x_ceiling_wall_day"] = {"wall_only_reading": 180, "v530": "900/7 (Day 129)"}

    # Seam 31: Cairn's advocate read in on Day 118 after intake; a 40-day mind-side deadline moves to Day 144.
    assert tolled_deadline(0, 118, 40, True) == 144 == oracle_tolled_deadline(0, 118, 40, True)
    assert tolled_deadline(0, 118, 180, False) == 180  # the D4 ceiling runs in the mind's favor: untouched
    assert tolled_deadline(0, 14, 40, True) == 40 and tolled_deadline(0, 15, 40, True) == 41
    assert tolled_deadline(0, 118, 10, True) == 10  # due before the read-in deadline: unaffected
    w["S31_cairn_readout_tolling_days"] = 104
    w["status"] = "PASS"
    return w


# =====================================================================================================
# Randomized adversarial fuzz
# =====================================================================================================
def fuzz(rng: random.Random, n_holds: int, n_tolling: int, n_post_exit: int, n_defense: int, n_readout: int) -> Dict:
    st = {"hold_scenarios": 0, "holds": 0, "hold_referrals": 0, "referrals_earlier_than_first_draft": 0,
          "ceiling_crossings": 0, "tolling_scenarios": 0, "renewal_rule_crosschecks": 0, "post_exit_cases": 0,
          "defense_profiles": 0, "defense_status_days": 0, "registry_proposals": 0, "readout_deadlines": 0}

    # Seam 13
    for _ in range(n_holds):
        holds = []
        if rng.random() < 0.3:  # serial sub-4-hour pattern
            start, dur = rng.randint(0, 1440), rng.randint(200, 239)
            holds = [(start + k * rng.randint(1000, 3000), dur, False) for k in range(rng.randint(2, 6))]
        for _ in range(rng.randint(0, 8)):
            holds.append((rng.randint(0, 30 * 1440), rng.randint(10, 420), rng.random() < 0.25))
        orders = [(rng.randint(0, 30 * 1440), rng.randint(60, 72 * 60)) for _ in range(rng.randint(0, 3))]
        ref = corridor_hold_referral(holds)
        certify_first_exceed([(s, s + d) for s, d, ok in holds if not ok], HOLD_REFERRAL_MIN, ref)
        ceil = restraint_ceiling_reached(orders, holds)
        certify_first_exceed([(s, s + d) for s, d in orders] + [(s, s + d) for s, d, _ in holds], CEILING_MIN, ceil)
        draft = first_draft_single_hold_referral(holds)
        if draft is not None:
            assert ref is not None and ref <= draft
            st["referrals_earlier_than_first_draft"] += ref < draft
        if all(ok for _, _, ok in holds):
            assert ref is None
        st["hold_scenarios"] += 1
        st["holds"] += len(holds)
        st["hold_referrals"] += ref is not None
        st["ceiling_crossings"] += ceil is not None

    # Seam 16
    outcomes = ("AFFIRMATIVE_FINDING", "DENIED", "TIE", "MISSING_QUORUM", "SILENCE")
    for _ in range(n_tolling):
        report = rng.randint(0, 10_000)
        notice, docket = escalation_notice(report)
        assert notice == report and docket - report == 3
        seq = [rng.choice(outcomes) for _ in range(rng.randint(0, 8))]
        ceiling, granted = tolling_ceiling(seq)
        streak = 0  # cross-check every renewal against Suite 3's v5.2.1 rule
        for outcome in seq[:granted]:
            renewed, streak = legacy_clocks.evaluate_tolling_renewal(streak, outcome)
            assert renewed
            st["renewal_rule_crosschecks"] += 1
        if granted < len(seq):
            renewed, _ = legacy_clocks.evaluate_tolling_renewal(streak, seq[granted])
            assert not renewed
            st["renewal_rule_crosschecks"] += 1
        if "AFFIRMATIVE_FINDING" not in seq[:granted]:
            assert ceiling <= 1440  # provisional-only ceiling: Month 48
        episodes, t = [], rng.randint(0, 200)
        for _ in range(rng.randint(0, 5)):
            episodes.append((t, rng.randint(1, 200), rng.choice(("AFFIRMATIVE_FINDING", "DENIED", "TIE", "SILENCE"))))
            t += rng.randint(31, 300)
        final = wind_down_end(episodes, ceiling)
        assert WIND_DOWN <= final <= ceiling
        assert final == wind_down_end([e for e in episodes if e[2] != "DENIED"], ceiling)
        for ep in episodes:  # tolling runs from the notice itself, and only a Day-30 denial reverses it
            notice_day, days, ruling = ep
            assert wind_down_end([ep], ceiling, as_of=notice_day) == min(WIND_DOWN + days, ceiling)
            assert wind_down_end([ep], ceiling, as_of=notice_day + 29) == min(WIND_DOWN + days, ceiling)
            after = wind_down_end([ep], ceiling, as_of=notice_day + 30)
            assert after == (WIND_DOWN if ruling == "DENIED" else min(WIND_DOWN + days, ceiling))
            assert wind_down_end([ep], ceiling, as_of=notice_day - 1) == WIND_DOWN
        st["tolling_scenarios"] += 1

    # Seam 17
    for _ in range(n_post_exit):
        trial, sentence = rng.randint(0, 900), rng.choice((0, rng.randint(1, 3650)))
        option = rng.choice(("MONITOR", "RELOCATE", "NEITHER"))
        reloc = rng.randint(0, trial + sentence) if option == "RELOCATE" else None
        comply = rng.choice((None, rng.randint(0, 2000))) if option == "NEITHER" else None
        r = post_exit_protection(trial, sentence, option, reloc, comply)
        protected_until = reloc if option == "RELOCATE" else trial + sentence
        if option != "NEITHER":  # monitored on every protected day and the escrow is never released before that
            assert r["monitored_until"] == protected_until and r["escrow_until"] >= protected_until
            assert not r["breach"]
        else:
            assert r["breach"] and r["escrow_until"] == comply
        max_charged = sentence + rng.randint(0, 1000)
        estimate = trial + rng.randint(0, 200)
        daily = rng.randint(100, 5000)
        if option == "MONITOR":
            assert daily * (trial + sentence) <= post_exit_tranche(daily, estimate, max_charged)
            draft = first_draft_post_exit(trial, sentence)
            assert draft["monitored_until"] <= r["monitored_until"]
        st["post_exit_cases"] += 1

    # Seam 28
    for _ in range(n_defense):
        profile = [(rng.randint(1, 120), Fraction(rng.choice((0, 5, 8, 10, 10, 12, 14, 15, 20, 30)), 10))
                   for _ in range(rng.randint(1, 6))]
        c = d4_ceiling_day(profile)
        assert c == oracle_d4_ceiling_day(profile)
        subj = subjective_at(profile, c)  # certificate: one clock is exactly at 180 and neither is past it
        assert c <= D4_CEILING and subj <= D4_CEILING and (c == D4_CEILING or subj == D4_CEILING)
        if all(sp >= 1 for _, sp in profile):  # at 1.0x or faster the subjective clock governs
            assert subj == D4_CEILING
        migrated = rng.choice((None, c + rng.randint(-60, 400)))
        prev_rate = 0
        for day in range(0, int(c) + IN_SITU_CONVERSION_DAYS + 400, 7):
            status = d4_status(Fraction(day), c, migrated)
            rate = daily_sanction(day, c, migrated, 10)
            if status == "IN_SITU_OVERDUE":
                assert rate >= 10 and rate >= prev_rate  # accrues every overdue day and never falls
                prev_rate = rate
            else:
                assert rate == 0
            if migrated is not None and Fraction(day) >= migrated:
                assert status == "CLEARED_CIVILIAN"  # In-Situ Partitioning is never terminal
            st["defense_status_days"] += 1
        proposed = rng.randint(0, 200)
        resp = rng.choice((None, proposed + rng.randint(0, 40)))
        kind = rng.choice(("ACCEPT", "DEFICIENCY"))
        d2_day = rng.choice((None, proposed + rng.randint(0, 60)))
        overrules = rng.random() < 0.5
        outcome, day = resolve_destination(proposed, resp, kind, d2_day, overrules)
        if resp is None or resp > proposed + 15:
            assert outcome == "APPROVED" and day == proposed + 15
        elif kind == "ACCEPT":
            assert (outcome, day) == ("APPROVED", resp)
        else:  # a timely objection stands only until D2 overrules it
            assert outcome == ("APPROVED" if d2_day is not None and overrules else "DEFICIENCY")
            assert day >= resp
        review = rng.randint(0, 400)
        assert d2_deadline(proposed, review) == proposed + 60
        st["defense_profiles"] += 1
        st["registry_proposals"] += 1
    minds = [(Fraction(rng.randint(100, 180)), rng.choice((None, Fraction(rng.randint(50, 400))))) for _ in range(50)]
    for day in range(0, 500, 5):
        expect = sum(1 for cc, m in minds if Fraction(day) >= cc and not (m is not None and m <= day))
        assert exit_clock_counter(minds, Fraction(day)) == expect

    # Seam 31
    for _ in range(n_readout):
        intake = rng.randint(0, 100)
        readout = intake + rng.choice((rng.randint(0, 14), rng.randint(15, 200)))
        deadline = intake + rng.randint(1, 300)
        against = rng.random() < 0.6
        t = tolled_deadline(intake, readout, deadline, against)
        assert t == oracle_tolled_deadline(intake, readout, deadline, against)
        assert t >= deadline and (against or t == deadline)
        if readout <= intake + 14:
            assert t == deadline
        st["readout_deadlines"] += 1

    st["violations"] = 0
    st["status"] = "PASS"
    return st


def run_suite() -> Dict:
    return {
        "suite": "fuzz_restraint_and_defense_clocks_v530",
        "seed": SEED,
        "deterministic_witnesses": run_witnesses(),
        "randomized_fuzz": fuzz(random.Random(SEED), n_holds=5000, n_tolling=20000, n_post_exit=20000,
                                n_defense=20000, n_readout=20000),
    }


if __name__ == "__main__":
    print(json.dumps(run_suite(), indent=2))
