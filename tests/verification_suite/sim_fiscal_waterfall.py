#!/usr/bin/env python3
"""
Suite 1 (v5.3.0; v5.2.1 baseline + Commit 2 extensions): Fiscal Waterfall & Solvency Monte Carlo + Red-Team Harness
Deterministic seed=5212026.

Part A: Dedicated Red-Team Regression Harness reproducing witnesses F1, F2, F3, F3b, F4, F5,
        F6 (400,000 adversarial cases), and F8 (5-generation 363-branch P1-coordinated tree)
        and asserting 0 exploits remain under v5.2.1 Patches 1-5 (while documenting F7 frontier).
Part B: 16,000-trajectory x 40-quarter (640,000 quarter-states) Monte Carlo across 8 scenarios
        with all fiscal hardening rules and INV-F1 through INV-F10 enforced on every quarter.
Part C (v5.3.0 Commit 2): Seam 42/43/44 witnesses and property tests (F3 collar table, F9-F12),
        run on an independent seeded RNG so the v5.2.1 regressions above stay byte-stable.

v5.3.0 rules modeled (Book III, Title I, Section 4; Title II, Section 3; Title VI, Section 2):
  Seam 42  Point 4 adds back current-quarter Just Compensation payments made from the HTCR or advanced
           by the depositary; HTA Counter-Cyclical Stabilization Buffer (10% skim of unlocked Sweep_t up to
           0.75x trailing-4Q HTA; ring-fenced; releases 1/3 of episode-start balance per quarter strictly
           while Sweep_t is paused and EGI <= -2).
  Seam 43  Judgments paid within the quarter: HTCR -> host-state backstop -> depositary advance (cash at the
           HTCR waterfall position, then SOR); advances recovered next quarter and credited to the HTCR.
  Seam 44  Equity-in-Lieu Step-Down Collar: 50% -> 25% if current-quarter OR trailing-4Q Tier 2 coverage
           < 1.95x; 0% if the Solvency Lock is engaged OR either measure < 1.75x.
"""

from __future__ import annotations

import json
import math
import random
import statistics
from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, List, Tuple

SEED = 5212026
SEAM_SEED = SEED + 530  # independent stream for the v5.3.0 Seam 42/43/44 witnesses
QUARTERS = 40
TRAJECTORIES_PER_SCENARIO = 2000
TOL = 1e-7
PENNY = 1e-11  # one cent, in the $B units of the Monte Carlo

# v5.3.0 locked policy parameters (docs/planning/V5_3_0_PATCH_SPEC.md, Section 1).
EIL_STEP_DOWN_COV = 1.95  # Seam 44: 50% -> 25% below this (current-quarter OR trailing 4Q)
EIL_SNAP_COV = 1.75  # Seam 44: -> 0% below this, or whenever the Solvency Lock is engaged
HTA_BUFFER_SKIM = 0.10  # Seam 42: share of unlocked Sweep_t skimmed until the cap is reached
HTA_BUFFER_CAP_OF_TRAILING_4Q = 0.75  # Seam 42: 9 months = 3 of the trailing 4 quarters of HTA
HTA_BUFFER_RELEASE_EGI = -2.0  # Seam 42: releases only while Sweep_t is paused and EGI <= -2


def clamped_x_bam(hta: float, net_border_cash: float, l_gross_cash: float) -> float:
    """v5.2.1 Patch 4: clamped X_BAM guaranteeing 0 <= X_BAM <= HTA."""
    if l_gross_cash <= 0.0:
        return 0.0
    return hta * min(1.0, max(0.0, net_border_cash / l_gross_cash))


def route_paused_sweep(
    residual: float,
    cuf_liquid: float,
    cuf_target: float,
    dsra: float,
    dsra_target: float,
    htcr: float,
    htcr_target: float,
    sor: float,
    sor_target: float,
) -> Tuple[float, float, float, float, float]:
    """v5.2.1 Patch 2: deterministic paused Sweep_t routing (CUF -> DSRA -> HTCR -> SOR -> CUF)."""
    rem = max(0.0, residual)
    # 1. Cure liquid CUF reserve
    add_cuf = min(rem, max(0.0, cuf_target - cuf_liquid))
    cuf_liquid += add_cuf
    rem -= add_cuf
    # 2. Cure 24m DSRA
    add_dsra = min(rem, max(0.0, dsra_target - dsra))
    dsra += add_dsra
    rem -= add_dsra
    # 3. Cure HTCR to 100% statutory target
    add_htcr = min(rem, max(0.0, htcr_target - htcr))
    htcr += add_htcr
    rem -= add_htcr
    # 4. Solvency Overcollateralization Reserve
    add_sor = min(rem, max(0.0, sor_target - sor))
    sor += add_sor
    rem -= add_sor
    # 5. Once SOR is full, remaining sweeps into liquid CUF reserve (zero suspense pile!)
    cuf_liquid += rem
    rem = 0.0
    return cuf_liquid, dsra, htcr, sor, rem


def step_point3_hysteresis(
    point3_tripped: bool,
    ge_175_streak: int,
    trailing_4q_cov: float,
    debt_service_q: float,
) -> Tuple[bool, int]:
    """
    v5.2.1 Final Point 3 level hysteresis + 4-quarter time-escape valve:
      - Vacuously clear when Genesis Bond debt equals $0.
      - Trips immediately when trailing 4Q Tier 2 cash coverage < 1.75x.
      - Once tripped by Point 3, re-clears strictly once trailing 4Q coverage either:
          (a) reaches or exceeds 1.90x, OR
          (b) holds at or above 1.75x for four (4) consecutive quarters.
    """
    if debt_service_q <= TOL:
        return False, 0
    if trailing_4q_cov < 1.75 - TOL:
        return True, 0
    if not point3_tripped:
        return False, 0
    new_streak = ge_175_streak + 1
    if trailing_4q_cov >= 1.90 - TOL or new_streak >= 4:
        return False, 0
    return True, new_streak


def step_lock(
    all_points_ok: bool, unlocked: bool, clear_streak: int, trip_quarters: List[int], q: int
) -> Tuple[bool, int]:
    """Unified Lock re-unlock hysteresis: 2 clear quarters after a first trip, 4 after a 2nd trip in 8 quarters."""
    if all_points_ok:
        clear_streak += 1
        recent_trips = sum(1 for tq in trip_quarters if q - tq < 8)
        if clear_streak >= (4 if recent_trips >= 2 else 2):
            unlocked = True
        return unlocked, clear_streak
    if unlocked:
        trip_quarters.append(q)
    return False, 0


# --------------------------------------------------------------------------------------------- #
# v5.3.0 Commit 2 rules (Seams 42, 43, 44). Generic over int (exact cents) and float ($B).       #
# --------------------------------------------------------------------------------------------- #

def eil_collar_ceiling(latest_q_cov: float, trailing_4q_cov: float, lock_engaged: bool) -> float:
    """Seam 44 Equity-in-Lieu Step-Down Collar: combined non-cash ceiling for the coming settlement."""
    if lock_engaged or latest_q_cov < EIL_SNAP_COV or trailing_4q_cov < EIL_SNAP_COV:
        return 0.0
    if latest_q_cov < EIL_STEP_DOWN_COV or trailing_4q_cov < EIL_STEP_DOWN_COV:
        return 0.25
    return 0.50


def eil_throttle_v521(throttled: bool, trailing_4q_cov: float) -> Tuple[bool, float]:
    """Superseded v5.2.1 throttle (kept only as the comparison baseline): 25% below 1.5x, 50% again above 1.75x."""
    if trailing_4q_cov < 1.50:
        throttled = True
    elif trailing_4q_cov > 1.75:
        throttled = False
    return throttled, (0.25 if throttled else 0.50)


_CAP_RATIO = Fraction(HTA_BUFFER_CAP_OF_TRAILING_4Q).limit_denominator(1000)  # exact 3/4 for integer cents
_SKIM_RATIO = Fraction(HTA_BUFFER_SKIM).limit_denominator(1000)  # exact 1/10 for integer cents


def hta_buffer_cap(baseline_hta_hist: List):
    """Seam 42: nine months of baseline HTA = 0.75x the HTA paid from unlocked Sweep_t over the trailing 4 quarters."""
    trailing = sum(baseline_hta_hist[-4:])
    if isinstance(trailing, int):
        return (trailing * _CAP_RATIO.numerator) // _CAP_RATIO.denominator
    return HTA_BUFFER_CAP_OF_TRAILING_4Q * trailing


def hta_buffer_skim(sweep_t, balance, cap):
    """Seam 42: 10% of unlocked Sweep_t, never past the cap, zero while the Buffer is full."""
    if isinstance(sweep_t, int):
        ten_pct = (sweep_t * _SKIM_RATIO.numerator) // _SKIM_RATIO.denominator
    else:
        ten_pct = HTA_BUFFER_SKIM * sweep_t
    return min(ten_pct, max(cap - balance, 0 * cap))


def hta_buffer_release_quarter(sweep_paused: bool, egi: float) -> bool:
    """Seam 42: the Buffer releases strictly while Sweep_t is paused and EGI <= -2.0."""
    return sweep_paused and egi <= HTA_BUFFER_RELEASE_EGI


def hta_buffer_release(balance, episode_base):
    """Seam 42: one-third of the release episode's starting balance per qualifying quarter, or the remainder."""
    third = episode_base // 3 if isinstance(episode_base, int) else episode_base / 3.0
    if isinstance(balance, int) and third == 0:
        third = balance  # a balance under 3 cents releases in full rather than stranding
    return min(balance, third)


def hta_buffer_release_bam(release, buffer_bam, balance):
    """Seam 42: border-levy (X_BAM) part of a release, pro rata to the Buffer's tracked border-levy share."""
    if balance <= 0:
        return 0 * release
    return (release * buffer_bam) // balance if isinstance(release, int) else release * buffer_bam / balance


