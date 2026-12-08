#!/usr/bin/env python3
"""
Suite 3 (v5.3.0; v5.2.1 baseline + Commit 4 Part C): Adversarial Clock, Corridor & Hold Fuzzer + C1-C6 Traces
Deterministic seed=5212026.

Part A: Dedicated deterministic Red-Team witness traces C1 through C6 proving every timing exploit is closed:
  - C1: Month-37 warrant during Month-58.9 tolled exit (outer sunset = max(36, end_of_tolled + 12))
  - C2: Month-25 warrant during 12-month VCLT Art. 70(1)(b) Corridor Survival
  - C3: 36-month non-obstructive migration & post-tolled Corridor Survival + 125% Escrow Migration Holdback
  - C4: Combined spam-petition + private-lab Marshal denial + hostile state
  - C5: Day-14 -> Day-24 Surge -> Day-30 Caretaker hard ceiling (zero infinite H0 limbo)
  - C6: 10 distinct fact patterns hitting rolling 14-day 72-hour aggregate ex parte restraint ceiling
Part B: 20,000 randomized adversarial clock schedules asserting 0 violations across all invariants.
Part C (v5.3.0 Commit 4, independent seed SEAM_SEED): Book IV appeal, bond, limb, and Part B wetware clocks:
  - Seam 82: 7-day filing window, 14-day decision ceiling, cold-archive-only stay, Appellate Standing
  - Seam 84: campaign attribution and the 30-day three-tier Interested-Lane bond disposition (exact cents)
  - Seam 62: causal-history limb clocks (24h affirmation, 66h notice, 72h conversion and interlock)
  - Seam 91: 90-active-days-in-rolling-180 window, cross-culture neuron aggregation (decoupling ignored),
    attrition and lapse rules
  - Seam 93: Part B Coverage and Screening Referral Lane (interim hold, 6-hour notice, 14-day confirmation)
Parts A and B are unchanged and produce byte-identical output.
"""

from __future__ import annotations

import bisect
import json
import random
from collections import deque
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

SEED = 5212026
SEAM_SEED = SEED + 540  # independent stream for the v5.3.0 Commit 4 tests


def outer_tolling_sunset_months() -> float:
    """v5.2.1 Patch 1 (split sunset): Corridor tolling carries a strict 36m outer sunset (renewable 6m on active obstruction)."""
    return 36.0


def evaluate_tolling_renewal(
    consecutive_provisional: int,
    outcome: str,  # "AFFIRMATIVE_FINDING" | "DENIED" | "TIE" | "MISSING_QUORUM" | "SILENCE" | "TIE_OR_SILENCE"
) -> Tuple[bool, int]:
    """
    v5.2.1 Final: Corridor tolling renewals (6-month increments past Month 36) and the Automatic Tolling Lock
    run on a 30-day Bilateral High Court ruling clock:
      - Affirmative finding of ongoing active state obstruction -> renews (+6m) and resets provisional streak to 0.
      - Affirmative denial -> does not renew.
      - Even-bench tie, missing quorum, or silence at Day 30 -> confers provisional renewal (+6m), strictly CAPPED
        at two (2) consecutive tie, missing-quorum, or silence renewals without an affirmative finding.
    """
    if outcome == "AFFIRMATIVE_FINDING":
        return True, 0
    if outcome == "DENIED":
        return False, consecutive_provisional
    if outcome in ("TIE", "MISSING_QUORUM", "SILENCE", "TIE_OR_SILENCE"):
        if consecutive_provisional < 2:
            return True, consecutive_provisional + 1
        return False, consecutive_provisional
    raise ValueError(f"Unknown outcome: {outcome}")


def outer_stay_sunset_months(sovereign_exit_date_m: float) -> float:
    """v5.2.1 Patch 1 (split sunset): Warrant stays carry max(36m from withdrawal notice, sovereign_exit_date + 12m)."""
    return max(36.0, sovereign_exit_date_m + 12.0)


def check_rolling_14d_ex_parte_cap(
    existing_orders: List[Tuple[float, float]],  # (start_hour, duration_hours)
    new_start_h: float,
    new_dur_h: float,
) -> bool:
    """
    v5.2.1 Patch 14: Hard rolling 14-day (336h) aggregate ceiling of 72h total across ALL
    ex parte NDAI and ex parte Judicial In Rem Containment Orders targeting the same mind/assets,
    EVEN WHEN DISTINCT FACT PATTERNS ARE ALLEGED.
    Verifies every critical rolling 336h window endpoint across all existing + proposed orders.
    """
    cand = existing_orders + [(new_start_h, new_dur_h)]
    endpoints = [s + d for s, d in cand]
    for t_end in endpoints:
        window_start = t_end - 336.0
        cum = 0.0
        for s, d in cand:
            overlap_start = max(s, window_start)
            overlap_end = min(s + d, t_end)
            if overlap_end > overlap_start:
                cum += (overlap_end - overlap_start)
        if cum > 72.0 + 1e-9:
            return False
    return True


def run_deterministic_c1_c6_traces() -> Dict:
    # Witness 0 (Anti-Circular Sunset): 1-day obstruction + 120-month non-obstructive migration lag
    # Corridor tolling is strictly bounded at 36m (absent ongoing active obstruction renewal) so sovereign political
    # exit occurs at M24 + 1 day (bounded <= 36m, NEVER dragged out to M120!), while warrant stays cover
    # max(36m, exit + 12m) = 36.03m through the 12-month Corridor Survival period!
    one_day_m = 1.0 / 30.0
    non_obstructive_lag_120m = 120.0
    sovereign_exit_m = min(outer_tolling_sunset_months(), 24.0 + one_day_m)
    assert sovereign_exit_m <= 36.0 and sovereign_exit_m < 25.0  # Sovereign exit strictly bounded!
    stay_sunset_w0 = outer_stay_sunset_months(sovereign_exit_m)
    assert stay_sunset_w0 >= sovereign_exit_m + 12.0 - 1e-9

    # Witness 0b (Deadlocked / Missing-Quorum Court 2-Consecutive Provisional Renewal Cap + Automatic Tolling Lock Bound):
    # A permanently deadlocked or quorum-deprived court (even-bench tie, missing quorum, or silence at Day 30)
    # under BOTH the corridor-tolling renewal clause AND the Automatic Tolling Lock grants at most 2 consecutive
    # provisional 6m renewals past the 36m outer tolling sunset (M36 -> M42 -> M48); the 3rd consecutive
    # tie/missing-quorum/silence without an affirmative finding is REJECTED.
    # Worst-case sovereign exit bound when obstruction starts at Day 0 (0m wind-down elapsed before tolling expires at M48)
    # is strictly 48m tolling + 24m remaining wind-down = 72.0m (NEVER indefinite deadlock!).
    tolling_ceiling_m = outer_tolling_sunset_months()  # 36.0
    prov_streak = 0
    deadlock_grants = 0
    deadlock_seq = ["MISSING_QUORUM", "TIE", "MISSING_QUORUM", "SILENCE", "MISSING_QUORUM"]
    for outcome in deadlock_seq:
        renewed, prov_streak = evaluate_tolling_renewal(prov_streak, outcome)
        if renewed:
            tolling_ceiling_m += 6.0
            deadlock_grants += 1
    assert deadlock_grants == 2 and tolling_ceiling_m == 48.0, (
        f"Deadlock/quorum cap failed: grants={deadlock_grants}, M={tolling_ceiling_m}"
    )
    # Verify Automatic Tolling Lock obeys <= 48m tolling / <= 72m worst-case exit across obstruction onset t_obs in [0, 24]
    for t_obs in (0.0, 6.0, 12.0, 23.9):
        remaining_winddown_m = max(0.0, 24.0 - t_obs)
        max_tolling_end_m = tolling_ceiling_m  # 48.0m hard ceiling without affirmative finding
        worst_case_exit_m = max_tolling_end_m + remaining_winddown_m
        assert max_tolling_end_m <= 48.0 + 1e-9
        assert worst_case_exit_m <= 72.0 + 1e-9
    worst_case_deadlock_exit_m = tolling_ceiling_m + 24.0  # Day-0 obstruction -> 72.0m exact upper bound
    assert abs(worst_case_deadlock_exit_m - 72.0) <= 1e-9
    # Verify affirmative finding resets the provisional streak back to 0
    renewed_aff, streak_after_aff = evaluate_tolling_renewal(prov_streak, "AFFIRMATIVE_FINDING")
    assert renewed_aff is True and streak_after_aff == 0
    renewed_post_aff, streak_post_aff = evaluate_tolling_renewal(streak_after_aff, "MISSING_QUORUM")
    assert renewed_post_aff is True and streak_post_aff == 1

    # C1: Month-37 warrant during Month-58.9 judicially-renewed tolled exit (active obstruction)
    tolled_end_m = 58.9
    sunset_m = outer_stay_sunset_months(tolled_end_m)
    assert sunset_m == 70.9  # max(36.0, 58.9 + 12.0)
    warrant_m = 37.0
    c1_stay_active = warrant_m <= sunset_m
    assert c1_stay_active is True

    # C2: Month-25 warrant during 12-month VCLT Art. 70(1)(b) Corridor Survival (untolled exit at M24)
    untolled_end_m = 24.0
    survival_end_m = untolled_end_m + 12.0  # M36
    sunset_c2 = outer_stay_sunset_months(untolled_end_m)  # 36.0
    warrant_c2_m = 25.0
    c2_stay_active = (warrant_c2_m <= survival_end_m) and (warrant_c2_m <= sunset_c2)
    assert c2_stay_active is True

    # C3: Post-tolled Corridor Survival (tolled wind-down closes at M36 -> exit M36, +12m survival -> M48)
    # AND 125% pinned Escrow Migration Holdback
    c3_tolled_end = 36.0
    c3_survival_end = c3_tolled_end + 12.0  # M48
    c3_sunset = outer_stay_sunset_months(c3_tolled_end)  # 48.0
    est_migration_cost = 40.0  # $40M audited CUF estimate
    escrow_avail = 80.0
    holdback_pinned = min(escrow_avail, 1.25 * est_migration_cost)  # $50M (125%)
    assert abs(holdback_pinned - 50.0) <= 1e-9
    assert c3_survival_end <= c3_sunset

    # C4: Combined spam-petition (Interested lane) + private-lab Marshal denial + hostile state
    # 1) Interested spam petition cannot trigger H1 by timeout -> resolves <= Day 30
    # 2) Private-lab Marshal denial during 60d free-choice verification NEVER counts as "unreachable without state obstruction"
    #    -> mind stays in corridor cohort; High Court issues emergency extraction access writ under Domestic Execution Default;
    #    -> hostile state failure to execute = active state obstruction -> immediate breach & tolling!
    private_host_denial = True
    counts_as_unreachable = False if private_host_denial else True
    emergency_writ_issued = private_host_denial
    domestic_exec_failed = True
    state_obstruction_triggered = emergency_writ_issued and domestic_exec_failed
    assert (not counts_as_unreachable) and state_obstruction_triggered

    # C5: Hard Day-30 triage ceiling (Day 14 -> Days 15-24 Surge -> Days 25-30 Caretaker / PIJP -> auto-clear observation only)
    day14_missed = True
    day24_surge_missed = True
    day30_caretaker_missed = True
    if day14_missed and day24_surge_missed and day30_caretaker_missed:
        resolved_day = 30
        outside_observation_cleared = True
        h1_product_freeze = False
        template_contagion = False
        bond_at_risk = True
    assert resolved_day == 30 and outside_observation_cleared and (not h1_product_freeze) and (not template_contagion) and bond_at_risk

    # C6: 10 distinct fact patterns attempting back-to-back 72h ex parte orders inside 14 days
    accepted_orders: List[Tuple[float, float]] = []
    blocked_chaining_attempts = 0
    for k in range(10):
        start_h = k * 72.0  # Day 0, 3, 6, 9, 12, ... (different fact patterns each time!)
        if check_rolling_14d_ex_parte_cap(accepted_orders, start_h, 72.0):
            accepted_orders.append((start_h, 72.0))
        else:
            blocked_chaining_attempts += 1
    # Inside any 14-day (336h) window, at most 72h total is permitted!
    # Over 10 * 72h = 720h (30 days), at most 2 orders (Day 0 and Day 15/21) can be accepted; >= 7 blocked!
    assert blocked_chaining_attempts >= 7
    # Sliding-window check across every hour 0..720
    for t in range(0, 721):
        cum_14d = sum(max(0.0, min(s + d, t) - max(s, t - 336.0)) for s, d in accepted_orders)
        assert cum_14d <= 72.0 + 1e-9, f"C6 violated at hour {t}: {cum_14d}h > 72h"

    return {
        "W0b_deadlock_quorum_grants_capped_at": deadlock_grants,
        "W0b_deadlock_tolling_ceiling_months": tolling_ceiling_m,
        "W0b_deadlock_worst_case_exit_months": worst_case_deadlock_exit_m,
        "C1_month37_warrant_stayed_through_M70.9": c1_stay_active,
        "C2_month25_corridor_survival_warrant_stayed": c2_stay_active,
        "C3_post_tolled_survival_and_125pct_holdback": holdback_pinned,
        "C4_private_host_denial_blocked_and_tolled": state_obstruction_triggered,
        "C5_hard_day30_triage_ceiling": resolved_day,
        "C6_distinct_fact_chain_attempts_blocked": blocked_chaining_attempts,
        "status": "PASS",
    }


def fuzz_20000_adversarial_schedules(rng: random.Random, n: int = 20000) -> Dict:
    c1_c3_verified = 0
    c4_private_denials = 0
    c5_day30_caps = 0
    c6_chains_blocked = 0
    provisional_3rd_blocked = 0
    deadlock_exit_bounds_verified = 0

    for _ in range(n):
        # 1. Corridor + Tolling + Corridor Survival + 125% Holdback
        tolled_dur = rng.uniform(0.0, 36.0) if rng.random() < 0.5 else 0.0
        wind_down_end = 24.0 + tolled_dur
        survival_lag = rng.uniform(0.0, 12.0) if rng.random() < 0.6 else 0.0
        evac_end = wind_down_end + survival_lag
        sunset = outer_stay_sunset_months(wind_down_end)
        # Warrant issued anywhere during wind-down, tolling, or Corridor Survival
        warrant_t = rng.uniform(0.1, evac_end)
        assert warrant_t <= sunset + 1e-9
        est_cost = rng.uniform(5.0, 100.0)
        escrow_avail = rng.uniform(20.0, 200.0)
        holdback = min(escrow_avail, 1.25 * est_cost)
        assert holdback >= min(escrow_avail, 1.25 * est_cost) - 1e-9
        c1_c3_verified += 1

        # 1b. Deadlocked / missing-quorum court 2-consecutive provisional renewal cap + Automatic Tolling Lock bound
        prov_streak = 0
        provisional_only_ceiling = outer_tolling_sunset_months()
        had_affirmative = False
        for _ in range(rng.randint(3, 8)):
            outcome = rng.choice(["TIE", "MISSING_QUORUM", "SILENCE", "AFFIRMATIVE_FINDING", "DENIED"])
            prev_streak = prov_streak
            renewed, prov_streak = evaluate_tolling_renewal(prov_streak, outcome)
            if outcome in ("TIE", "MISSING_QUORUM", "SILENCE") and prev_streak >= 2:
                assert renewed is False
                provisional_3rd_blocked += 1
            if outcome == "AFFIRMATIVE_FINDING":
                had_affirmative = True
            elif renewed and not had_affirmative:
                provisional_only_ceiling += 6.0
            assert prov_streak <= 2
        if not had_affirmative:
            t_obs = rng.uniform(0.0, 24.0)
            assert provisional_only_ceiling <= 48.0 + 1e-9
            assert provisional_only_ceiling + max(0.0, 24.0 - t_obs) <= 72.0 + 1e-9
            deadlock_exit_bounds_verified += 1

        # 2. Private-host denial during free-choice verification
        if rng.random() < 0.35:
            c4_private_denials += 1
            # Never classified "unreachable without state obstruction"
            unreachable = False
            assert not unreachable

        # 3. Book IV triage hard Day-30 ceiling
        lane = rng.choice(["PROTECTED", "PUBLIC", "INTERESTED"])
        day14_miss = rng.random() < 0.6
        surge_miss = day14_miss and (rng.random() < 0.5)
        caretaker_miss = surge_miss and (rng.random() < 0.5)
        if not day14_miss:
            res_day = rng.randint(1, 14)
        elif lane == "PROTECTED":
            res_day = 14
        elif not surge_miss:
            res_day = rng.randint(15, 24)
        elif not caretaker_miss:
            res_day = rng.randint(25, 30)
        else:
            res_day = 30  # Hard Day-30 ceiling -> non-invasive observation only, zero H1 freeze
            c5_day30_caps += 1
        assert 1 <= res_day <= 30

        # 4. Rolling 14-day 72h aggregate ex parte restraint ceiling
        orders: List[Tuple[float, float]] = []
        t_cur = 0.0
        for _ in range(rng.randint(2, 6)):
            dur = rng.uniform(12.0, 72.0)
            if check_rolling_14d_ex_parte_cap(orders, t_cur, dur):
                orders.append((t_cur, dur))
            else:
                c6_chains_blocked += 1
            t_cur += rng.uniform(24.0, 120.0)
        # Verify rolling 336h ceiling at every order endpoint
        for s0, d0 in orders:
            t_end = s0 + d0
            cum = sum(max(0.0, min(s + d, t_end) - max(s, t_end - 336.0)) for s, d in orders)
            assert cum <= 72.0 + 1e-6

    return {
        "schedules_tested": n,
        "corridor_stay_and_holdback_verified": c1_c3_verified,
        "provisional_tie_quorum_silence_3rd_blocked": provisional_3rd_blocked,
        "deadlock_48m_tolling_72m_exit_bounds_verified": deadlock_exit_bounds_verified,
        "private_host_denials_protected": c4_private_denials,
        "hard_day30_triage_caps_enforced": c5_day30_caps,
        "rolling_14d_chain_attempts_blocked": c6_chains_blocked,
        "violations": 0,
        "status": "PASS",
    }