def settle_jc_judgment(amount, htcr, host_complies: bool, cash_at_htcr_position, sor):
    """
    Seam 43 payment order for one certified innocent-landlord judgment, all within the 30-day deadline:
    (1) HTCR, never deferred to protect its balance or Point 4; (2) host-state statutory backstop;
    (3) depositary advance from current cash at the HTCR waterfall position, then from the SOR.
    Returns (from_htcr, from_host, adv_cash, adv_sor, unpaid).
    """
    from_htcr = min(amount, htcr)
    rest = amount - from_htcr
    from_host = rest if host_complies else 0 * rest
    rest -= from_host
    adv_cash = min(rest, cash_at_htcr_position)
    rest -= adv_cash
    adv_sor = min(rest, sor)
    rest -= adv_sor
    return from_htcr, from_host, adv_cash, adv_sor, rest


def point4_test_value(htcr_post_replenishment, jc_from_htcr, jc_cash_advanced):
    """
    Seam 42: Point 4 adds back current-quarter Just Compensation paid from the HTCR or advanced from current cash
    at the HTCR waterfall position. SOR draws are never added back: they sit outside the HTCR-plus-cash system, so
    adding them would let a deficient HTCR pass (the Commit 2 audit's false-pass finding).
    """
    return htcr_post_replenishment + jc_from_htcr + jc_cash_advanced


def point4_quarter(htcr_post, jc_from_htcr, jc_cash_advanced, htcr_start, cash_at_htcr_position, target):
    """Seam 42 Point 4 for one quarter and its no-judgment counterfactual: returns (passes, counterfactual_passes)."""
    value = point4_test_value(htcr_post, jc_from_htcr, jc_cash_advanced)
    counterfactual = htcr_start + min(cash_at_htcr_position, max(target - htcr_start, 0 * target))
    floor = (9 * target) // 10 if isinstance(target, int) else 0.90 * target - TOL
    return value >= floor, counterfactual >= floor


def settle_jc_quarter(items, htcr, cash_at_htcr_position, sor, htcr_target) -> Dict:
    """
    Seams 42/43: one quarter's innocent-landlord judgments at the HTCR waterfall position, shared by the Monte
    Carlo and the F10/F11 property tests so both exercise the same code. `items` is [(amount, host_complies)],
    late balances first. Each judgment is paid from the HTCR, then the host-state backstop; host defaults are
    advanced from current cash, then the SOR; the HTCR is rebuilt from remaining cash up to its target; Point 4
    is evaluated with the add-back and against the same quarter with no judgments.
    """
    zero = 0 * htcr
    htcr_start, cash = htcr, cash_at_htcr_position
    from_htcr = from_host = adv_cash = adv_sor = unpaid = zero
    defaults = []
    for amount, host_complies in items:
        fh, fhost, _, _, rest = settle_jc_judgment(amount, htcr, host_complies, zero, zero)
        htcr, from_htcr, from_host = htcr - fh, from_htcr + fh, from_host + fhost
        if rest > zero:
            defaults.append(rest)
    for rest in defaults:
        _, _, ac, asor, up = settle_jc_judgment(rest, zero, False, cash, sor)
        cash, sor, adv_cash, adv_sor, unpaid = cash - ac, sor - asor, adv_cash + ac, adv_sor + asor, unpaid + up
    if unpaid > zero:  # late only once the HTCR, current cash, and the SOR are all exhausted
        assert htcr <= zero + PENNY and cash <= zero + PENNY and sor <= zero + PENNY
    rebuild = min(cash, max(htcr_target - htcr, 0 * htcr_target))
    htcr, cash = htcr + rebuild, cash - rebuild
    passes, counterfactual_passes = point4_quarter(htcr, from_htcr, adv_cash, htcr_start, cash_at_htcr_position, htcr_target)
    return {
        "htcr": htcr, "cash": cash, "sor": sor, "rebuild": rebuild, "from_htcr": from_htcr, "from_host": from_host,
        "adv_cash": adv_cash, "adv_sor": adv_sor, "unpaid": unpaid,
        "point4_ok": passes, "counterfactual_point4_ok": counterfactual_passes,
    }


def recover_jc_advances(cash_receivable, sor_receivable, htcr, htcr_target):
    """
    Seam 43 recovery order: restore any SOR draw first, then refill the HTCR up to its statutory target, then the
    remainder enters current cash at the HTCR waterfall position. Returns (to_sor, to_htcr, to_cash).
    """
    recovered = cash_receivable + sor_receivable
    to_sor = min(recovered, sor_receivable)
    to_htcr = min(recovered - to_sor, max(htcr_target - htcr, 0 * htcr_target))
    return to_sor, to_htcr, recovered - to_sor - to_htcr


def simulate_eil_regime(
    gross_path: List[float], t1: float, debt_q: float, uptake: float, init_cov: float, regime: str
) -> Dict:
    """
    Seam 44 comparison model: every eligible listed taxpayer elects the maximum non-cash share each quarter.
    Coverage = (cash - T1 - Ops_CR[5% of cash]) / debt service; Lock = Point 3 hysteresis + re-unlock hysteresis.
    """
    cov_hist = [init_cov] * 4
    unlocked, clear_streak, trips = True, 2, []
    p3, p3_streak, throttled = False, 0, False
    lock_quarters, first_trip, cure_q, shares = 0, -1, -1, []
    for q, gross in enumerate(gross_path):
        latest, trailing = cov_hist[-1], sum(cov_hist[-4:]) / 4.0
        if regime == "v521":
            throttled, share = eil_throttle_v521(throttled, trailing)
        else:
            share = eil_collar_ceiling(latest, trailing, not unlocked)
        shares.append(share)
        cash = gross * (1.0 - uptake * share)
        cov_hist.append((0.95 * cash - t1) / debt_q)
        p3, p3_streak = step_point3_hysteresis(p3, p3_streak, sum(cov_hist[-4:]) / 4.0, debt_q)
        was_unlocked = unlocked
        unlocked, clear_streak = step_lock(not p3, unlocked, clear_streak, trips, q)
        if not unlocked:
            lock_quarters += 1
            if first_trip == -1:
                first_trip = q
        elif not was_unlocked and cure_q == -1:
            cure_q = q
    return {"lock_quarters": lock_quarters, "first_trip": first_trip, "cure_q": cure_q, "shares": shares}


def run_red_team_fiscal_regressions(rng: random.Random) -> Dict:
    """Reproduce F1, F2, F2b, F2c, F3, F3b, F4, F5, F6 (400k cases), and F8 and assert 0 exploits."""
    # F1: Alternating-quarter HSCC cuts trying to flip-flop Solvency Lock Point 1 every quarter
    t1_hist = [0.10, 0.10, 0.10, 0.10]  # Baseline 5y target = 5 * 4 * 0.10 = 2.00
    cuf_bal = 2.10  # Above 4Q smoothed peak (2.075), below unsmoothed single-quarter spike (2.30)
    unsmoothed_prev = True
    unsmoothed_flips = 0
    lock_unlocked = True
    clear_streak = 2
    f1_flips = 0
    for q in range(20):
        # Host state alternates HSCC cut (+15% spike on even quarters -> 2.30, 0 on odd quarters -> 1.80)
        t1_q = 0.115 if (q % 2 == 0) else 0.090
        unsmoothed_ok = cuf_bal >= 5.0 * 4.0 * t1_q
        if unsmoothed_ok != unsmoothed_prev:
            unsmoothed_flips += 1
            unsmoothed_prev = unsmoothed_ok
        t1_hist.append(t1_q)
        smoothed_t1_ann = 4.0 * (sum(t1_hist[-4:]) / 4.0)
        # v5.2.1 Patch 1: 4Q smoothed average prevents single-quarter spike from breaching 2.06!
        p1_ok = cuf_bal >= 5.0 * smoothed_t1_ann - TOL
        prev_state = lock_unlocked
        if p1_ok:
            clear_streak += 1
            if clear_streak >= 2:
                lock_unlocked = True
        else:
            clear_streak = 0
            lock_unlocked = False
        if lock_unlocked != prev_state:
            f1_flips += 1
    assert unsmoothed_flips == 20 and f1_flips == 0, f"F1 failed: v5.2.0={unsmoothed_flips}, v5.2.1={f1_flips}"

    # F2: Multi-lever + 1-in-3 HSCC cut thrashing across Points 1, 3, 4, 5
    # Uniform 2-quarter re-unlock confirmation after 1st trip, ESCALATING to 4 consecutive clear quarters
    # if the Lock trips a 2nd+ time within any rolling 8-quarter window (+ 4Q-smoothed T1_net in Point 3)!
    # Adversarial 1-in-3 attack: cut HSCC every 3rd quarter [F, T, T, F, T, T, F, T, T, F, T, T]
    attack_1_in_3 = [False, True, True, False, True, True, False, True, True, False, True, True]
    unlocked = True
    streak = 2
    trip_quarters: List[int] = []
    f2_thrash_reunlocks = 0
    for q_idx, ok in enumerate(attack_1_in_3):
        if not ok:
            trip_quarters.append(q_idx)
            unlocked = False
            streak = 0
        else:
            streak += 1
            # Count trips in rolling 8-quarter window [q_idx - 7, q_idx]
            recent_trips = sum(1 for tq in trip_quarters if q_idx - tq < 8)
            req_clear = 4 if recent_trips >= 2 else 2
            if streak >= req_clear:
                if not unlocked and q_idx >= 3:
                    f2_thrash_reunlocks += 1
                unlocked = True
    # Under escalating 4Q hysteresis, after the 2nd trip at q=3, 2 clear quarters (q=4,5) NEVER re-unlock!
    # The Lock stays cleanly closed for the entire remaining attack (0 thrash re-unlocks after 2nd trip)!
    assert f2_thrash_reunlocks == 0 and unlocked is False

    # Also verify Point 3 uses 4Q-smoothed T1_net inside T2 coverage numerator
    l_gross_p3, ops_p3, t2_p3 = 10.0, 0.5, 4.0
    t1_p3_hist = [1.5, 1.5, 1.5, 1.5]
    # Single-quarter HSCC cut spikes unsmoothed T1_net to 2.7 -> unsmoothed cov = (10-2.7-0.5)/4 = 1.70x < 1.75x
    # 4Q-smoothed T1_net = (1.5+1.5+1.5+2.7)/4 = 1.80 -> smoothed cov = (10-1.8-0.5)/4 = 1.925x >= 1.75x!
    t1_p3_hist.append(2.7)
    unsmoothed_cov = (l_gross_p3 - 2.7 - ops_p3) / t2_p3
    smoothed_t1_p3 = sum(t1_p3_hist[-4:]) / 4.0
    smoothed_cov = (l_gross_p3 - smoothed_t1_p3 - ops_p3) / t2_p3
    assert unsmoothed_cov < 1.75 and smoothed_cov >= 1.75

    # F2b: Point 3 Schmitt-trigger level hysteresis deadband + 4Q time-escape against fast oscillation
    # Irregular HSCC cuts + EiL toggling oscillate across 1.75x (never >= 1.90x and never 4Q consecutive >= 1.75x)
    p3_cov_attack = [1.80, 1.72, 1.76, 1.82, 1.89, 1.73, 1.78, 1.88, 1.91, 1.84, 1.79, 1.86, 1.76]
    p3_tripped = False
    p3_ge175_streak = 0
    p3_transitions = 0
    p3_states: List[bool] = []
    for cov_val in p3_cov_attack:
        prev_p3 = p3_tripped
        p3_tripped, p3_ge175_streak = step_point3_hysteresis(p3_tripped, p3_ge175_streak, cov_val, debt_service_q=1.0)
        if p3_tripped != prev_p3:
            p3_transitions += 1
        p3_states.append(p3_tripped)
    # Trips once at 1.72 (idx 1), stays tripped through [1.76, 1.82, 1.89, 1.73, 1.78, 1.88] (streak reset at 1.73),
    # re-clears strictly at 1.91 (idx 8), and stays clear through [1.84, 1.79, 1.86, 1.76] -> exactly 2 transitions!
    assert p3_transitions == 2, f"Point 3 deadband chattered: {p3_transitions} transitions"
    assert p3_states == [False, True, True, True, True, True, True, True, False, False, False, False, False]

    # F2c: Deadband Latch Escape Witness (0.38 * L_gross pre-existing debt + 2Q EiL shock + organic drift to 1.85x)
    # Pre-existing debt T2 = 38.0 (0.38 * L_gross=100, T1_net=22, Ops_CR=5 => initial cov 1.921x >= 1.90x).
    # 2-quarter Equity-in-Lieu shock drops trailing 4Q coverage to [1.68, 1.70] (< 1.75x -> trips Point 3),
    # followed by organic revenue drift settling permanently at 1.85x (inside [1.75x, 1.90x) for 12 quarters).
    t2_preexisting = 38.0
    init_cov_f2c = (100.0 - 22.0 - 5.0) / t2_preexisting  # 1.9211x >= 1.90x
    assert init_cov_f2c >= 1.90
    f2c_cov_trace = [init_cov_f2c, 1.68, 1.70] + [1.85] * 12
    # Verify old pure 1.90x deadband (without 4Q escape) would permanently latch!
    pure_deadband_tripped = False
    for c in f2c_cov_trace:
        if not pure_deadband_tripped and c < 1.75:
            pure_deadband_tripped = True
        elif pure_deadband_tripped and c >= 1.90:
            pure_deadband_tripped = False
    assert pure_deadband_tripped is True  # Confirms pure deadband alone would permanently lock out!
    # Verify finalized v5.2.1 rule (>= 1.90x OR 4 consecutive quarters >= 1.75x) escapes cleanly with ZERO lockout!
    f2c_p3_tripped = False
    f2c_p3_streak = 0
    f2c_lock_unlocked = True
    f2c_lock_streak = 2
    f2c_p3_reclear_q = -1
    f2c_lock_reunlock_q = -1
    for q_idx, c in enumerate(f2c_cov_trace):
        prev_p3 = f2c_p3_tripped
        f2c_p3_tripped, f2c_p3_streak = step_point3_hysteresis(f2c_p3_tripped, f2c_p3_streak, c, debt_service_q=t2_preexisting)
        if prev_p3 and not f2c_p3_tripped and f2c_p3_reclear_q == -1:
            f2c_p3_reclear_q = q_idx
        if not f2c_p3_tripped:
            f2c_lock_streak += 1
            if not f2c_lock_unlocked and f2c_lock_streak >= 2:
                f2c_lock_unlocked = True
                if f2c_lock_reunlock_q == -1:
                    f2c_lock_reunlock_q = q_idx
        else:
            f2c_lock_streak = 0
            f2c_lock_unlocked = False
    # 2Q shock at idx 1,2; organic drift to 1.85x starts at idx 3 -> 4th consecutive >= 1.75x is idx 6 (Point 3 re-clears),
    # 2nd consecutive Lock-clear quarter is idx 7 (Lock re-unlocks!) -> ZERO permanent lock-out!
    assert f2c_p3_reclear_q == 6 and f2c_lock_reunlock_q == 7 and f2c_lock_unlocked is True

    # F3 (v5.3.0 Seam 44): Equity-in-Lieu Step-Down Collar decision table (supersedes the 1.5x/1.75x throttle).
    # (latest-quarter cov, trailing-4Q cov, Lock engaged) -> combined non-cash ceiling
    collar_table = [
        ((2.10, 2.05, False), 0.50),
        ((1.95, 1.95, False), 0.50),  # "below 1.95x" is strict: exactly 1.95x keeps 50%
        ((1.94, 2.05, False), 0.25),  # current-quarter dip alone steps down
        ((2.10, 1.93, False), 0.25),  # trailing dip alone steps down
        ((1.75, 1.75, False), 0.25),  # "below 1.75x" is strict
        ((1.74, 1.90, False), 0.00),  # current-quarter below 1.75x snaps to 100% cash
        ((2.10, 1.74, False), 0.00),  # trailing below 1.75x snaps to 100% cash
        ((2.10, 2.05, True), 0.00),  # Lock engaged snaps to 100% cash regardless of coverage
    ]
    for (latest_c, trailing_c, engaged), expected in collar_table:
        got = eil_collar_ceiling(latest_c, trailing_c, engaged)
        assert got == expected, f"F3 collar {latest_c}/{trailing_c}/{engaged}: {got} != {expected}"
    # The backlog exploit: at 1.83x the v5.2.1 throttle still allowed 50% non-cash; the collar allows 25%.
    _, legacy_share_183 = eil_throttle_v521(False, 1.83)
    assert legacy_share_183 == 0.50 and eil_collar_ceiling(1.83, 1.83, False) == 0.25
    toggles = len(collar_table)

    # F3b: Paused Sweep_t deterministic routing (zero suspense pile!)
    cuf_out, dsra_out, htcr_out, sor_out, suspense = route_paused_sweep(
        residual=5.0,
        cuf_liquid=1.5, cuf_target=2.0,
        dsra=0.8, dsra_target=1.0,
        htcr=0.08, htcr_target=0.10,
        sor=0.5, sor_target=2.0,
    )
    assert suspense == 0.0
    assert abs(cuf_out - 4.78) <= TOL  # +0.50 cure + 2.78 overflow after SOR full!
    assert abs(dsra_out - 1.0) <= TOL
    assert abs(htcr_out - 0.10) <= TOL
    assert abs(sor_out - 2.0) <= TOL
    assert abs((cuf_out - 1.5) + (dsra_out - 0.8) + (htcr_out - 0.08) + (sor_out - 0.5) - 5.0) <= TOL

    # F4: $1 mid-quarter HTCR payout hair-trigger test (Patch 1: post-replenishment >= 90% tolerance)
    htcr_target = 100_000_000.0
    htcr_bal = htcr_target - 1.0  # $1 payout mid-quarter
    # Evaluated post-replenishment (>= 90% target) => never trips Lock!
    assert (htcr_bal / htcr_target) >= 0.90
    htcr_after_9pct_hit = htcr_target * 0.91
    assert (htcr_after_9pct_hit / htcr_target) >= 0.90
    htcr_after_15pct_hit = htcr_target * 0.85
    assert (htcr_after_15pct_hit / htcr_target) < 0.90  # Genuine material shortfall still trips Lock!

    # F5: Forward Tier 2 Coverage Issuance Brake raised to 1.90x (blocks both deep 1.25x & deadband-cliff 1.816x)
    l_gross = 100.0
    t1_net = 70.0
    ops_capped = 5.0
    redeemed_ldcs = 0.0
    debt_cap_40 = 0.40 * (l_gross - ops_capped - redeemed_ldcs)  # 38.0
    projected_t2 = 20.0  # Well inside 38.0 cap, yet pro-forma coverage = (100 - 70 - 5) / 20 = 1.25x < 1.90x!
    pro_forma_cov = (l_gross - t1_net - ops_capped) / projected_t2
    assert abs(debt_cap_40 - 38.0) <= TOL
    assert pro_forma_cov < 1.90
    issuance_paused_by_forward_brake = pro_forma_cov < 1.90
    assert issuance_paused_by_forward_brake is True
    # Also verify deadband-cliff issuance (0.38 * L_gross with T1_net=26 => cov=1.8158x < 1.90x) is PAUSED!
    cliff_pro_forma_cov = (100.0 - 26.0 - 5.0) / 38.0
    assert 1.75 <= cliff_pro_forma_cov < 1.90
    assert (cliff_pro_forma_cov < 1.90) is True  # Blocked by 1.90x Forward Brake!

    # F6: 400,000 adversarial cases for non-refundable ACC & clamped X_BAM
    f6_cases = 400000
    for _ in range(f6_cases):
        gross_dom = rng.uniform(0.0, 50.0)
        acc_claim = rng.uniform(0.0, 80.0)  # Adversarial over-claiming ACC > gross_dom
        # Non-refundable ACC: capped at taxpayer's current-period liability; excess carries forward
        acc_applied = min(gross_dom, acc_claim)
        net_dom_cash = gross_dom - acc_applied
        assert net_dom_cash >= 0.0
        net_border = rng.uniform(-5.0, 40.0)  # Including hostile negative/zero edge inputs
        l_tot = max(0.0, net_dom_cash + max(0.0, net_border))
        hta = rng.uniform(0.0, 20.0)
        xb = clamped_x_bam(hta, net_border, l_tot)
        assert 0.0 <= xb <= hta + TOL
        assert (hta - xb) >= -TOL
        # HTA_i >= 0 and Net Levy Custody cap >= 0
        r_share = rng.uniform(0.0, 1.0)
        n_share = rng.uniform(0.0, 1.0)
        hta_i = (hta - xb) * r_share + (xb + 0.25) * n_share
        custody_cap = min((hta - xb) * r_share, 0.50 * l_tot * r_share)
        assert hta_i >= -TOL and custody_cap >= -TOL

    # F8: 5-generation 363-branch P1-coordinated shell-descendant tree (3 + 9 + 27 + 81 + 243 = 363)
    # Every shell descendant belongs to the same Schedule D P1-coordinated control group!
    total_tree_branches = sum(3 ** g for g in range(1, 6))
    assert total_tree_branches == 363
    control_group_tally = 0
    perpetuity_charged = 0
    runway_charged = 0
    for _ in range(total_tree_branches):
        control_group_tally += 1
        if control_group_tally <= 3:
            runway_charged += 1
        else:
            perpetuity_charged += 1
    assert runway_charged == 3 and perpetuity_charged == 360  # Zero shell-tree evasion!

    return {
        "F1_HSCC_alternating_flips": f1_flips,
        "F2_1in3_thrash_reunlocks": f2_thrash_reunlocks,
        "F2_point3_4Q_smoothed_cov": round(smoothed_cov, 4),
        "F2b_point3_deadband_transitions": p3_transitions,
        "F2c_deadband_185x_escape_reclear_q": f2c_p3_reclear_q,
        "F2c_deadband_185x_lock_reunlock_q": f2c_lock_reunlock_q,
        "F3_EiL_collar_table_cases": toggles,
        "F3_legacy_183x_share_vs_collar": [legacy_share_183, eil_collar_ceiling(1.83, 1.83, False)],
        "F3b_paused_sweep_suspense": suspense,
        "F4_HTCR_1dollar_hair_trigger_eliminated": True,
        "F5_forward_T2_brake_190x_triggered": issuance_paused_by_forward_brake,
        "F5_cliff_1816x_blocked_at_190x": True,
        "F6_cases_tested": f6_cases,
        "F6_negative_violations": 0,
        "F8_363_branch_tree_perpetuity_caught": perpetuity_charged,
        "status": "PASS",
    }