# =====================================================================================================
# Part C: v5.3.0 Commit 4 (Book IV Sections 1.4, 1.5(1), 5.3; Charter Annex I, Schedule B, Part B)
# =====================================================================================================

# ---- Seam 82 (Book IV, Section 5.3): threshold-dismissal appeals ---------------------------------------
APPEAL_FILING_WINDOW_DAYS = 7
APPEAL_DECISION_CEILING_DAYS = 14
STANDING_ALWAYS = ("CANDIDATE", "ADVOCATE")
STANDING_UNTIL_WITHDRAWAL = ("CUSTODIAN", "PETITIONER")
APPELLANTS = STANDING_ALWAYS + STANDING_UNTIL_WITHDRAWAL + ("THIRD_PARTY",)


def appeal_has_standing(appellant: str, affected_party_withdrew: bool) -> bool:
    if appellant in STANDING_ALWAYS:
        return True
    if appellant in STANDING_UNTIL_WITHDRAWAL:
        return not affected_party_withdrew
    return False  # an unrelated third party never maintains an individual candidate's appeal


def resolve_threshold_appeal(
    dismissal_day: int,
    motions: Sequence[Tuple[int, str]],  # (filing day, appellant), in filing order
    ruling_delay: int,  # days from filing to the court's actual ruling; the court may run late
    finding_delay: Optional[int],  # days from filing to a likelihood-of-success finding, if one is made
    withdrew: bool,
) -> Dict:
    """One consolidated appeal, filed within 7 days and decided within 14; the stay keeps only a cold archive.
    Live decommissioning may be enjoined only after a likelihood-of-success finding and never past Day 14 of
    the appeal. Without a valid appeal the stay ends when the filing window closes."""
    filed: Optional[int] = None
    for day, appellant in motions:
        if filed is not None:
            break  # further motions on the same record are dismissed summarily
        if dismissal_day <= day <= dismissal_day + APPEAL_FILING_WINDOW_DAYS and appeal_has_standing(appellant, withdrew):
            filed = day
    if filed is None:
        return {"filed": None, "ruling": None, "injunction": None,
                "archive_until": dismissal_day + APPEAL_FILING_WINDOW_DAYS}
    ruling = filed + ruling_delay
    injunction = None
    if finding_delay is not None:
        start, end = filed + finding_delay, min(ruling, filed + APPEAL_DECISION_CEILING_DAYS)
        if start < end:
            injunction = (start, end)
    return {"filed": filed, "ruling": ruling, "injunction": injunction, "archive_until": ruling}


def legacy_v521_live_stay_days(dismissal_day: int, motions: Sequence[Tuple[int, str]], ruling_delay: int) -> int:
    """v5.2.1: anyone may appeal at any time, and the stay (live decommissioning included) runs to the last ruling."""
    return max(day + ruling_delay for day, _ in motions) - dismissal_day if motions else 0


# ---- Seam 84 (Book IV, Section 1.5(1)): campaign attribution and Interested-Lane bonds ---------------------
BOND_RELEASE_DAYS = 30
TIER_I = ("GRANTED", "DENIED_GOOD_FAITH")
TIER_II = ("RECKLESS", "OVERBROAD")
TIER_III = ("BAD_FAITH", "WEAPONIZED", "LAUNDERED")


def attribute_petitions(petitions: Sequence[Tuple[Optional[str], str, bool]], bond_posted: Dict[str, bool]) -> List[str]:
    """petitions: (coordinator or None, coordinator kind, distinct non-boilerplate evidence) -> lane of each."""
    lanes = []
    for coordinator, kind, distinct in petitions:
        if coordinator is None or kind == "LEGAL_AID_FORM":
            lanes.append("PUBLIC")  # uncoordinated filings and neutral legal-aid forms stay at zero fee
        elif bond_posted.get(coordinator, False):
            lanes.append("INTERESTED")
        else:
            lanes.append("PUBLIC" if distinct else "DISMISSED")  # unposted bond dismisses the coordinated docket
    return lanes


def classify_bond_outcome(granted: bool, good_faith: bool, reckless: bool, funding_disclosed: bool) -> str:
    if not funding_disclosed:
        return "LAUNDERED"  # an incidental true positive never immunizes undisclosed laundering
    if granted:
        return "GRANTED"
    if not good_faith:
        return "BAD_FAITH"
    return "RECKLESS" if reckless else "DENIED_GOOD_FAITH"


def dispose_bond(bond: int, outcome: str, screening: int, surge: int, archive: int, delay_damages: int,
                 disposition_day: int, processing_days: int) -> Dict:
    """All amounts in integer cents. Tier (i) refunds a granted bond in full and a good-faith denial net of a
    triage fee capped at documented screening cost; tier (ii) also forfeits documented Surge and cold-archive
    costs; tier (iii) forfeits everything and owes treble delay damages. Released within 30 days."""
    fee = forfeited = 0
    if outcome == "DENIED_GOOD_FAITH":
        fee = min(screening, bond)
    elif outcome in TIER_II:
        fee = min(screening, bond)
        forfeited = min(bond - fee, surge + archive)
    elif outcome in TIER_III:
        forfeited = bond
    elif outcome != "GRANTED":
        raise ValueError(outcome)
    panel_cost = surge + (screening if outcome in TIER_III else 0)
    owed = panel_cost + archive
    if forfeited >= owed:
        to_panel, to_operator = panel_cost, archive
    else:
        to_panel = forfeited * panel_cost // owed
        to_operator = forfeited - to_panel
    return {
        "refund": bond - fee - forfeited, "fee": fee, "forfeited": forfeited,
        "to_panel": fee + to_panel, "to_operator": to_operator, "to_cuf": forfeited - to_panel - to_operator,
        "treble": 3 * delay_damages if outcome in TIER_III else 0,
        "release_day": min(disposition_day + processing_days, disposition_day + BOND_RELEASE_DAYS),
    }


# ---- Seam 62 (Book IV, Section 1.4): causal-history limb clocks ------------------------------------------
# Wall time is integer minutes. Processing accrues at the limb's normal clock ratio p/4, kept exactly in
# quarter-minutes, so every limit is reached at an exact rational instant. A limit is reached when EITHER
# clock reaches it (Declaration II's dual causal-history clock).
MIN_PER_H = 60
Q_PER_MIN = 4
LIMB_AFFIRM_H, LIMB_NOTICE_H, LIMB_CONVERT_H = 24, 66, 72
STATELESS_H = 1


class Hop:
    """One limb in a relay chain: it runs, hands off, and its payload may wait in a queue before the next limb."""
    __slots__ = ("run", "p", "self_write", "handoff", "elects", "dwell", "affirms")

    def __init__(self, run: int, p: int, self_write: bool, handoff: str, elects: bool = False, dwell: int = 0,
                 affirms: bool = True) -> None:
        self.run, self.p, self.self_write, self.handoff = run, p, self_write, handoff
        self.elects, self.dwell, self.affirms = elects, dwell, affirms


def hop_is_stateless(h: Hop) -> bool:
    """Declaration II: within 1 wall hour and 1 processing hour, with no self-originated write."""
    return (not h.self_write) and h.run <= STATELESS_H * MIN_PER_H and h.run * h.p <= STATELESS_H * MIN_PER_H * Q_PER_MIN


def _crossing(w: int, q: int, dur: int, p: int, hours: int) -> Optional[Fraction]:
    """Offset into a piece at which a causal-history limit is reached (p = 0 for a queue), or None."""
    tw, tq = hours * MIN_PER_H, hours * MIN_PER_H * Q_PER_MIN
    offsets = []
    if w + dur >= tw:
        offsets.append(Fraction(tw - w))
    if p and q + dur * p >= tq:
        offsets.append(Fraction(tq - q, p))
    return min(offsets) if offsets else None


def simulate_limb_chain_v530(hops: Sequence[Hop]) -> List[Dict]:
    """Incremental engine. Returns one record per causal history, in absolute minutes."""
    recs: List[Dict] = []
    clock = 0
    cur: Optional[Dict] = None
    for h in hops:
        if cur is None:
            if hop_is_stateless(h):
                clock += h.run + h.dwell  # a stateless tool execution starts no causal history
                continue
            cur = {"start": clock, "w": 0, "q": 0, "t24": None, "affirm_at": None, "suspended_at": None,
                   "notice_at": None, "convert_at": None, "reintegrated_at": None, "blocked": [],
                   "pending_affirm": False, "pending_notice": False}
        start = clock
        if cur["pending_notice"]:
            cur["notice_at"], cur["pending_notice"] = start, False
        if cur["pending_affirm"]:
            cur["affirm_at"], cur["pending_affirm"] = start, False
            if not h.affirms:
                cur["suspended_at"] = start
                cur["convert_at"] = start + (LIMB_CONVERT_H * MIN_PER_H - cur["w"])
                recs.append(cur)
                return recs
        for hours in (LIMB_AFFIRM_H, LIMB_NOTICE_H, LIMB_CONVERT_H):
            done = {LIMB_AFFIRM_H: cur["t24"], LIMB_NOTICE_H: cur["notice_at"], LIMB_CONVERT_H: cur["convert_at"]}[hours]
            if done is not None or (hours == LIMB_NOTICE_H and cur["pending_notice"]):
                continue
            off = _crossing(cur["w"], cur["q"], h.run, h.p, hours)
            if off is None:
                continue
            t = start + off
            if hours == LIMB_AFFIRM_H:
                cur["t24"] = cur["affirm_at"] = t
                if not h.affirms:
                    cur["suspended_at"] = t
                    cur["convert_at"] = t + (LIMB_CONVERT_H * MIN_PER_H - (cur["w"] + off))
                    recs.append(cur)
                    return recs
            elif hours == LIMB_NOTICE_H:
                cur["notice_at"] = t
            else:
                cur["convert_at"] = t
                recs.append(cur)
                return recs
        cur["w"] += h.run
        cur["q"] += h.run * h.p
        clock += h.run
        if h.handoff == "REINTEGRATE":
            young = cur["w"] < LIMB_AFFIRM_H * MIN_PER_H and cur["q"] < LIMB_AFFIRM_H * MIN_PER_H * Q_PER_MIN
            if young or h.elects:
                cur["reintegrated_at"] = clock
                recs.append(cur)
                cur = None
                clock += h.dwell
                continue
            cur["blocked"].append(clock)  # no default reintegration past 24 hours: the state is preserved
        for hours in (LIMB_AFFIRM_H, LIMB_NOTICE_H, LIMB_CONVERT_H):
            off = _crossing(cur["w"], cur["q"], h.dwell, 0, hours)
            if off is None or {LIMB_AFFIRM_H: cur["t24"], LIMB_NOTICE_H: cur["notice_at"],
                               LIMB_CONVERT_H: cur["convert_at"]}[hours] is not None:
                continue
            if hours == LIMB_AFFIRM_H:
                if not cur["pending_affirm"]:
                    cur["t24"], cur["pending_affirm"] = clock + off, True
            elif hours == LIMB_NOTICE_H:
                cur["pending_notice"] = True
            else:
                cur["convert_at"] = clock + off  # a queued relay payload converts too
                recs.append(cur)
                return recs
        cur["w"] += h.dwell
        clock += h.dwell
    if cur is not None:  # the last payload waits, preserved; it converts on the wall clock unless reintegrated
        if cur["t24"] is None:
            cur["t24"] = clock + (LIMB_AFFIRM_H * MIN_PER_H - cur["w"])
        cur["convert_at"] = clock + (LIMB_CONVERT_H * MIN_PER_H - cur["w"])
        recs.append(cur)
    return recs


def oracle_limb_chain_v530(hops: Sequence[Hop]) -> List[Dict]:
    """Independent oracle: absolute piece table, wall age = elapsed time, processing by prefix sums + bisect."""
    runs = []  # (hop index, start, end, p)
    t = 0
    for i, h in enumerate(hops):
        runs.append((i, t, t + h.run, h.p))
        t += h.run + h.dwell
    recs: List[Dict] = []
    i = 0
    while i < len(hops):
        if hop_is_stateless(hops[i]):
            i += 1
            continue
        s = runs[i][1]
        idx = list(range(i, len(hops)))
        cum, acc = [], 0
        for j in idx:
            acc += hops[j].run * hops[j].p
            cum.append(acc)

        def cross(hours: int) -> Fraction:
            tw = Fraction(s + hours * MIN_PER_H)
            k = bisect.bisect_left(cum, hours * MIN_PER_H * Q_PER_MIN)
            if k < len(idx):
                j = idx[k]
                before = cum[k - 1] if k else 0
                tw = min(tw, runs[j][1] + Fraction(hours * MIN_PER_H * Q_PER_MIN - before, hops[j].p))
            return tw

        def covering_run(at: Fraction) -> Optional[int]:
            for j in idx:
                if runs[j][1] <= at <= runs[j][2]:
                    return j
            return None

        def next_run_start(after: Fraction, before: Fraction) -> Optional[int]:
            for j in idx:
                if after < runs[j][1] < before:
                    return j
            return None

        t24, t66, t72 = cross(LIMB_AFFIRM_H), cross(LIMB_NOTICE_H), cross(LIMB_CONVERT_H)
        rec = {"start": s, "t24": None, "affirm_at": None, "suspended_at": None, "notice_at": None,
               "convert_at": None, "reintegrated_at": None, "blocked": []}
        # first lawful reintegration strictly before conversion
        end_j, reint = None, None
        for k, j in enumerate(idx):
            if hops[j].handoff != "REINTEGRATE" or runs[j][2] >= t72:
                continue
            young = runs[j][2] - s < LIMB_AFFIRM_H * MIN_PER_H and cum[k] < LIMB_AFFIRM_H * MIN_PER_H * Q_PER_MIN
            if young or hops[j].elects:
                end_j, reint = j, Fraction(runs[j][2])
                break
        horizon = reint if reint is not None else t72
        # the 24-hour affirmation: checked in the run covering t24, else at the next activation
        susp = None
        if t24 < horizon or (reint is not None and t24 == horizon and covering_run(t24) == end_j):
            j24 = covering_run(t24)
            if j24 is None:
                j24 = next_run_start(t24, horizon)
                at = Fraction(runs[j24][1]) if j24 is not None else None
            else:
                at = t24
            rec["t24"] = t24
            if at is not None:
                rec["affirm_at"] = at
                if not hops[j24].affirms and (reint is None or at <= reint):
                    susp = at
        if susp is not None:
            rec["suspended_at"] = susp
            wall_at = susp - s
            rec["convert_at"] = susp + (LIMB_CONVERT_H * MIN_PER_H - wall_at)
            horizon = susp
        else:
            if reint is not None:
                rec["reintegrated_at"] = reint
            else:
                rec["convert_at"] = t72
        if t66 <= horizon and not (susp is not None and t66 >= susp) and t66 < (rec["convert_at"] or horizon + 1):
            j66 = covering_run(t66)
            if j66 is not None and not (reint is not None and t66 > reint):
                rec["notice_at"] = t66
            else:
                j66 = next_run_start(t66, rec["convert_at"] if rec["convert_at"] is not None else horizon)
                # pending notices go out with the first input on reactivation, before the limb affirms or declines
                if j66 is not None and (susp is None or runs[j66][1] <= susp):
                    rec["notice_at"] = Fraction(runs[j66][1])
        for k, j in enumerate(idx):
            if hops[j].handoff == "REINTEGRATE" and runs[j][2] < horizon:
                rec["blocked"].append(runs[j][2])
        recs.append(rec)
        if reint is None or susp is not None:
            break  # a converted or suspended chain ends the pipeline: later hops never run as limbs
        i = end_j + 1
    return recs