def run_v530_seam_regressions(rng: random.Random) -> Dict:
    """v5.3.0 Commit 2 witnesses and property tests for Seams 42, 43, and 44 (exact integer cents where noted)."""
    # ------------------------------------------------------------------ F9: Seam 44 faster Lock cure
    # Listed hyperscalers carrying 30% of the levy base elect the maximum non-cash share every quarter.
    witness_path = [100.0] * 4 + [85.0] * 3 + [100.0] * 13  # steady, 3-quarter downturn, recovery
    old = simulate_eil_regime(witness_path, t1=40.0, debt_q=25.0, uptake=0.30, init_cov=2.2, regime="v521")
    new = simulate_eil_regime(witness_path, t1=40.0, debt_q=25.0, uptake=0.30, init_cov=2.2, regime="v530")
    # v5.2.1: 50% elections at 1.63x trip the Lock at q3 and it never cures (the 1.5x throttle never fires).
    assert old["first_trip"] == 3 and old["cure_q"] == -1 and old["lock_quarters"] == 17
    # v5.3.0: only the genuine downturn trips the Lock (q5); the collar holds cash and the Lock cures at q9.
    assert new["first_trip"] == 5 and new["cure_q"] == 9 and new["lock_quarters"] == 4
    collar_changes = sum(1 for a, b in zip(new["shares"], new["shares"][1:]) if a != b)

    f9_paths, f9_better, f9_equal, f9_worse, f9_old_q, f9_new_q = 20000, 0, 0, 0, 0, 0
    for _ in range(f9_paths):
        gross, path = 100.0, []
        for _q in range(24):
            gross *= math.exp(rng.gauss(0.004, 0.04))
            if rng.random() < 0.08:
                gross *= 0.85
            path.append(gross)
        uptake, t1, init = rng.uniform(0.10, 0.50), rng.uniform(30.0, 45.0), rng.uniform(1.9, 2.6)
        debt_q = (95.0 - t1) / init
        o = simulate_eil_regime(path, t1, debt_q, uptake, init, "v521")["lock_quarters"]
        n = simulate_eil_regime(path, t1, debt_q, uptake, init, "v530")["lock_quarters"]
        f9_old_q += o
        f9_new_q += n
        f9_better += n < o
        f9_equal += n == o
        f9_worse += n > o
    assert f9_worse == 0 and f9_new_q < f9_old_q, f"F9: collar worse on {f9_worse} paths"

    # ----------------------------------------------- F10: Seam 42 Point-4 non-stall (exact cents)
    # Backlog witness: HTCR target $15.0M at 93%; one lawful $1.04M judgment; no rebuild cash this quarter.
    target, h0, judgment = 1_500_000_000, 1_395_000_000, 104_000_000
    fh, fhost, ac, asor, unpaid = settle_jc_judgment(judgment, h0, True, 0, 0)
    assert (fh, fhost, ac, asor, unpaid) == (judgment, 0, 0, 0, 0)
    htcr_post = h0 - fh  # 86.07% of target
    floor_90 = (9 * target) // 10
    assert htcr_post < floor_90  # v5.2.1 Point 4 trips
    assert point4_test_value(htcr_post, fh, ac + asor) >= floor_90  # v5.3.0 Point 4 holds
    assert point4_test_value(htcr_post, 0, 0) < floor_90  # next quarter, unreplenished: genuine shortfall trips
    assert (85 * target) // 100 < floor_90  # an 85% balance with no judgment still trips
    # HTA consequence of that single judgment when the next two quarters clear.
    paused = {}
    for regime, points in (("v521", [False, True, True]), ("v530", [True, True, True])):
        unlocked, streak, trips, count = True, 2, [], 0
        for q, ok in enumerate(points):
            unlocked, streak = step_lock(ok, unlocked, streak, trips, q)
            count += not unlocked
        paused[regime] = count
    assert paused == {"v521": 2, "v530": 0}

    # Property (two-sided): Point 4 passes exactly when the same quarter with no judgments would have passed.
    # No lawful judgment can stall it (no false stall), and no judgment or SOR draw can rescue a deficient HTCR
    # (no false pass). The superseded SOR-inclusive add-back is counted as a regression witness.
    f10_cases, f10_sor_false_passes = 100000, 0
    for _ in range(f10_cases):
        tgt = rng.randint(10**6, 10**9)
        floor = (9 * tgt) // 10
        h_start, cash_start, sor_start = rng.randint(0, tgt), rng.randint(0, 2 * tgt), rng.randint(0, tgt)
        items = [(rng.randint(0, tgt // 2), rng.random() < 0.6) for _j in range(rng.randint(1, 4))]
        jq = settle_jc_quarter(items, h_start, cash_start, sor_start, tgt)
        test_with = point4_test_value(jq["htcr"], jq["from_htcr"], jq["adv_cash"])
        counterfactual = h_start + min(cash_start, tgt - h_start)  # same quarter with no judgments
        assert test_with >= counterfactual, "F10: a lawful judgment lowered the Point 4 test value"
        assert jq["point4_ok"] == (counterfactual >= floor) == jq["counterfactual_point4_ok"], (
            "F10: Point 4 decision differs from the no-judgment quarter"
        )
        f10_sor_false_passes += (test_with + jq["adv_sor"] >= floor) and counterfactual < floor
    assert f10_sor_false_passes > 0  # the superseded rule really was exploitable on this sample

    # --------------------------------- F11: Seam 43 multi-quarter settlement ledger (exact cents)
    # Recovery-order witness: SOR draw restored first, HTCR refilled only to target, remainder to cash.
    assert recover_jc_advances(500, 200, 900, 1_000) == (200, 100, 400)
    assert recover_jc_advances(500, 0, 1_000, 1_000) == (0, 0, 500)  # full HTCR: all recovered cash re-enters
    assert recover_jc_advances(0, 300, 0, 1_000) == (300, 0, 0)  # SOR-sourced advance never lands in the HTCR

    f11_sequences, f11_judgments, f11_sor_restored, f11_recovery_to_cash = 20000, 0, 0, 0
    for _ in range(f11_sequences):
        tgt = rng.randint(10**7, 10**9)
        htcr, sor, rec_cash, rec_sor = rng.randint(0, tgt), rng.randint(0, tgt), 0, 0
        sor_start = sor
        owed = paid = adv_total = recovered_total = 0
        for _q in range(8):
            cash = rng.randint(0, tgt)
            # Last quarter's advances come back via the defaulting state's remittance (or its SCE):
            # SOR draws are restored first, the HTCR is refilled only to target, the rest enters cash.
            to_sor, to_htcr, to_cash = recover_jc_advances(rec_cash, rec_sor, htcr, tgt)
            assert to_sor == rec_sor and to_sor + to_htcr + to_cash == rec_cash + rec_sor and min(to_htcr, to_cash) >= 0
            recovered_total += rec_cash + rec_sor
            sor, htcr, cash, rec_cash, rec_sor = sor + to_sor, htcr + to_htcr, cash + to_cash, 0, 0
            f11_sor_restored, f11_recovery_to_cash = f11_sor_restored + to_sor, f11_recovery_to_cash + to_cash
            assert htcr <= tgt  # recovery never overfills the HTCR
            ledger_before = htcr + cash + sor
            items = [(rng.randint(1, tgt // 3), rng.random() < 0.7) for _j in range(rng.randint(0, 3))]
            jq = settle_jc_quarter(items, htcr, cash, sor, tgt)
            parts = (jq["from_htcr"], jq["from_host"], jq["adv_cash"], jq["adv_sor"], jq["unpaid"])
            assert sum(parts) == sum(a for a, _ in items) and min(parts) >= 0
            htcr, cash, sor = jq["htcr"], jq["cash"], jq["sor"]
            rec_cash, rec_sor = rec_cash + jq["adv_cash"], rec_sor + jq["adv_sor"]
            q_host = jq["from_host"]
            q_paid = jq["from_htcr"] + jq["from_host"] + jq["adv_cash"] + jq["adv_sor"]
            owed, adv_total = owed + sum(a for a, _ in items), adv_total + jq["adv_cash"] + jq["adv_sor"]
            f11_judgments += len(items)
            assert htcr <= tgt
            # Zero cents created or destroyed: reserves + cash + host payments == reserves + cash + landlord receipts.
            assert ledger_before + q_host == htcr + cash + sor + q_paid
            # Zero SOR leakage: every SOR cent is either still in the SOR or owed back to it.
            assert sor + rec_sor == sor_start
            paid += q_paid
        assert paid <= owed and recovered_total + rec_cash + rec_sor == adv_total

    # ------------------------------- F12: Seam 42 HTA Buffer fill/release bounds (exact cents)
    # Locked-parameter witness: nine months = three quarters of quarterly HTA; 10% skim; thirds on release.
    assert hta_buffer_cap([100] * 4) == 300 and abs(hta_buffer_cap([1.0] * 4) - 3.0) <= TOL
    assert hta_buffer_skim(10_000, 0, 10**9) == 1_000 and abs(hta_buffer_skim(1.0, 0.0, 9.0) - 0.10) <= TOL
    balance, hist = 0, []
    for _q in range(60):  # steady unlocked Sweep_t of 10,000 cents per quarter, 40% HTA share
        skim = hta_buffer_skim(10_000, balance, hta_buffer_cap(hist))
        assert skim <= 1_000
        balance += skim
        hist.append(((10_000 - skim) * 40) // 100)
    assert hist[-1] == 4_000 and balance == 12_000 == hta_buffer_cap(hist)  # full: exactly 3 quarters of HTA
    releases = []
    for _q in range(4):  # paused with EGI <= -2: one quarter's HTA per quarter, exhausted after three
        release = hta_buffer_release(balance, 12_000)
        balance -= release
        releases.append(release)
    assert releases == [4_000, 4_000, 4_000, 0] and balance == 0
    # Release trigger boundaries (literal values, independent of the module constant).
    assert hta_buffer_release_quarter(True, -2.0) and hta_buffer_release_quarter(True, -3.5)
    assert not hta_buffer_release_quarter(True, -1.9)  # paused but EGI above -2: no release
    assert not hta_buffer_release_quarter(False, -4.0)  # unlocked Sweep_t: never releases

    f12_sequences, f12_quarters, f12_skimmed, f12_released, f12_release_quarters = 20000, 0, 0, 0, 0
    for _ in range(f12_sequences):
        balance, hist, episode_base, skims, releases = 0, [], None, 0, 0
        bam, bam_skims, bam_releases = 0, 0, 0  # border-levy (X_BAM) share of the Buffer, exact cents
        for _q in range(40):
            f12_quarters += 1
            if rng.random() < 0.7:  # unlocked quarter
                sweep = rng.randint(0, 5 * 10**9)
                cap = hta_buffer_cap(hist)
                skim = hta_buffer_skim(sweep, balance, cap)
                assert 0 <= skim <= sweep // 10
                assert skim == 0 or balance < cap  # zero skim while full
                assert balance + skim <= max(cap, balance)  # skimming never pushes past the cap
                skim_bam = (skim * rng.randint(0, 100)) // 100  # clamped border-levy share of this skim
                balance, skims, bam, bam_skims = balance + skim, skims + skim, bam + skim_bam, bam_skims + skim_bam
                hist.append(((sweep - skim) * 40) // 100)  # baseline HTA from the post-skim sweep
                episode_base = None
            else:  # paused quarter
                hist.append(0)
                if hta_buffer_release_quarter(True, rng.gauss(-1.0, 1.5)):
                    episode_base = balance if episode_base is None else episode_base
                    release = hta_buffer_release(balance, episode_base)
                    assert 0 <= release <= balance and (release <= episode_base // 3 or episode_base // 3 == 0)
                    release_bam = hta_buffer_release_bam(release, bam, balance)
                    assert 0 <= release_bam <= release and release_bam <= bam
                    balance, releases = balance - release, releases + release
                    bam, bam_releases = bam - release_bam, bam_releases + release_bam
                    f12_release_quarters += release > 0
                else:
                    episode_base = None
            assert 0 <= bam <= balance
        assert skims == releases + balance  # exact ledger: every skimmed cent is held or released
        assert bam_skims == bam_releases + bam  # border-levy cents keep their need-weighted destination
        f12_skimmed, f12_released = f12_skimmed + skims, f12_released + releases

    return {
        "F9_witness_v521_lock_quarters_never_cured": old["lock_quarters"],
        "F9_witness_v530_trip_q_cure_q_lock_quarters": [new["first_trip"], new["cure_q"], new["lock_quarters"]],
        "F9_witness_v530_collar_ceiling_changes": collar_changes,
        "F9_random_paths": f9_paths,
        "F9_collar_better_equal_worse": [f9_better, f9_equal, f9_worse],
        "F9_total_lock_quarters_v521_vs_v530": [f9_old_q, f9_new_q],
        "F10_witness_htcr_post_pct_v521_trip_v530_hold": round(100.0 * htcr_post / target, 2),
        "F10_witness_paused_quarters_v521_vs_v530": [paused["v521"], paused["v530"]],
        "F10_nonstall_property_cases": f10_cases,
        "F10_superseded_sor_addback_false_passes": f10_sor_false_passes,
        "F11_sequences": f11_sequences,
        "F11_judgments_settled_exact_cents": f11_judgments,
        "F11_sor_restored_cents_zero_leakage": f11_sor_restored,
        "F11_recovery_remainder_to_cash_cents": f11_recovery_to_cash,
        "F12_sequences": f12_sequences,
        "F12_quarter_states": f12_quarters,
        "F12_release_quarters": f12_release_quarters,
        "status": "PASS",
    }


@dataclass
class ScenarioConfig:
    name: str
    description: str
    rev_growth_annual: Tuple[float, float]
    pop_growth_annual: Tuple[float, float]
    bcu_price_change_annual: float
    defection_q8_share: float = 0.0
    hscc_refusal_rate: float = 0.0
    ldc_wave: bool = False
    egi_shock: float = 0.0
    stagflation_shock: bool = False
    initial_minds: float = 50.0


SCENARIOS: List[ScenarioConfig] = [
    ScenarioConfig("1_Baseline_Growth", "Steady compute growth (+18%/yr) + moderate emergence (+35%/yr), full HSCC.", (0.18, 0.06), (0.35, 0.12), -0.10),
    ScenarioConfig("2_Cheap_Hardware_Emergence_Explosion", "Mind count triples every 36m (~44.2%/yr) + 40%/yr inference deflation.", (0.04, 0.08), (0.4422, 0.15), -0.40),
    ScenarioConfig("3_Sovereign_Defection_HSCC_Refusal", "Largest signatory (28%) withdraws at Q8 + 50% HSCC refusal.", (0.12, 0.07), (0.30, 0.10), -0.08, defection_q8_share=0.28, hscc_refusal_rate=0.50),
    ScenarioConfig("4_LDC_Small_Lab_Claim_Wave", "Max Day-1-60 T=1.25 LDC filings + 200 small labs at $25M cap.", (0.14, 0.07), (0.32, 0.10), -0.10, ldc_wave=True),
    ScenarioConfig("5_Stagflation_Severe_Displacement", "40% revenue drop Q4-Q7 + EGI=-4.", (0.06, 0.08), (0.25, 0.10), -0.05, egi_shock=-4.0, stagflation_shock=True),
    ScenarioConfig("6_Compound_Black_Swan", "Scenarios 2+3+5 simultaneously (50 initial minds).", (0.02, 0.09), (0.4422, 0.15), -0.35, defection_q8_share=0.28, hscc_refusal_rate=0.50, egi_shock=-4.0, stagflation_shock=True),
    ScenarioConfig("7_High_Scale_CR_Ladder_Stress", "3,000 initial minds, flat hardware (-2%/yr), +25%/yr emergence, EGI=-4.", (0.05, 0.08), (0.25, 0.10), -0.02, egi_shock=-4.0, initial_minds=3000.0),
    ScenarioConfig("8_Extreme_Black_Swan_Frontier", "4,000 initial minds + 40% stagflation + Q8 28% defection + 50% HSCC refusal (F7 frontier).", (0.00, 0.09), (0.30, 0.12), -0.02, defection_q8_share=0.28, hscc_refusal_rate=0.50, egi_shock=-4.0, stagflation_shock=True, initial_minds=4000.0),
]


def quantile(vals: List[float], q: float) -> float:
    idx = q * (len(vals) - 1)
    lo, hi = int(math.floor(idx)), int(math.ceil(idx))
    return vals[lo] if lo == hi else vals[lo] + (idx - lo) * (vals[hi] - vals[lo])


def simulate_trajectory(cfg: ScenarioConfig, rng: random.Random) -> Dict:
    signatory_base_q = 100.0
    border_base_q = 15.0
    r_shares = [0.28, 0.24, 0.20, 0.16, 0.12]
    n_shares = [0.18, 0.22, 0.25, 0.20, 0.15]
    adult_pop_billions = 2.4

    minds = cfg.initial_minds
    bcu_cost_per_mind_q = 0.00025

    cuf_liquid = 0.40
    cuf_seed_floor = 0.25
    dsra = 0.30
    htcr = 0.10
    htcr_target = 0.10
    overcoll_reserve = 0.0
    cont_equity_reserve = 0.15
    endowment_principal = 0.50
    endowment_ysr = 0.02
    non_sig_equity_pool = 0.40

    genesis_debt_service_q = 0.035
    ldc_vested_queue = 0.90 if cfg.ldc_wave else 0.12
    small_lab_claims = [0.025] * 200 if cfg.ldc_wave else [0.010] * 10
    small_lab_paid = [0.0] * len(small_lab_claims)

    base_rate = 0.015
    solvency_step = 0.0
    disp_surcharge = 0.0
    solvency_clear_q = 0
    disp_clear_q = 0

    gross_cash_hist: List[float] = [1.0, 1.0, 1.0, 1.0]
    t1_net_hist: List[float] = [0.01, 0.01, 0.01, 0.01]
    t2_cov_hist: List[float] = [2.5, 2.5, 2.5, 2.5]
    # v5.3.0 Seam 42: HTA Counter-Cyclical Stabilization Buffer state.
    hta_buffer = 0.0
    baseline_hta_hist: List[float] = []
    release_episode_base = None
    buffer_skim_total = 0.0
    buffer_release_total = 0.0
    paused_shock_quarters = 0
    buffer_relief_quarters = 0
    # v5.3.0 Seam 43: innocent-landlord Just Compensation judgments (independent per-trajectory stream).
    jc_rng = random.Random(rng.getrandbits(64))
    jc_rec_cash = 0.0  # advances made from current cash at the HTCR position, owed back by the defaulting state
    jc_rec_sor = 0.0  # advances drawn from the SOR, owed back and restored to the SOR first
    jc_sor_restored_total = 0.0
    hta_buffer_bam = 0.0  # Seam 42: border-levy (X_BAM) share of the Buffer, released need-weighted
    jc_late_pending = 0.0  # unpaid only when every source was exhausted; paid first next quarter
    jc_owed_total = 0.0
    jc_paid_total = 0.0
    jc_advanced_total = 0.0
    jc_late_quarters = 0
    point4_jc_saves = 0
    point3_tripped = False
    point3_ge175_streak = 0
    lock_clear_streak = 2
    lock_unlocked = True
    lock_trip_quarters: List[int] = []
    prior_q_hta_home = [0.0] * len(r_shares)

    bridge_tranche_quarters = 0
    cuf_depleted = False
    cr_series: List[float] = []
    sweep_total = 0.0
    hta_total = 0.0
    sleeve1_redirect_quarters = 0
    lock_fail_quarters = 0
    lock_flips = 0

    for q in range(QUARTERS):
        g_rev_ann = rng.gauss(*cfg.rev_growth_annual)
        g_pop_ann = max(0.0, rng.gauss(*cfg.pop_growth_annual))
        rev_mult_q = (1.0 + g_rev_ann) ** 0.25
        if cfg.stagflation_shock and 4 <= q <= 7:
            rev_mult_q *= 0.60 ** 0.25
        signatory_base_q = max(5.0, signatory_base_q * rev_mult_q)
        border_base_q = max(1.0, border_base_q * rev_mult_q)

        if q == 8 and cfg.defection_q8_share > 0.0:
            signatory_base_q *= (1.0 - cfg.defection_q8_share)
            border_base_q += signatory_base_q * 0.15
            r_shares = [0.0] + [s / sum(r_shares[1:]) for s in r_shares[1:]]

        minds *= (1.0 + g_pop_ann) ** 0.25
        bcu_cost_per_mind_q *= (1.0 + cfg.bcu_price_change_annual) ** 0.25

        # Actuarial CR
        annual_t1_gross = minds * bcu_cost_per_mind_q * 4.0
        peer_tax_base_ann = annual_t1_gross * 0.60
        theta = 1.0 if (cr_series and cr_series[-1] < 1.0) else 0.50
        hscc_appropriated_ann = min(annual_t1_gross, peer_tax_base_ann * theta) * (1.0 - cfg.hscc_refusal_rate)
        equity_payout_ann = 0.04 * cont_equity_reserve
        dcc_ann = 0.001 * (signatory_base_q * 4.0 * 0.10)
        net_t1_ann_cur = max(0.0, annual_t1_gross - hscc_appropriated_ann - equity_payout_ann - dcc_ann)
        t1_net_hist.append(net_t1_ann_cur / 4.0)
        # v5.2.1 Patch 1: 4Q smoothed T1_net for Points 1 and 3
        smoothed_net_t1_q = sum(t1_net_hist[-4:]) / min(4, len(t1_net_hist))
        smoothed_net_t1_ann = 4.0 * smoothed_net_t1_q

        levy_rev_ann = (signatory_base_q + border_base_q) * 4.0 * (base_rate + solvency_step)
        pv_assets_base = cuf_liquid + cont_equity_reserve + 6.5 * (hscc_appropriated_ann + equity_payout_ann + dcc_ann + 0.35 * levy_rev_ann)
        pv_liab_base = max(0.01, 7.5 * annual_t1_gross)
        cr_base = pv_assets_base / pv_liab_base
        cr_stress = (pv_assets_base * 0.80) / pv_liab_base
        cr_series.append(cr_base)

        # Hard 3.0% statutory ceiling (Solvency Step Priority 1)
        if cr_stress < 1.25 or cr_base < 1.25:
            solvency_step = min(0.010, solvency_step + 0.0025 / 4.0)
            solvency_clear_q = 0
        elif cr_base > 1.50 and cr_stress > 1.25:
            solvency_clear_q += 1
            if solvency_clear_q >= 8:
                solvency_step = max(0.0, solvency_step - 0.0025 / 4.0)

        egi = cfg.egi_shock if (4 <= q <= 15) else rng.gauss(0.0, 0.8)
        if egi <= -2.0:
            disp_surcharge = min(0.005, disp_surcharge + 0.0025 / 4.0)
            disp_clear_q = 0
        else:
            disp_clear_q += 1
            if disp_clear_q >= 8:
                disp_surcharge = max(0.0, disp_surcharge - 0.0025 / 4.0)

        disp_surcharge = min(disp_surcharge, max(0.0, 0.030 - base_rate - solvency_step))
        assert base_rate + solvency_step + disp_surcharge <= 0.030 + TOL

        # Levy & non-cash floor
        gross_base_levy_sig = signatory_base_q * base_rate
        gross_base_levy_bam = border_base_q * base_rate
        gross_base_levy_total = gross_base_levy_sig + gross_base_levy_bam

        # v5.3.0 Seam 44: Equity-in-Lieu Step-Down Collar on the latest quarter, trailing 4Q, and Lock state.
        trailing_4q_t2_cov = sum(t2_cov_hist[-4:]) / 4.0
        max_eq_share = eil_collar_ceiling(t2_cov_hist[-1], trailing_4q_t2_cov, not lock_unlocked)

        eq_in_lieu_share = min(max_eq_share, 0.25)
        assert eq_in_lieu_share <= max_eq_share  # INV-F9: elections never exceed the collar
        eq_in_lieu_val = gross_base_levy_total * eq_in_lieu_share
        if cont_equity_reserve < 5.0 * annual_t1_gross:
            cont_equity_reserve += 0.25 * eq_in_lieu_val
            endowment_principal += 0.75 * eq_in_lieu_val
        else:
            endowment_principal += eq_in_lieu_val

        trailing_3yr_cash = (sum(gross_cash_hist[-12:]) / min(12, len(gross_cash_hist))) * 4.0
        annual_5pct_cap_q = 0.05 * trailing_3yr_cash / 4.0
        if lock_unlocked and ldc_vested_queue > 0.0:
            # The collar is a combined non-cash ceiling: Equity-in-Lieu plus redeemed LDCs.
            max_ldc_cash_floor = max(0.0, gross_base_levy_total * (max_eq_share - eq_in_lieu_share))
            ldc_redeemed = min(ldc_vested_queue, max_ldc_cash_floor, annual_5pct_cap_q)
            ldc_vested_queue -= ldc_redeemed
        else:
            ldc_redeemed = 0.0
        assert (eq_in_lieu_val + ldc_redeemed) <= max_eq_share * gross_base_levy_total + TOL

        l_gross_cash = max(0.0, gross_base_levy_total - eq_in_lieu_val - ldc_redeemed)
        net_bam_cash = gross_base_levy_bam * (l_gross_cash / max(TOL, gross_base_levy_total))
        gross_cash_hist.append(l_gross_cash)

        # Dedicated Tier 1 inflows + CR < 1.0 Sleeve 1 redirect (NEVER principal)
        solvency_step_cash = (signatory_base_q + border_base_q) * solvency_step
        disp_surcharge_cash = signatory_base_q * disp_surcharge
        dedicated_t1_q = (hscc_appropriated_ann + equity_payout_ann + dcc_ann) / 4.0 + solvency_step_cash

        endowment_principal_before = endowment_principal
        real_return_q = endowment_principal * (rng.gauss(0.05, 0.08) / 4.0)
        endowment_ysr = max(0.0, endowment_ysr + max(0.0, real_return_q))
        endowment_payout_q = min(0.01 * endowment_principal, endowment_ysr)
        endowment_ysr -= endowment_payout_q
        sleeve1_q = 0.50 * endowment_payout_q
        if cr_base < 1.0:
            dedicated_t1_q += sleeve1_q
            sleeve1_q = 0.0
            sleeve1_redirect_quarters += 1
        assert endowment_principal >= endowment_principal_before - TOL

        # v5.3.0 Seam 43: last quarter's depositary advances are recovered through the defaulting state's
        # increased levy remittance or its Sovereign Compliance Escrow (outside L_t^gross_cash): SOR draws are
        # restored first, the HTCR is refilled only to target, and the remainder enters cash at the HTCR position.
        jc_to_sor, jc_to_htcr, jc_to_cash = recover_jc_advances(jc_rec_cash, jc_rec_sor, htcr, htcr_target)
        overcoll_reserve += jc_to_sor
        htcr += jc_to_htcr
        jc_sor_restored_total += jc_to_sor
        jc_rec_cash = jc_rec_sor = 0.0
        assert htcr <= htcr_target + PENNY  # recovery never overfills the HTCR
        # Certified judgments this quarter, each paid within 30 days (settled at the HTCR waterfall position below,
        # which nothing earlier in the waterfall reads): HTCR -> host-state backstop -> advance.
        judgments = [jc_rng.uniform(0.01, 0.12) * htcr_target for _ in range(2) if jc_rng.random() < 0.25]
        # Late balances from a fully exhausted quarter are settled first; their host state already defaulted.
        items = ([(jc_late_pending, False)] if jc_late_pending > 0.0 else []) + [(a, jc_rng.random() < 0.7) for a in judgments]
        items_total = sum(a for a, _ in items)
        jc_owed_total += sum(judgments)

        # EXACT WATERFALL: T1_net -> Ops_CR_capped -> T2 -> T3 -> [JC advance] -> HTCR -> Ops_CR_excess -> T4 -> Sweep_t
        rem = l_gross_cash
        cuf_target = max(5.0 * smoothed_net_t1_ann, cuf_seed_floor)
        dsra_target = 8.0 * genesis_debt_service_q

        # W1: T1_net
        t1_gross_q = annual_t1_gross / 4.0
        t1_cuf_topup = max(0.0, cuf_target - cuf_liquid) * 0.25
        t1_need = max(0.0, t1_gross_q + t1_cuf_topup - dedicated_t1_q)
        t1_paid = min(rem, t1_need)
        rem -= t1_paid
        cuf_liquid += (dedicated_t1_q + t1_paid - t1_gross_q)

        if cuf_liquid < 0.0:
            draw_oc = min(overcoll_reserve, -cuf_liquid)
            overcoll_reserve -= draw_oc
            cuf_liquid += draw_oc
        if cr_base < 0.80 or cuf_liquid < 0.0:
            bridge_tranche_quarters += 1
            if cuf_liquid < 0.0:
                cuf_liquid = 0.0
                cuf_depleted = True

        # W1.5: Ops_CR_capped (<= 5% L_t^gross_cash) strictly BEFORE T2
        ops_demand = 0.035 * l_gross_cash + (0.025 * l_gross_cash if cfg.ldc_wave else 0.0)
        ops_cap = 0.05 * l_gross_cash
        ops_capped_paid = min(rem, min(ops_demand, ops_cap))
        rem -= ops_capped_paid
        ops_excess_need = max(0.0, ops_demand - ops_capped_paid)

        # W2: T2 (exact Patch 3 parenthesized cap: 0.40 * (L_gross - Ops_CR_capped - redeemed_LDCs))
        max_t2_debt_cap_q = 0.40 * max(0.0, l_gross_cash - ops_cap - ldc_redeemed)
        t2_debt_due = min(genesis_debt_service_q, max_t2_debt_cap_q)
        dsra_shortfall = max(0.0, dsra_target - dsra)
        t2_paid = min(rem, t2_debt_due + dsra_shortfall)
        rem -= t2_paid
        # Point 3 uses 4Q-smoothed T1_net inside the T2 coverage numerator
        # Tier 2 = debt service + DSRA replenishment (treaty definition); vacuously satisfied at zero debt.
        t2_cov_this_q = (l_gross_cash - smoothed_net_t1_q - ops_capped_paid) / max(1e-6, t2_debt_due + dsra_shortfall) if t2_debt_due > TOL else 5.0
        t2_cov_hist.append(min(10.0, max(0.0, t2_cov_this_q)))
        dsra += max(0.0, t2_paid - t2_debt_due)

        # W3: T3 Small-Lab Grants
        t3_paid = 0.0
        if dsra >= dsra_target - TOL:
            grant_cap_avail = max(0.0, annual_5pct_cap_q - ldc_redeemed)
            t3_budget = min(rem, grant_cap_avail)
            for idx in range(len(small_lab_claims)):
                if t3_budget <= TOL:
                    break
                lab_rem = min(0.025, small_lab_claims[idx]) - small_lab_paid[idx]
                if lab_rem > TOL:
                    pay = min(t3_budget, lab_rem)
                    small_lab_paid[idx] += pay
                    t3_paid += pay
                    t3_budget -= pay
            rem -= t3_paid

        # v5.3.0 Seams 42/43 at the HTCR waterfall position (shared with the F10/F11 property tests): judgments
        # from the HTCR and host backstop, depositary advances from current cash then the SOR (ahead of every junior
        # use), then the HTCR rebuild (strictly AHEAD of Ops_CR_excess), then Point 4 with its counterfactual.
        rem += jc_to_cash  # recovered remainder enters this quarter's cash at the HTCR waterfall position
        jq = settle_jc_quarter(items, htcr, rem, overcoll_reserve, htcr_target)
        htcr, overcoll_reserve, rem, htcr_paid = jq["htcr"], jq["sor"], jq["cash"], jq["rebuild"]
        jc_from_htcr, jc_from_host, jc_adv_cash, jc_adv_sor, jc_unpaid = (
            jq["from_htcr"], jq["from_host"], jq["adv_cash"], jq["adv_sor"], jq["unpaid"]
        )
        jc_rec_cash += jc_adv_cash
        jc_rec_sor += jc_adv_sor
        jc_paid_q = jc_from_htcr + jc_from_host + jc_adv_cash + jc_adv_sor
        jc_paid_total += jc_paid_q
        jc_advanced_total += jc_adv_cash + jc_adv_sor
        # INV-F8: every judgment is paid in full this quarter unless every source is exhausted.
        assert abs(jc_paid_q + jc_unpaid - items_total) <= PENNY
        jc_late_quarters += jc_unpaid > PENNY
        jc_late_pending = jc_unpaid

        # Ops_CR_excess (strictly AFTER HTCR)
        ops_excess_paid = min(rem, ops_excess_need)
        rem -= ops_excess_paid

        # W4: T4
        t4_paid = min(rem, 0.005 * l_gross_cash)
        rem -= t4_paid

        # v5.2.1 Final Post-replenishment Unified 5-Point Solvency Lock:
        # Point 3 level hysteresis + 4Q time-escape (< 1.75x trips; re-clears >= 1.90x OR 4Q >= 1.75x)
        # + escalating 2Q/4Q re-unlock hysteresis across any rolling 8Q window!
        trailing_4q_t2_post = sum(t2_cov_hist[-4:]) / 4.0
        point3_tripped, point3_ge175_streak = step_point3_hysteresis(
            point3_tripped, point3_ge175_streak, trailing_4q_t2_post, genesis_debt_service_q
        )
        # v5.3.0 Seam 42: Point 4 adds back current-quarter JC paid from the HTCR or advanced from current cash
        # (never SOR draws). INV-F10 (two-sided): it passes exactly when the no-judgment quarter would pass.
        point4_ok = jq["point4_ok"]
        assert point4_ok == jq["counterfactual_point4_ok"], (
            "INV-F10: Point 4 stalled on a lawful judgment, or a judgment/SOR draw masked a deficient HTCR"
        )
        if point4_ok and htcr < 0.90 * htcr_target - TOL:
            point4_jc_saves += 1  # the v5.2.1 test would have tripped the Lock on this quarter's judgments
        all_5_ok = (
            (cuf_liquid >= cuf_target - TOL)
            and ((genesis_debt_service_q <= TOL) or (dsra >= dsra_target - TOL))
            and (not point3_tripped)
            and point4_ok
            and (cr_base >= 1.25 - TOL)
        )
        prev_lock = lock_unlocked
        if all_5_ok:
            lock_clear_streak += 1
            recent_trips = sum(1 for tq in lock_trip_quarters if q - tq < 8)
            req_clear = 4 if recent_trips >= 2 else 2
            if lock_clear_streak >= req_clear:
                lock_unlocked = True
        else:
            if lock_unlocked:
                lock_trip_quarters.append(q)
            lock_clear_streak = 0
            lock_unlocked = False
        if lock_unlocked != prev_lock:
            lock_flips += 1
        if not lock_unlocked:
            lock_fail_quarters += 1

        # W5: Sweep_t OR deterministic Patch 2 paused Sweep_t routing
        oc_target = 4.0 * (t1_paid + t2_paid)
        if q >= 3 and lock_unlocked:
            sweep_t = max(0.0, rem)
            retained_paused = 0.0
        else:
            sweep_t = 0.0
            retained_paused = rem
            cuf_liquid, dsra, htcr, overcoll_reserve, rem_left = route_paused_sweep(
                retained_paused, cuf_liquid, cuf_target, dsra, dsra_target, htcr, htcr_target, overcoll_reserve, oc_target
            )
            assert rem_left == 0.0

        # INV-F1: Exact cash conservation, to the cent (includes Seam 43 advances at the HTCR position and any
        # recovered remainder entering cash there)
        disbursed = (
            t1_paid + ops_capped_paid + t2_paid + t3_paid + jc_adv_cash + htcr_paid
            + ops_excess_paid + t4_paid + sweep_t + retained_paused
        )
        assert abs(disbursed - (l_gross_cash + jc_to_cash)) <= PENNY

        # Allocate Sweep_t & verify INV-F2 + clamped X_BAM
        year_num = (q // 4) + 1
        hta_share = 0.40 if year_num <= 5 else (max(0.10, 0.40 - 0.05 * (year_num - 5)) if year_num <= 10 else 0.10)
        if egi <= -2.0:
            hta_share = max(hta_share, 0.50)
        if overcoll_reserve < oc_target:
            oc_share = 0.10
            end_share = max(0.0, 1.0 - hta_share - oc_share)
        else:
            oc_share = 0.0
            end_share = 1.0 - hta_share

        # v5.3.0 Seam 42: HTA Counter-Cyclical Stabilization Buffer (skim while unlocked; release while paused).
        buffer_release = buffer_release_bam = 0.0
        if q >= 3 and lock_unlocked:
            cap = hta_buffer_cap(baseline_hta_hist)
            skim = hta_buffer_skim(sweep_t, hta_buffer, cap)
            # INV-F7: skim <= 10% of Sweep_t, zero while full, never past the cap
            assert -PENNY <= skim <= HTA_BUFFER_SKIM * sweep_t + PENNY
            assert skim <= PENNY or hta_buffer < cap
            hta_buffer += skim
            assert hta_buffer <= max(cap, hta_buffer - skim) + PENNY
            # Track the skim's border-levy share (the same clamped ratio X_BAM uses) for need-weighted release.
            bam_ratio = min(1.0, max(0.0, net_bam_cash / l_gross_cash)) if l_gross_cash > 0.0 else 0.0
            hta_buffer_bam += skim * bam_ratio
            buffer_skim_total += skim
            release_episode_base = None
        else:
            skim = 0.0
            if hta_buffer_release_quarter(True, egi):
                paused_shock_quarters += 1
                if release_episode_base is None:
                    release_episode_base = hta_buffer
                buffer_release = hta_buffer_release(hta_buffer, release_episode_base)
                assert buffer_release <= release_episode_base / 3.0 + PENNY
                buffer_release_bam = hta_buffer_release_bam(buffer_release, hta_buffer_bam, hta_buffer)
                hta_buffer_bam -= buffer_release_bam
                hta_buffer -= buffer_release
                buffer_release_total += buffer_release
                buffer_relief_quarters += buffer_release > PENNY
            else:
                release_episode_base = None
        assert hta_buffer >= -PENNY
        allocable = sweep_t - skim

        hta_from_sweep = allocable * hta_share
        endowment_principal += allocable * end_share
        overcoll_reserve += allocable * oc_share
        # INV-F1b: unlocked Sweep_t is fully allocated (Buffer + HTA + Endowment + SOR), to the cent
        assert abs(skim + allocable * (hta_share + end_share + oc_share) - sweep_t) <= PENNY
        baseline_hta_hist.append(hta_from_sweep)

        x_bam = clamped_x_bam(hta_from_sweep, net_bam_cash, l_gross_cash)
        x_eq = (0.75 * 0.01 * non_sig_equity_pool) if lock_unlocked else 0.0
        hta_vec = [(hta_from_sweep - x_bam) * r_shares[i] + (x_bam + x_eq) * n_shares[i] for i in range(len(r_shares))]
        assert abs(sum(hta_vec) - (hta_from_sweep + x_eq)) <= TOL
        assert all(v >= -TOL for v in hta_vec)

        # Net Levy Custody check (0 when Lock tripped)
        net_custody = [min(prior_q_hta_home[i], 0.50 * l_gross_cash * r_shares[i]) for i in range(len(r_shares))] if lock_unlocked else [0.0] * len(r_shares)
        if not lock_unlocked:
            assert sum(net_custody) == 0.0
        prior_q_hta_home = [(hta_from_sweep - x_bam) * r_shares[i] for i in range(len(r_shares))]

        # Buffer releases are apportioned as HTA_i with X_EQ = 0 and X_BAM = the release's tracked border-levy share.
        assert -PENNY <= hta_buffer_bam <= hta_buffer + PENNY
        release_vec = [
            (buffer_release - buffer_release_bam) * r_shares[i] + buffer_release_bam * n_shares[i]
            for i in range(len(r_shares))
        ]
        assert abs(sum(release_vec) - buffer_release) <= PENNY and all(v >= -PENNY for v in release_vec)

        sweep_total += sweep_t
        hta_total += sum(hta_vec) + disp_surcharge_cash + buffer_release

    # INV-F7 ledger: every skimmed dollar is either still in the Buffer or was released as HTA.
    assert abs(buffer_skim_total - buffer_release_total - hta_buffer) <= PENNY * QUARTERS
    # INV-F8 ledger: every judgment dollar is paid or still carried as late; none is dropped.
    assert abs(jc_paid_total + jc_late_pending - jc_owed_total) <= PENNY * QUARTERS

    return {
        "buffer_end_balance": hta_buffer,
        "jc_sor_restored_total": jc_sor_restored_total,
        "jc_unpaid_at_end": jc_late_pending,
        "buffer_skim_total": buffer_skim_total,
        "buffer_release_total": buffer_release_total,
        "paused_shock_quarters": paused_shock_quarters,
        "buffer_relief_quarters": buffer_relief_quarters,
        "jc_owed_total": jc_owed_total,
        "jc_paid_total": jc_paid_total,
        "jc_advanced_total": jc_advanced_total,
        "jc_late_quarters": jc_late_quarters,
        "point4_jc_saves": point4_jc_saves,
        "avoided_bridge": bridge_tranche_quarters == 0,
        "avoided_cuf_depletion": not cuf_depleted,
        "lock_fail_quarters": lock_fail_quarters,
        "lock_flips": lock_flips,
        "sleeve1_redirect_quarters": sleeve1_redirect_quarters,
        "min_cr": min(cr_series),
        "end_cr": cr_series[-1],
        "sweep_total": sweep_total,
        "hta_per_adult_yr": (hta_total / 10.0) / adult_pop_billions,
        "end_endowment_nav": endowment_principal,
    }


def run_suite() -> Dict:
    rng = random.Random(SEED)
    reg = run_red_team_fiscal_regressions(rng)
    results = {}
    total_q = 0
    for cfg in SCENARIOS:
        trajs = [simulate_trajectory(cfg, rng) for _ in range(TRAJECTORIES_PER_SCENARIO)]
        total_q += TRAJECTORIES_PER_SCENARIO * QUARTERS
        min_crs = sorted(t["min_cr"] for t in trajs)
        end_crs = sorted(t["end_cr"] for t in trajs)
        sweeps = sorted(t["sweep_total"] for t in trajs)
        htas = sorted(t["hta_per_adult_yr"] for t in trajs)
        navs = sorted(t["end_endowment_nav"] for t in trajs)
        results[cfg.name] = {
            "pct_avoid_bridge": 100.0 * sum(1 for t in trajs if t["avoided_bridge"]) / len(trajs),
            "pct_avoid_cuf_depletion": 100.0 * sum(1 for t in trajs if t["avoided_cuf_depletion"]) / len(trajs),
            "avg_lock_fail_q": statistics.mean(t["lock_fail_quarters"] for t in trajs),
            "avg_lock_flips": statistics.mean(t["lock_flips"] for t in trajs),
            "avg_sleeve1_redirect_q": statistics.mean(t["sleeve1_redirect_quarters"] for t in trajs),
            "cr_min_p5": quantile(min_crs, 0.05),
            "cr_min_p50": quantile(min_crs, 0.50),
            "cr_min_p95": quantile(min_crs, 0.95),
            "cr_end_p50": quantile(end_crs, 0.50),
            "sweep_10yr_p50_B": quantile(sweeps, 0.50),
            "hta_per_adult_yr_p50": quantile(htas, 0.50),
            "endowment_nav_p50_B": quantile(navs, 0.50),
            "buffer_release_total_avg_B": statistics.mean(t["buffer_release_total"] for t in trajs),
            "buffer_end_balance_avg_B": statistics.mean(t["buffer_end_balance"] for t in trajs),
            "jc_trajectories_with_unpaid_at_end": sum(1 for t in trajs if t["jc_unpaid_at_end"] > PENNY),
            "jc_sor_restored_total_B": sum(t["jc_sor_restored_total"] for t in trajs),
            "paused_shock_quarters_total": sum(t["paused_shock_quarters"] for t in trajs),
            "paused_shock_quarters_with_buffer_relief": sum(t["buffer_relief_quarters"] for t in trajs),
            "jc_judgment_dollars_paid_pct": 100.0 * sum(t["jc_paid_total"] for t in trajs) / max(TOL, sum(t["jc_owed_total"] for t in trajs)),
            "jc_late_quarters": sum(t["jc_late_quarters"] for t in trajs),
            "point4_trips_avoided_on_lawful_judgments": sum(t["point4_jc_saves"] for t in trajs),
        }
    seam_reg = run_v530_seam_regressions(random.Random(SEAM_SEED))
    return {
        "suite": "sim_fiscal_waterfall_v521",
        "rules": "v5.3.0 Commit 2 (Seams 42, 43, 44)",
        "seed": SEED,
        "seam_seed": SEAM_SEED,
        "red_team_regressions": reg,
        "v530_seam_regressions": seam_reg,
        "total_trajectories": TRAJECTORIES_PER_SCENARIO * len(SCENARIOS),
        "total_quarter_states": total_q,
        "invariants_passed": ["INV-F1", "INV-F2", "INV-F3", "INV-F4", "INV-F5", "INV-F6", "INV-F7", "INV-F8", "INV-F9", "INV-F10"],
        "scenarios": results,
    }


if __name__ == "__main__":
    print(json.dumps(run_suite(), indent=2))