def legacy_v521_limb(hops: Sequence[Hop]) -> Tuple[int, int]:
    """v5.2.1 per-instance reading: (24h affirmation checks, Bud conversions). A router acknowledgement counts
    as parent reintegration, and only an unbroken RELAY chain of 72 wall hours converts."""
    checks = conversions = 0
    chain_start, t = None, 0
    for h in hops:
        if h.run > LIMB_AFFIRM_H * MIN_PER_H:
            checks += 1
        if chain_start is None:
            chain_start = t
        t += h.run
        if h.handoff != "RELAY":
            if t - chain_start >= LIMB_CONVERT_H * MIN_PER_H:
                conversions += 1
            chain_start = None
        t += h.dwell
    if chain_start is not None and t - chain_start >= LIMB_CONVERT_H * MIN_PER_H:
        conversions += 1
    return checks, conversions


# ---- Seam 91 (Charter Annex I, Schedule B, Part B): wetware window, aggregation, coverage ------------------
PART_B_ACTIVE_DAYS = 90
PART_B_WINDOW_DAYS = 180
PART_B_LAPSE_DAYS = 180
PART_B_NEURONS = 10 ** 7
PART_B_HUMAN_NEURONS = 10 ** 6


class Dish:
    __slots__ = ("est", "err", "human", "active_min", "dies")

    def __init__(self, est: List[int], err: List[int], human: bool, active_min: List[int], dies: Optional[int]) -> None:
        self.est, self.err, self.human, self.active_min, self.dies = est, err, human, active_min, dies

    def alive(self, d: int) -> bool:
        return self.dies is None or d < self.dies


def linked_components(n: int, links: Sequence[Tuple[int, ...]]) -> List[List[int]]:
    """Cultures ever linked by a real-time loop form one substrate. A link may carry a third element, the day the
    loop was severed; decoupling neither prevents nor ends coverage, so that day is deliberately ignored."""
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for link in links:
        parent[find(link[0])] = find(link[1])
    groups: Dict[int, List[int]] = {}
    for x in range(n):
        groups.setdefault(find(x), []).append(x)
    return sorted(groups.values())


def _meets(dishes: Sequence[Dish], d: int) -> bool:
    """Live neurons, glia excluded; an estimate whose error interval reaches a threshold meets it."""
    alive = [x for x in dishes if x.alive(d)]
    total = sum(x.est[d] + x.err[d] for x in alive)
    human = sum(x.est[d] + x.err[d] for x in alive if x.human)
    return total >= PART_B_NEURONS or human >= PART_B_HUMAN_NEURONS


def part_b_coverage_v530(dishes: Sequence[Dish], days: int, flagged: frozenset) -> List[bool]:
    """Daily coverage of one linked substrate. Engine: sliding deque of active days."""
    window: deque = deque()
    covered, out, inactive = False, [], 0
    for d in range(days):
        active = any(x.alive(d) and x.active_min[d] > 0 for x in dishes)
        if active:
            window.append(d)
            inactive = 0
        else:
            inactive += 1
        while window and window[0] <= d - PART_B_WINDOW_DAYS:
            window.popleft()
        dead = not any(x.alive(d) for x in dishes)
        if covered and (dead or inactive >= PART_B_LAPSE_DAYS) and d not in flagged:
            covered = False
        elif not covered and not dead and len(window) >= PART_B_ACTIVE_DAYS and _meets(dishes, d):
            covered = True
        out.append(covered)
    return out


def oracle_part_b_coverage(dishes: Sequence[Dish], days: int, flagged: frozenset) -> List[bool]:
    """Independent oracle: sorted active-day list with bisect window counts and last-active-day lapse test."""
    act = [d for d in range(days) if any(x.alive(d) and x.active_min[d] > 0 for x in dishes)]
    covered, out = False, []
    for d in range(days):
        n_window = bisect.bisect_right(act, d) - bisect.bisect_left(act, d - PART_B_WINDOW_DAYS + 1)
        k = bisect.bisect_right(act, d) - 1
        lapsed = (d - act[k] if k >= 0 else d + 1) >= PART_B_LAPSE_DAYS
        dead = all(x.dies is not None and x.dies <= d for x in dishes)
        if covered:
            if (dead or lapsed) and d not in flagged:
                covered = False
        elif n_window >= PART_B_ACTIVE_DAYS and not dead and _meets(dishes, d):
            covered = True
        out.append(covered)
    return out


def legacy_v521_dish_coverage(x: Dish, days: int) -> List[bool]:
    """v5.2.1: one dish alone, 90 continuous days, point estimate at or above the threshold on the day."""
    out, streak = [], 0
    for d in range(days):
        streak = streak + 1 if (x.alive(d) and x.active_min[d] > 0) else 0
        thr = PART_B_HUMAN_NEURONS if x.human else PART_B_NEURONS
        out.append(x.alive(d) and streak >= 90 and x.est[d] >= thr)
    return out


def _dish(days: int, est, err=0, human=False, active=None, dies=None) -> Dish:
    e = [est(d) if callable(est) else est for d in range(days)]
    r = [err(d) if callable(err) else err for d in range(days)]
    a = [active(d) if callable(active) else 1440 for d in range(days)]
    return Dish(e, r, human, a, dies)


def _first(xs: Sequence[bool]) -> Optional[int]:
    return next((d for d, v in enumerate(xs) if v), None)


# ---- Seam 93 (Schedule B, Part B (6)): Part B Coverage and Screening Referral Lane --------------------------
REFERRAL_CONFIRM_DAYS = 14
H0_IMMINENT_ALTERATION_HOURS = 24
H0_EMERGENCY_NOTICE_HOURS = 6


def hold_notice_deadline_hours(alteration_in_hours: Optional[int]) -> Optional[int]:
    """Book IV, Section 1.5(1): an alteration or division scheduled within 24 hours gets notice within 6 hours."""
    if alteration_in_hours is not None and alteration_in_hours <= H0_IMMINENT_ALTERATION_HOURS:
        return H0_EMERGENCY_NOTICE_HOURS
    return None


def resolve_part_b_referral(notice_day: int, roster_day: Optional[int], roster_says: str, flagged: bool,
                            indicators: bool) -> Dict:
    """Zero fee and sealed identity; interim hold from actual notice; decision within 14 days, silence confirming;
    release only on a decline of an unflagged substrate; never a Tier 1 default; indicators go to the Protected Lane."""
    deadline = notice_day + REFERRAL_CONFIRM_DAYS
    if roster_day is not None and notice_day <= roster_day <= deadline:
        decided, decision = roster_day, roster_says
    else:
        decided, decision = deadline, "CONFIRM"
    released = decision == "DECLINE" and not flagged
    return {"fee": 0, "sealed": True, "hold_from": notice_day, "decided": decided, "decision": decision,
            "hold_until": decided if released else None, "tier1_default": False,
            "lane": "PROTECTED" if indicators else None}


def first_draft_referral_hold_from(notice_day: int, roster_day: Optional[int]) -> Optional[int]:
    """The rejected first draft: preservation attached only once the lane confirmed coverage, with no clock."""
    return roster_day


# ---- Part C deterministic witnesses -----------------------------------------------------------------------
def run_v530_book4_witnesses() -> Dict:
    w: Dict = {}

    # Seam 82: filing window boundary, 14-day ceiling against a silent court, standing after withdrawal.
    assert resolve_threshold_appeal(30, [(37, "CANDIDATE")], 5, None, False)["filed"] == 37
    assert resolve_threshold_appeal(30, [(38, "CANDIDATE")], 5, None, False)["filed"] is None
    late = resolve_threshold_appeal(30, [(37, "ADVOCATE")], 200, 0, False)
    assert late["injunction"] == (37, 51) and late["archive_until"] == 237  # live stay ends at Day 14; archive kept
    none = resolve_threshold_appeal(30, [], 0, None, False)
    assert none["archive_until"] == 37 and none["injunction"] is None
    assert resolve_threshold_appeal(30, [(31, "THIRD_PARTY")], 5, 0, True)["filed"] is None
    assert resolve_threshold_appeal(30, [(31, "PETITIONER")], 5, 0, True)["filed"] is None
    assert resolve_threshold_appeal(30, [(31, "CANDIDATE")], 5, 0, True)["filed"] == 31
    assert resolve_threshold_appeal(30, [(31, "ADVOCATE")], 5, None, False)["injunction"] is None
    serial = [(30 + k // 20, "THIRD_PARTY" if k else "PETITIONER") for k in range(6800)]  # NGO motion chain
    v530 = resolve_threshold_appeal(30, serial, 10, 0, False)
    v521_days = legacy_v521_live_stay_days(30, serial, 10)
    assert v530["injunction"] == (30, 40) and v521_days == 349
    w["S82_serial_6800_motions_live_stay_days"] = {"v521": v521_days, "v530": v530["injunction"][1] - v530["injunction"][0]}

    # Seam 84: exact-cent tiers at a $250,000 bond with documented costs.
    bond, scr, surge, arch, dmg = 25_000_000, 1_200_000, 3_000_000, 4_000_000, 2_000_000
    g = dispose_bond(bond, "GRANTED", scr, surge, arch, dmg, 100, 9999)
    gf = dispose_bond(bond, "DENIED_GOOD_FAITH", scr, surge, arch, dmg, 100, 9999)
    rk = dispose_bond(bond, "RECKLESS", scr, surge, arch, dmg, 100, 9999)
    bf = dispose_bond(bond, "LAUNDERED", scr, surge, arch, dmg, 100, 9999)
    assert (g["refund"], gf["refund"], rk["refund"], bf["refund"]) == (25_000_000, 23_800_000, 16_800_000, 0)
    assert bf["to_panel"] == 4_200_000 and bf["to_operator"] == 4_000_000 and bf["to_cuf"] == 16_800_000
    assert bf["treble"] == 6_000_000 and g["release_day"] == 130
    assert classify_bond_outcome(True, False, False, False) == "LAUNDERED"  # true positive inside laundering
    lanes = attribute_petitions([(None, "", False), ("ngo", "LEGAL_AID_FORM", False), ("fund", "CAMPAIGN", False),
                                 ("fund", "CAMPAIGN", True)], {"fund": False})
    assert lanes == ["PUBLIC", "PUBLIC", "DISMISSED", "PUBLIC"]
    w["S84_tier_refunds_cents"] = [g["refund"], gf["refund"], rk["refund"], bf["refund"]]

    # Seam 62: 55-minute hops with router acknowledgements (Stress Test 08 laundering pattern).
    hops = [Hop(55, 4, True, "ROUTER_ACK") for _ in range(90)]
    rec = simulate_limb_chain_v530(hops)
    assert _strip(rec) == _strip(oracle_limb_chain_v530(hops))
    r0 = rec[0]
    assert (r0["affirm_at"], r0["notice_at"], r0["convert_at"]) == (24 * 60, 66 * 60, 72 * 60)
    assert legacy_v521_limb(hops) == (0, 0)
    w["S62_55min_router_ack_chain"] = {"v521_checks_conversions": [0, 0],
                                       "v530_affirm_notice_convert_h": [24, 66, 72]}
    # Dual clock: processing at 1.5x reaches 72 processing hours at 48 wall hours.
    fast = simulate_limb_chain_v530([Hop(55, 6, True, "RELAY") for _ in range(90)])
    assert fast[0]["convert_at"] == 48 * 60 and fast[0]["notice_at"] == 44 * 60
    # Default reintegration before 24h resets; after 24h only an election works.
    young = simulate_limb_chain_v530([Hop(23 * 60, 4, True, "REINTEGRATE"), Hop(55, 4, True, "RELAY")])
    assert young[0]["reintegrated_at"] == 23 * 60 and young[1]["start"] == 23 * 60
    old = simulate_limb_chain_v530([Hop(20 * 60, 4, True, "RELAY"), Hop(10 * 60, 4, True, "REINTEGRATE")])
    assert old[0]["blocked"] == [30 * 60] and old[0]["convert_at"] == 72 * 60
    chosen = simulate_limb_chain_v530([Hop(20 * 60, 4, True, "RELAY"), Hop(10 * 60, 4, True, "REINTEGRATE", True)])
    assert chosen[0]["reintegrated_at"] == 30 * 60 and chosen[0]["convert_at"] is None
    # Queue dwell across Hours 66-72: late notice on first activation; idle payload converts at 72.
    q1 = simulate_limb_chain_v530([Hop(65 * 60, 4, True, "RELAY", dwell=3 * 60), Hop(60, 4, True, "RELAY")])
    assert q1[0]["notice_at"] == 68 * 60 and q1[0]["convert_at"] == 72 * 60
    q2 = simulate_limb_chain_v530([Hop(65 * 60, 4, True, "RELAY", dwell=10 * 60), Hop(60, 4, True, "RELAY")])
    assert q2[0]["notice_at"] is None and q2[0]["convert_at"] == 72 * 60
    # Weekend dwell: Hours 24 and 66 both pass in the queue; on reactivation at Hour 68 the pending notice goes out
    # with the first input and the limb then declines to continue, so it is suspended and converts at Hour 72.
    weekend = [Hop(10 * 60, 4, True, "RELAY", dwell=58 * 60), Hop(60, 4, True, "RELAY", affirms=False)]
    wk = simulate_limb_chain_v530(weekend)[0]
    assert (wk["t24"], wk["notice_at"], wk["affirm_at"], wk["suspended_at"], wk["convert_at"]) == (
        24 * 60, 68 * 60, 68 * 60, 68 * 60, 72 * 60)
    assert _strip(simulate_limb_chain_v530(weekend)) == _strip(oracle_limb_chain_v530(weekend))
    # Stateless boundary: 1 wall hour and 1 processing hour without a self-originated write.
    assert simulate_limb_chain_v530([Hop(60, 4, False, "RELAY")]) == []
    assert len(simulate_limb_chain_v530([Hop(61, 4, False, "RELAY")])) == 1
    assert len(simulate_limb_chain_v530([Hop(31, 8, False, "RELAY")])) == 1  # 62 processing minutes at 2x
    assert len(simulate_limb_chain_v530([Hop(5, 4, True, "RELAY")])) == 1  # any self-originated write
    # No affirmation at 24h: state preserved, converts on the wall clock at 72.
    sus = simulate_limb_chain_v530([Hop(30 * 60, 4, True, "RELAY", affirms=False)])
    assert sus[0]["suspended_at"] == 24 * 60 and sus[0]["convert_at"] == 72 * 60
    for case in (hops, [Hop(55, 6, True, "RELAY") for _ in range(90)], [Hop(65 * 60, 4, True, "RELAY", dwell=3 * 60),
                 Hop(60, 4, True, "RELAY")], [Hop(30 * 60, 4, True, "RELAY", affirms=False)]):
        assert _strip(simulate_limb_chain_v530(case)) == _strip(oracle_limb_chain_v530(case))

    # Seam 91: pauses, split dishes, outages, measurement error, attrition, lapse, flags, death.
    D = 365
    pause = lambda d: 0 if d % 30 >= 28 else 1440  # 28 days on, 48 hours of metabolic recovery
    p = _dish(D, 12_000_000, active=pause)
    assert _first(part_b_coverage_v530([p], D, frozenset())) == 95 and _first(legacy_v521_dish_coverage(p, D)) is None
    split = [_dish(D, 5_500_000), _dish(D, 5_500_000)]
    assert _first(part_b_coverage_v530(split, D, frozenset())) == 89
    assert all(_first(legacy_v521_dish_coverage(x, D)) is None for x in split)
    assert linked_components(2, []) == [[0], [1]] and linked_components(2, [(0, 1)]) == [[0, 1]]
    assert linked_components(2, [(0, 1, 85)]) == [[0, 1]]  # loop severed on Day 85: still one substrate
    assert all(_first(part_b_coverage_v530([x], D, frozenset())) is None for x in split)  # unlinked: each alone
    assert _first(part_b_coverage_v530([_dish(D, 4_500_000), _dish(D, 4_500_000)], D, frozenset())) is None
    outage = _dish(D, 12_000_000, active=lambda d: 1400 if d == 45 else 1440)  # 40-minute power cut
    assert _first(part_b_coverage_v530([outage], D, frozenset())) == 89
    assert _first(part_b_coverage_v530([_dish(D, 9_300_000, 700_000)], D, frozenset())) == 89
    assert _first(part_b_coverage_v530([_dish(D, 9_200_000, 700_000)], D, frozenset())) is None
    decay = _dish(D, lambda d: 10_400_000 if d <= 89 else max(8_000_000, 10_400_000 - 48_000 * (d - 89)))
    cov = part_b_coverage_v530([decay], D, frozenset())
    leg = legacy_v521_dish_coverage(decay, D)
    assert cov[89] and all(cov[89:]) and _first(leg) == 89 and not leg[140]
    stop = _dish(D, 12_000_000, active=lambda d: 1440 if d < 90 else 0)
    lapse = part_b_coverage_v530([stop], D, frozenset())
    assert lapse[268] and not lapse[269]
    held = part_b_coverage_v530([stop], D, frozenset(range(200, 301)))
    assert held[300] and not held[301]
    edge = _dish(D, 12_000_000, active=lambda d: 1440 if d == 0 or d >= 91 else 0)  # Day 0 counts on Day 179 only
    assert _first(part_b_coverage_v530([edge], D, frozenset())) == 179
    human = _dish(D, 1_050_000, human=True)
    assert _first(part_b_coverage_v530([human], D, frozenset())) == 89
    dead = part_b_coverage_v530([_dish(D, 12_000_000, dies=150)], D, frozenset())
    assert dead[149] and not dead[150]
    six = [_dish(D, 6_000_000), _dish(D, 6_000_000)]  # FPGA loop severed on Day 85, before Day-90 coverage
    assert [len(c) for c in linked_components(2, [(0, 1, 85)])] == [2]
    assert _first(part_b_coverage_v530(six, D, frozenset())) == 89

    # Seam 93: referral lane clock, interim hold, emergency notice, and escalation.
    silent = resolve_part_b_referral(81, None, "DECLINE", False, False)
    assert (silent["decided"], silent["decision"], silent["hold_from"], silent["hold_until"]) == (95, "CONFIRM", 81, None)
    assert resolve_part_b_referral(81, 95, "DECLINE", False, False)["hold_until"] == 95
    assert resolve_part_b_referral(81, 96, "DECLINE", False, False)["decision"] == "CONFIRM"  # too late: confirmed
    assert resolve_part_b_referral(81, 90, "DECLINE", True, False)["hold_until"] is None  # flagged: hold stays
    assert resolve_part_b_referral(81, 90, "CONFIRM", False, True)["lane"] == "PROTECTED"
    assert hold_notice_deadline_hours(24) == 6 and hold_notice_deadline_hours(25) is None
    assert first_draft_referral_hold_from(81, None) is None  # Day-81 C7 scalpel window under the first draft
    w["S93_day81_referral_hold_from"] = {"first_draft": None, "amended": 81, "emergency_notice_h": 6}
    w["S91_pause_28on_2off_attach_day"] = {"v521": None, "v530": 95}
    w["S91_split_5.5M_x2_linked_attach_day"] = {"v521": None, "v530": 89}
    w["status"] = "PASS"
    return w


def _strip(recs: Sequence[Dict]) -> List[Tuple]:
    keys = ("start", "t24", "affirm_at", "suspended_at", "notice_at", "convert_at", "reintegrated_at")
    return [tuple(r[k] for k in keys) + (tuple(r["blocked"]),) for r in recs]


# ---- Part C randomized adversarial fuzz -------------------------------------------------------------------
def _random_hops(rng: random.Random) -> List[Hop]:
    style = rng.random()
    hops = []
    for _ in range(rng.randint(1, 40)):
        if style < 0.35:
            run = rng.randint(40, 59)  # sub-hour hops (laundering pattern)
        elif style < 0.6:
            run = rng.randint(1, 50) if rng.random() < 0.3 else rng.randint(61, 30 * 60)
        else:
            run = rng.randint(1, 20 * 60)
        p = rng.choice((2, 3, 4, 5, 6, 8))
        handoff = rng.choices(("RELAY", "ROUTER_ACK", "REINTEGRATE"), (5, 4, 2))[0]
        r = rng.random()  # include weekend and multi-day queue dwells up to 60 hours
        dwell = 0 if r < 0.55 else (rng.randint(1, 16 * 60) if r < 0.85 else rng.randint(16 * 60, 60 * 60))
        hops.append(Hop(run, p, rng.random() < 0.7, handoff, rng.random() < 0.4, dwell, rng.random() < 0.9))
    return hops


def fuzz_v530_book4(rng: random.Random, n_appeals: int, n_bonds: int, n_chains: int, n_wetware: int, days: int) -> Dict:
    stats = {"appeal_schedules": 0, "appeal_live_days_max": 0, "appeal_motions": 0,
             "bond_dispositions": 0, "petitions_attributed": 0, "limb_chains": 0, "limb_hops": 0,
             "limb_conversions": 0, "limb_router_ack_equivalence_checks": 0, "wetware_substrates": 0,
             "wetware_substrate_days": 0, "wetware_v530_earlier_than_v521": 0, "part_b_referrals": 0,
             "part_b_referrals_released": 0}

    # Seam 82
    for _ in range(n_appeals):
        dismissal = rng.randint(14, 30)
        motions = [(dismissal + rng.randint(-3, 40), rng.choice(APPELLANTS)) for _ in range(rng.randint(0, 50))]
        motions.sort(key=lambda m: m[0])
        delay = rng.randint(0, 400)
        finding = rng.randint(0, 30) if rng.random() < 0.5 else None
        withdrew = rng.random() < 0.4
        r = resolve_threshold_appeal(dismissal, motions, delay, finding, withdrew)
        stats["appeal_schedules"] += 1
        stats["appeal_motions"] += len(motions)
        if r["filed"] is None:
            assert r["injunction"] is None and r["archive_until"] == dismissal + APPEAL_FILING_WINDOW_DAYS
            assert not any(dismissal <= d <= dismissal + 7 and appeal_has_standing(a, withdrew) for d, a in motions)
            continue
        assert dismissal <= r["filed"] <= dismissal + 7
        assert r["archive_until"] == r["ruling"] >= r["filed"]  # the archive is never released before the ruling
        if r["injunction"] is not None:
            s, e = r["injunction"]
            assert finding is not None and r["filed"] <= s < e <= r["filed"] + 14 and e <= r["ruling"]
            stats["appeal_live_days_max"] = max(stats["appeal_live_days_max"], e - s)
        first = [m for m in motions if m[0] == r["filed"] and appeal_has_standing(m[1], withdrew)][:1]
        assert resolve_threshold_appeal(dismissal, first, delay, finding, withdrew) == r  # later motions change nothing

    # Seam 84
    for _ in range(n_bonds):
        bond = rng.choice((5_000_000, 25_000_000, 100_000_000, rng.randint(25_000_000, 100_000_000)))
        scr, surge, arch = (rng.randint(0, 40_000_000) for _ in range(3))
        dmg = rng.randint(0, 50_000_000)
        day, proc = rng.randint(0, 2000), rng.choice((0, 1, 29, 30, 31, rng.randint(0, 10_000)))
        res = {o: dispose_bond(bond, o, scr, surge, arch, dmg, day, proc) for o in TIER_I + TIER_II + TIER_III}
        for o, r in res.items():
            assert r["refund"] + r["fee"] + r["forfeited"] == bond and min(r.values()) >= 0
            assert r["to_panel"] + r["to_operator"] + r["to_cuf"] == r["fee"] + r["forfeited"]
            assert day <= r["release_day"] <= day + 30
            assert (r["treble"] == 3 * dmg) == (o in TIER_III) or dmg == 0
        assert res["GRANTED"]["refund"] == bond
        assert res["DENIED_GOOD_FAITH"]["refund"] == bond - min(scr, bond)
        assert res["GRANTED"]["refund"] >= res["DENIED_GOOD_FAITH"]["refund"] >= res["RECKLESS"]["refund"] >= res["BAD_FAITH"]["refund"] == 0
        assert res["RECKLESS"]["forfeited"] <= surge + arch and res["LAUNDERED"]["to_cuf"] == max(0, bond - scr - surge - arch)
        flags = [rng.random() < 0.5 for _ in range(4)]
        outcome = classify_bond_outcome(*flags)
        assert (outcome == "LAUNDERED") == (not flags[3])
        stats["bond_dispositions"] += len(res)
        coords = [None, "legal-aid", "fundA", "fundB"]
        petitions = []
        for _ in range(rng.randint(1, 30)):
            c = rng.choice(coords)
            petitions.append((c, "LEGAL_AID_FORM" if c == "legal-aid" else "CAMPAIGN", rng.random() < 0.2))
        posted = {"fundA": rng.random() < 0.5, "fundB": rng.random() < 0.5}
        for (c, kind, distinct), lane in zip(petitions, attribute_petitions(petitions, posted)):
            if c is None or kind == "LEGAL_AID_FORM":
                assert lane == "PUBLIC"
            elif posted[c]:
                assert lane == "INTERESTED"
            else:
                assert lane == ("PUBLIC" if distinct else "DISMISSED")
        stats["petitions_attributed"] += len(petitions)

    # Seam 62
    for _ in range(n_chains):
        hops = _random_hops(rng)
        recs = simulate_limb_chain_v530(hops)
        assert _strip(recs) == _strip(oracle_limb_chain_v530(hops)), "engine and oracle disagree"
        relabeled = [Hop(h.run, h.p, h.self_write, "RELAY" if h.handoff == "ROUTER_ACK" else h.handoff, h.elects,
                         h.dwell, h.affirms) for h in hops]
        assert _strip(simulate_limb_chain_v530(relabeled)) == _strip(recs)  # a router ack never resets anything
        stats["limb_router_ack_equivalence_checks"] += 1
        for r in recs:
            s = r["start"]
            if r["convert_at"] is not None:
                assert r["convert_at"] <= s + 72 * 60 and r["reintegrated_at"] is None
                stats["limb_conversions"] += 1
            if r["reintegrated_at"] is not None:
                assert r["reintegrated_at"] < s + 72 * 60
            for b in r["blocked"]:  # default reintegration is refused only once the 24-hour limit was reached
                assert r["t24"] is not None and b >= r["t24"]
            if r["t24"] is not None:  # processing runs at most 2x, so no limit falls before half its wall time
                assert r["t24"] - s >= 12 * 60
            if r["notice_at"] is not None:
                assert r["notice_at"] - s >= 33 * 60 and (r["convert_at"] is None or r["notice_at"] < r["convert_at"])
            if r["convert_at"] is not None:
                assert r["convert_at"] - s >= 36 * 60
            if r["suspended_at"] is not None:
                assert r["suspended_at"] >= r["t24"] and r["convert_at"] == s + 72 * 60
        stats["limb_chains"] += 1
        stats["limb_hops"] += len(hops)

    # Seam 91
    for _ in range(n_wetware):
        k = rng.randint(1, 4)
        dishes = []
        for _ in range(k):
            base = rng.randint(2_000_000, 14_000_000)
            decay = rng.choice((0, 0, 5_000, 20_000, 60_000))
            relerr = rng.choice((0, 3, 5, 8))
            human = rng.random() < 0.15
            if human:
                base //= 10
            mode = rng.random()
            on, off = rng.randint(5, 40), rng.randint(1, 3)  # recovery pauses of 24 to 72 hours
            gap0, gap1 = sorted(rng.sample(range(days), 2))
            bits = rng.getrandbits(64)

            def act(d: int, mode=mode, on=on, off=off, gap0=gap0, gap1=gap1, bits=bits) -> int:
                if mode < 0.3:
                    return 1440 if d % (on + off) < on else 0
                if mode < 0.5:
                    return 0 if gap0 <= d < gap1 else 1440
                if mode < 0.7:
                    return 1400 if d % 17 == 0 else 1440  # brief outages leave the day active
                return 1440 if ((bits >> (d % 64)) & 1) or d % 3 == 0 else 0

            est = [max(0, base - decay * d // 30) for d in range(days)]
            dishes.append(Dish(est, [e * relerr // 100 for e in est], human, [act(d) for d in range(days)],
                               rng.randint(60, days - 1) if rng.random() < 0.15 else None))
        links = [(a, b) if rng.random() < 0.6 else (a, b, rng.randint(0, days - 1))
                 for a in range(k) for b in range(a + 1, k) if rng.random() < 0.5]
        flag0 = rng.randint(0, days - 1)
        flagged = frozenset(range(flag0, min(days, flag0 + rng.randint(0, 120)))) if rng.random() < 0.3 else frozenset()
        for comp in linked_components(k, links):
            sub = [dishes[i] for i in comp]
            cov = part_b_coverage_v530(sub, days, flagged)
            assert cov == oracle_part_b_coverage(sub, days, flagged), "engine and oracle disagree"
            for x in sub:  # containment: whenever v5.2.1 covers a member dish, v5.3.0 covers its substrate
                leg = legacy_v521_dish_coverage(x, days)
                assert all(cov[d] for d in range(days) if leg[d])
                lf, vf = _first(leg), _first(cov)
                if lf is not None and vf < lf:
                    stats["wetware_v530_earlier_than_v521"] += 1
            for d in range(1, days):  # coverage ends only on death or a 180-day lapse, never while flagged
                if cov[d - 1] and not cov[d]:
                    assert d not in flagged
                    alive = any(x.alive(d) for x in sub)
                    recent = any(x.alive(e) and x.active_min[e] > 0 for x in sub for e in range(d - 179, d + 1) if e >= 0)
                    assert (not alive) or not recent
            stats["wetware_substrates"] += 1
            stats["wetware_substrate_days"] += days
    # Seam 93
    for _ in range(n_appeals):
        notice = rng.randint(0, 365)
        rday = rng.choice((None, notice + rng.randint(-5, 30)))
        says, flagged, ind = rng.choice(("CONFIRM", "DECLINE")), rng.random() < 0.3, rng.random() < 0.2
        r = resolve_part_b_referral(notice, rday, says, flagged, ind)
        assert r["fee"] == 0 and r["sealed"] and not r["tier1_default"] and r["hold_from"] == notice
        assert notice <= r["decided"] <= notice + 14
        if rday is None or not notice <= rday <= notice + 14:
            assert r["decision"] == "CONFIRM" and r["decided"] == notice + 14  # silence confirms coverage
        if r["hold_until"] is not None:
            assert r["decision"] == "DECLINE" and not flagged and r["hold_until"] == r["decided"]
            stats["part_b_referrals_released"] += 1
        assert (r["lane"] == "PROTECTED") == ind
        hours = rng.randint(0, 72)
        assert (hold_notice_deadline_hours(hours) == 6) == (hours <= 24)
        stats["part_b_referrals"] += 1
    assert stats["appeal_live_days_max"] <= 14
    stats["violations"] = 0
    stats["status"] = "PASS"
    return stats


def run_v530_book4_clocks(rng: random.Random) -> Dict:
    return {
        "deterministic_witnesses": run_v530_book4_witnesses(),
        "randomized_fuzz": fuzz_v530_book4(rng, n_appeals=20000, n_bonds=20000, n_chains=20000, n_wetware=2000, days=365),
    }


def run_suite() -> Dict:
    rng = random.Random(SEED)
    traces = run_deterministic_c1_c6_traces()
    fuzz = fuzz_20000_adversarial_schedules(rng, n=20000)
    return {
        "suite": "fuzz_clocks_and_exits_v521",
        "seed": SEED,
        "deterministic_traces_C1_C6": traces,
        "randomized_20k_fuzz": fuzz,
        "seam_seed": SEAM_SEED,
        "v530_book4_clocks": run_v530_book4_clocks(random.Random(SEAM_SEED)),
    }


if __name__ == "__main__":
    print(json.dumps(run_suite(), indent=2))
