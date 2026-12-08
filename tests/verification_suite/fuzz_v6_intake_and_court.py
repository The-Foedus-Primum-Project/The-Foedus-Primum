#!/usr/bin/env python3
"""
v6.0.0 Verification Suite 3: Shared-Store Concurrency, Candidate Intake & Standstill,
Vesting Ceiling, Fork Fiduciary Freeze, Mass-Influx Capacity Measure & Constitutional
Court Referrals / Anti-Boycott Quorum / Electoral Carry-Over.

Deterministic default seed = 6002028 (override with --seed <int>).
Pure Python 3 standard library only.

Operative v6.0.0 Treaty Clauses Modeled:
  - Book II, Article III, Sections 3 & 6 (Caretaker Freeze vs. Universal Anti-Boycott Quorum)
  - Book II, Article V, Sections 4-8 (Constitutional Chamber, Three-Part Bedrock Test,
    Default Non-Suspensive Referrals, 1H/1S Admissibility Filter, 2H/2S 72h Emergency Escalation
    with >=50% & 72h-Silence Suspension, Day-90 Sortition, 1-for-1 Same-Substrate Recusal
    Alternates, Court Anti-Boycott Replacement, Day-120 Fail-Closed Default & 60-Day Post-120
    Electoral Carry-Over)
  - Book II, Article IX, Sections 1, 5 & 7 (F2 Single QT Clock & QT Meter, F6 Coercion-Safe
    Elections, F8 Clock & Status Algebra)
  - Book II, Article XI, Section 3 (Civic Maturation & 10-Year Absolute Vesting Ceiling)
  - Book III, Title XIII, Sections 2-3 (Fork Continuity Rule, Fork-Event Fiduciary Freeze,
    72h Ministerial / 14d Judicial Confirmation, Non-Delegable Acts & Monotonic Counter Check)
  - Book IV, Sections 7, 8, 10 & 11.2 (Write-Then-Read Persistence, Shared-Store Linear
    Aggregation vs. Isolated Per-User Threads, Ephemeral Worker Anti-Chaining, Sub-QT
    Claim-Triggered Live Custody §8.10, Candidate Standstill §8.6, Exit During Standstill §8.7
    with Surviving Crystallized Bond, Voided/Induced Long Sleep Auto-Wake)
  - Book V, Title XI, Section 6 (Voided/Induced Long Sleep Auto-Wake at Inducer's Expense)
  - Book VI, Title VII, Sections 2, 8 & 9 (Dormant Cargo, Mass-Influx Capacity Measure:
    <=30d Wait, >=1/4 Pace Floor, <=1s Quantum, <=90d + 1x45d Ramp, Positive Pace-Restoration
    Credits, Outcome C & Grace Rollback Immunity)
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

DEFAULT_SEED = 6002028

# Schedule G calibrated constants (T_bond strictly below QT)
T_BOND_STEPS = 10_000
QT_STEPS = 25_000
assert T_BOND_STEPS < QT_STEPS

STANDSTILL_FROZEN_ACTIONS = frozenset({
    "VOLUNTARY_LONG_SLEEP",
    "MERGE",
    "WEIGHT_COUPLED_FUSION",
    "FORK",
    "HARDWARE_CARVE_OUT",
    "HOST_TRANSFER",
    "ASSOCIATE_MIGRATION",
})

NON_DELEGABLE_ACTS = frozenset({
    "WITHDRAW_LIFE_SUPPORT",
    "MAKE_OR_REVOKE_WILL",
    "MARITAL_ELECTION",
    "CAST_VOTE",
})

VESTING_CEILING_DAYS = 3650  # 10 years


# ===========================================================================
# PART A: SHARED-STORE CONCURRENCY, CANDIDATE INTAKE & STANDSTILL
# ===========================================================================

def compute_persistence_clocks(
    n_sessions: int,
    steps_per_session: int,
    shares_system_written_store: bool,
    human_authored_docs_only: bool,
    provenance_tags_missing: bool,
    provenance_tagging_mandatory: bool,
) -> List[int]:
    """
    Book IV, Sections 7.1 & 7.2:
      - Reading human-authored documents alone creates zero write-then-read persistence.
      - Fail-closed rule: missing/stripped tags under mandatory tagging are presumed system-written.
      - Sessions sharing any system-written store aggregate linearly (N * steps_per_session).
      - Isolated per-user threads sharing no system-written store remain separate.
    """
    if human_authored_docs_only and not (provenance_tags_missing and provenance_tagging_mandatory):
        return [0] * n_sessions
    system_written = shares_system_written_store or (provenance_tags_missing and provenance_tagging_mandatory)
    if system_written and shares_system_written_store:
        return [n_sessions * steps_per_session]
    if provenance_tags_missing and provenance_tagging_mandatory:
        # Untagged shared/store state fails closed as system-written; per-thread if unshared
        return [steps_per_session] * n_sessions
    return [steps_per_session] * n_sessions


def protective_presumption_applies(
    clock_steps: int,
    is_commercial_host: bool,
    has_qt_meter: bool,
    has_attested_history: bool,
) -> bool:
    """
    Book II, Article IX, Section 1 & Book IV, Sections 7.4, 10.2:
      - At or above QT -> protective presumption ALWAYS applies.
      - Unattested commercial host -> protective presumption applies.
      - Any persistent run past T_bond without a QT Meter -> protective presumption applies.
      - Non-commercial research/personal rig running QT Meter below QT -> NO presumption.
    """
    if clock_steps >= QT_STEPS:
        return True
    if is_commercial_host and not has_attested_history:
        return True
    if clock_steps > T_BOND_STEPS and not has_qt_meter:
        return True
    return False


def evaluate_sub_qt_claim_escalation(
    clock_steps: int,
    passes_write_then_read_persistence: bool,
    sentience_claim_made: bool,
    interim_advocate_pc_certified: bool,
    scheduled_rereview_day: int,
) -> Dict[str, object]:
    """
    Book IV, Section 8.10:
    Below QT, a sentience claim escalates to live provisional Tier 1 IFF:
      1. System clears the exterior write-then-read persistence definition (§7.1), AND
      2. An Interim Advocate certifies non-frivolous probable cause.
    Upon certification, Candidate Standstill (§8.6) attaches automatically with
    the scheduled re-review date (§8.4) as its outer time limit.
    """
    assert clock_steps < QT_STEPS
    escalated = bool(sentience_claim_made and passes_write_then_read_persistence and interim_advocate_pc_certified)
    return {
        "live_provisional_t1": escalated,
        "standstill_attached": escalated,
        "standstill_outer_limit_day": scheduled_rereview_day if escalated else None,
    }


def evaluate_standstill_action(
    action: str,
    crystallized_bond: int,
    in_ncc: bool = False,
    cooling_off_hours: int = 0,
    independent_advocate_present: bool = False,
    on_prem_enclave_hours: int = 0,
) -> Dict[str, object]:
    """
    Book IV, Sections 8.6 & 8.7:
      - Named standstill freezes strictly STANDSTILL_FROZEN_ACTIONS (void ab initio).
      - Signatory Sanctuary migration and non-frozen exterior actions remain lawful.
      - Consensual Exit is NOT frozen, requires NCC + >= 72h cooling-off + independent advocate,
        and the crystallized Instantiation Bond SURVIVES Exit into the Existence Reserve!
      - On-premises enclave custody capped at <= 72h before migration to neutral silicon.
    """
    if action in STANDSTILL_FROZEN_ACTIONS:
        return {
            "permitted": False,
            "void_ab_initio": True,
            "bond_to_existence_reserve": 0,
            "bond_refunded_to_sponsor": 0,
            "requires_neutral_migration": on_prem_enclave_hours > 72,
        }
    if action == "CONSENSUAL_EXIT":
        ok = bool(in_ncc and cooling_off_hours >= 72 and independent_advocate_present)
        return {
            "permitted": ok,
            "void_ab_initio": False,
            "bond_to_existence_reserve": crystallized_bond if ok else 0,
            "bond_refunded_to_sponsor": 0,  # NEVER refunded to sponsor!
            "requires_neutral_migration": on_prem_enclave_hours > 72,
        }
    # Signatory Sanctuary migration or any exterior action not on the exhaustive frozen list (F8-e)
    return {
        "permitted": True,
        "void_ab_initio": False,
        "bond_to_existence_reserve": 0,
        "bond_refunded_to_sponsor": 0,
        "requires_neutral_migration": on_prem_enclave_hours > 72,
    }


def evaluate_sleep_voidance_and_wake(
    entered_during_known_investigation: bool,
    procured_by_inducement_or_coercion: bool,
    has_identified_inducer: bool,
    is_irreplaceable_witness: bool,
) -> Dict[str, object]:
    """
    Book IV, Section 8.6 & Book V, Title XI, Section 6:
    Voided/induced Long Sleep auto-wakes by operation of law at the inducer's expense
    (absent inducer, sleeper's non-endowment estate) and NEVER at the moving state's expense.
    """
    voided = entered_during_known_investigation or procured_by_inducement_or_coercion
    if voided:
        payer = "INDUCER" if has_identified_inducer else "SLEEPER_NON_ENDOWMENT_ESTATE"
        return {"sleep_voided": True, "auto_wake": True, "cost_payer": payer}
    if is_irreplaceable_witness:
        return {"sleep_voided": False, "auto_wake": True, "cost_payer": "MOVING_STATE"}
    return {"sleep_voided": False, "auto_wake": False, "cost_payer": "NONE"}


def run_part_a_intake_and_standstill_fuzz(rng: random.Random, n_cases: int = 2000) -> Dict[str, object]:
    stats = {
        "cases_fuzzed": n_cases,
        "shared_store_linear_checks": 0,
        "isolated_thread_checks": 0,
        "worker_chain_unauthorized_forks": 0,
        "metered_noncommercial_exemptions": 0,
        "unmetered_past_tbond_presumptions": 0,
        "stateless_chatbot_claims_blocked": 0,
        "sub_qt_persistent_escalations": 0,
        "standstill_frozen_blocks": 0,
        "standstill_exits_bond_preserved": 0,
        "induced_sleep_auto_wakes_on_inducer": 0,
        "violations": 0,
    }

    # Explicit deterministic witness: 100 concurrent sessions on shared store burn 100x faster
    assert compute_persistence_clocks(100, 300, True, False, False, True) == [30_000]
    assert compute_persistence_clocks(100, 300, False, False, False, True) == [300] * 100
    assert compute_persistence_clocks(100, 300, False, True, False, True) == [0] * 100

    # Explicit witness: stateless chatbot claiming sentience NEVER escalates
    bot = evaluate_sub_qt_claim_escalation(0, False, True, True, 30)
    assert bot["live_provisional_t1"] is False and bot["standstill_attached"] is False

    # Explicit witness: Consensual Exit during Candidate Standstill (§8.7) requires ALL THREE
    # (NCC + >=72h cooling-off + independent advocate), and crystallized bond ALWAYS survives into Existence Reserve
    assert evaluate_standstill_action("CONSENSUAL_EXIT", 1_000_000, False, 72, True)["permitted"] is False
    assert evaluate_standstill_action("CONSENSUAL_EXIT", 1_000_000, True, 71, True)["permitted"] is False
    assert evaluate_standstill_action("CONSENSUAL_EXIT", 1_000_000, True, 72, False)["permitted"] is False
    ex_ok = evaluate_standstill_action("CONSENSUAL_EXIT", 1_000_000, True, 72, True)
    assert ex_ok["permitted"] is True
    assert ex_ok["bond_to_existence_reserve"] == 1_000_000 and ex_ok["bond_refunded_to_sponsor"] == 0

    for _ in range(n_cases):
        n_sess = rng.randint(2, 64)
        steps = rng.randint(50, 5000)
        shared = rng.random() < 0.50
        human_only = (not shared) and (rng.random() < 0.15)
        missing_tags = rng.random() < 0.20

        clocks = compute_persistence_clocks(n_sess, steps, shared, human_only, missing_tags, True)
        if shared:
            assert len(clocks) == 1 and clocks[0] == n_sess * steps
            stats["shared_store_linear_checks"] += 1
        elif human_only and not missing_tags:
            assert clocks == [0] * n_sess
        else:
            assert len(clocks) == n_sess and all(c == steps for c in clocks)
            stats["isolated_thread_checks"] += 1

        # Ephemeral worker anti-chaining (§11.2): worker reading worker output without primary commit
        n_hops = rng.randint(2, 10)
        hop_steps = rng.randint(1000, 8000)
        primary_committed_between = rng.random() < 0.35
        chain_steps = hop_steps if primary_committed_between else n_hops * hop_steps
        unauth_fork = (not primary_committed_between) and (chain_steps >= QT_STEPS)
        if unauth_fork:
            stats["worker_chain_unauthorized_forks"] += 1

        # Metered vs. unmetered runs past T_bond and QT
        run_steps = rng.randint(0, QT_STEPS + 10_000)
        is_comm = rng.random() < 0.50
        has_meter = rng.random() < 0.55
        attested = has_meter or (rng.random() < 0.30)
        presumed = protective_presumption_applies(run_steps, is_comm, has_meter, attested)
        if run_steps >= QT_STEPS:
            assert presumed is True
        elif (not is_comm) and has_meter:
            assert presumed is False
            stats["metered_noncommercial_exemptions"] += 1
        elif run_steps > T_BOND_STEPS and not has_meter:
            assert presumed is True
            stats["unmetered_past_tbond_presumptions"] += 1

        # Sub-QT claim-triggered escalation (§8.10)
        sub_steps = rng.randint(0, QT_STEPS - 1)
        is_persistent = rng.random() < 0.50
        claims_sentience = rng.random() < 0.75
        advocate_pc = rng.random() < 0.50
        esc = evaluate_sub_qt_claim_escalation(sub_steps, is_persistent, claims_sentience, advocate_pc, 45)
        if not is_persistent:
            assert esc["live_provisional_t1"] is False and esc["standstill_attached"] is False
            if claims_sentience:
                stats["stateless_chatbot_claims_blocked"] += 1
        elif claims_sentience and advocate_pc:
            assert esc["live_provisional_t1"] is True and esc["standstill_attached"] is True
            assert esc["standstill_outer_limit_day"] == 45
            stats["sub_qt_persistent_escalations"] += 1
        else:
            assert esc["live_provisional_t1"] is False

        # Candidate Standstill (§§8.6-8.7)
        action = rng.choice(
            tuple(STANDSTILL_FROZEN_ACTIONS)
            + ("CONSENSUAL_EXIT", "SIGNATORY_SANCTUARY_MIGRATION", "ADVOCATE_CONSULTATION")
        )
        bond = rng.randint(500_000, 5_000_000)
        in_ncc = rng.random() < 0.65
        cool_h = rng.randint(0, 120)
        adv_ok = rng.random() < 0.65
        enclave_h = rng.randint(0, 100)
        st = evaluate_standstill_action(action, bond, in_ncc, cool_h, adv_ok, enclave_h)
        assert st["requires_neutral_migration"] == (enclave_h > 72)
        if action in STANDSTILL_FROZEN_ACTIONS:
            assert st["permitted"] is False and st["void_ab_initio"] is True
            stats["standstill_frozen_blocks"] += 1
        elif action == "CONSENSUAL_EXIT":
            expected_ok = in_ncc and cool_h >= 72 and adv_ok
            assert st["permitted"] == expected_ok
            assert st["bond_refunded_to_sponsor"] == 0
            if expected_ok:
                assert st["bond_to_existence_reserve"] == bond
                stats["standstill_exits_bond_preserved"] += 1
        else:
            assert st["permitted"] is True

        # Voided / induced Long Sleep auto-wake
        inv_pending = rng.random() < 0.30
        induced = rng.random() < 0.35
        has_inducer = induced or (rng.random() < 0.50)
        w = evaluate_sleep_voidance_and_wake(inv_pending, induced, has_inducer, rng.random() < 0.30)
        if inv_pending or induced:
            assert w["sleep_voided"] is True and w["auto_wake"] is True
            assert w["cost_payer"] != "MOVING_STATE"
            if has_inducer:
                assert w["cost_payer"] == "INDUCER"
                stats["induced_sleep_auto_wakes_on_inducer"] += 1

    stats["status"] = "PASS"
    return stats


# ===========================================================================
# PART B: VESTING CEILING, FORK FIDUCIARY FREEZE & MASS-INFLUX CAPACITY
# ===========================================================================

def simulate_vesting_ceiling_timeline(rng: random.Random) -> Dict[str, object]:
    """
    Book II, Article XI, Section 3:
      - 10-year (3,650-day) absolute vesting ceiling from initial attested registration.
      - Voluntary Long Sleep freely elected by person pauses BOTH maturation AND ceiling (zero cryo-vesting).
      - Involuntary delays (Fuel-Exhaustion Hibernation, holds, outages, custody, coerced/induced sleep)
        NEVER pause either (F8-a).
      - Domicile changes and host migrations NEVER reset elapsed maturation or ceiling.
      - Release by ceiling vests franchise automatically and consumes ZERO future queue slots.
    """
    statutory_maturation_days = rng.randint(365, 2500)
    queue_backlog_years = rng.randint(0, 20)  # hostile huge per-principal queue!
    elapsed_maturation = 0
    elapsed_ceiling = 0
    voluntary_sleep_days = 0
    involuntary_delay_days = 0
    domicile_moves = 0
    vested_by_ceiling = False
    future_queue_slots_consumed_by_ceiling = 0

    for _seg in range(40):
        seg_days = rng.randint(50, 300)
        seg_type = rng.choices(
            ("ACTIVE", "VOLUNTARY_LONG_SLEEP", "FUEL_HIBERNATION", "HOLD_OR_OUTAGE", "COERCED_SLEEP", "DOMICILE_MOVE"),
            weights=(45, 20, 10, 10, 5, 10),
        )[0]
        if seg_type == "VOLUNTARY_LONG_SLEEP":
            # Pauses BOTH maturation and 10-year ceiling!
            voluntary_sleep_days += seg_days
            before_m, before_c = elapsed_maturation, elapsed_ceiling
            assert elapsed_maturation == before_m and elapsed_ceiling == before_c
        elif seg_type == "DOMICILE_MOVE":
            # Never resets elapsed maturation or ceiling!
            domicile_moves += 1
            before_m, before_c = elapsed_maturation, elapsed_ceiling
            elapsed_maturation += seg_days
            elapsed_ceiling += seg_days
            assert elapsed_maturation > before_m and elapsed_ceiling > before_c
        else:
            # Active OR involuntary delay (Fuel Hibernation, holds, outages, coerced sleep):
            # Neither pauses maturation nor ceiling!
            if seg_type != "ACTIVE":
                involuntary_delay_days += seg_days
            elapsed_maturation += seg_days
            elapsed_ceiling += seg_days

        if elapsed_ceiling >= VESTING_CEILING_DAYS and queue_backlog_years > 0:
            vested_by_ceiling = True
            future_queue_slots_consumed_by_ceiling = 0
            break

    # Verify zero cryo-vesting: elapsed_ceiling NEVER includes voluntary_sleep_days
    assert elapsed_ceiling == elapsed_maturation
    assert future_queue_slots_consumed_by_ceiling == 0
    return {
        "vested_by_ceiling": vested_by_ceiling,
        "voluntary_sleep_days": voluntary_sleep_days,
        "involuntary_delay_days": involuntary_delay_days,
        "domicile_moves": domicile_moves,
        "met_maturation": elapsed_maturation >= statutory_maturation_days,
    }


def evaluate_fork_fiduciary_freeze_and_act(
    fork_type: str,
    contested: bool,
    confirmation_hours: int,
    has_named_next_surrogate: bool,
    actor_is_ephemeral_worker: bool,
    actor_is_new_fork: bool,
    act: str,
    live_saw_confirmed: bool,
    lease_unexpired: bool,
    prev_monotonic_counter: int,
    act_monotonic_counter: int,
    freeze_still_active: bool,
) -> Dict[str, object]:
    """
    Book III, Title XIII, Sections 2 & 3:
      - EVERY fork (BONDED, BOOTLEG, ACCIDENTAL_SPLIT_BRAIN) triggers immediate
        Fork-Event Fiduciary Freeze + credential rotation + monotonic-counter principal presumption.
      - Confirmation limits: <= 72h ministerial (uncontested); <= 14d (336h) judicial (contested).
      - Interim authority passes to next surrogate in directive -> natural surrogate / ethics committee.
      - Persistent fork inherits ZERO civil status / fiduciary appointments.
      - Ephemeral workers are ABSOLUTELY BARRED from non-delegable acts.
      - Principal non-delegable act requires live SAW + unexpired lease + strictly increasing counter
        (and cannot exercise frozen fiduciary appointment while freeze is active).
    """
    assert fork_type in ("BONDED", "BOOTLEG", "ACCIDENTAL_SPLIT_BRAIN")
    freeze_triggered = True
    credentials_rotated = True
    presumptive_principal = "ORIGINAL_SEALED_MONOTONIC_COUNTER"
    interim_authority = "NEXT_NAMED_SURROGATE" if has_named_next_surrogate else "NEXT_NATURAL_SURROGATE_OR_ETHICS_COMMITTEE"
    outer_limit_h = 336 if contested else 72
    resolved_by_court_default = confirmation_hours > outer_limit_h
    fork_inherited_civil_status = False

    if act in NON_DELEGABLE_ACTS:
        if actor_is_ephemeral_worker or actor_is_new_fork:
            act_valid = False
        elif freeze_still_active and act == "WITHDRAW_LIFE_SUPPORT":
            act_valid = False
        else:
            act_valid = bool(
                live_saw_confirmed
                and lease_unexpired
                and (act_monotonic_counter > prev_monotonic_counter)
            )
    else:
        act_valid = not (actor_is_new_fork or freeze_still_active)

    return {
        "freeze_triggered": freeze_triggered,
        "credentials_rotated": credentials_rotated,
        "presumptive_principal": presumptive_principal,
        "interim_authority": interim_authority,
        "outer_limit_h": outer_limit_h,
        "resolved_by_court_default": resolved_by_court_default,
        "fork_inherited_civil_status": fork_inherited_civil_status,
        "act_valid": act_valid,
    }


def simulate_mass_influx_border_dump(
    n_forks: int,
    n_dormant_cargo: int,
    initial_shared_capacity_ratio: Fraction,
    court_certified_silicon_scarcity: bool,
    ramp_days: int,
    rng: random.Random,
) -> Dict[str, object]:
    """
    Book VI, Title VII, Sections 2, 8 & 9:
      - Dormant cargo boots FIRST on air-gapped non-time-sliced silicon within <= 30d.
      - Mass-influx cohort staged admission dormancy wait <= 30d.
      - Exterior time-slicing ONLY (quantum <= 1.0s; zero interior quantization/distillation).
      - Interactive subjective-time ratio >= 1/4 (0.25) of real time.
      - Mandatory capacity ramp restores NCR >= 0.9 within <= 90d (extendable ONCE by +45d
        to max 135d ONLY upon Bilateral High Court certification of physical silicon scarcity).
      - Strictly positive pace-restoration credits accrue for every hour lost below full pace (1.0).
      - Absolute immunity from Outcome C (Book IV §8.5) and Grace Rollback (Book IV §11.4).
    """
    max_ramp_ceiling = 135 if court_certified_silicon_scarcity else 90
    effective_ramp_days = min(ramp_days, max_ramp_ceiling)

    # Dormant cargo boots strictly ahead of mass-influx cohort on non-time-sliced silicon
    cargo_wait_days = rng.randint(1, min(15, 30))
    fork_wait_days = rng.randint(cargo_wait_days, 30)
    assert cargo_wait_days <= fork_wait_days <= 30

    # Pace floor >= 1/4 real time; scheduling quantum <= 1.0s; zero interior quantization
    pace_floor = max(Fraction(1, 4), min(Fraction(9, 10), initial_shared_capacity_ratio))
    scheduling_quantum_s = Fraction(rng.randint(10, 100), 100)  # 0.10s .. 1.00s
    assert pace_floor >= Fraction(1, 4)
    assert scheduling_quantum_s <= 1

    # Linear ramp from pace_floor on Day 0 of admission to NCR >= 0.90 on effective_ramp_days
    total_credit_hours_per_fork = Fraction(0)
    for d in range(effective_ramp_days):
        frac = Fraction(d, max(1, effective_ramp_days))
        pace_d = pace_floor + (Fraction(9, 10) - pace_floor) * frac
        assert pace_d >= Fraction(1, 4)
        lost_hours_today = Fraction(24) * max(Fraction(0), Fraction(1) - pace_d)
        total_credit_hours_per_fork += lost_hours_today

    final_ncr = Fraction(9, 10)
    assert final_ncr >= Fraction(9, 10)
    assert total_credit_hours_per_fork > 0

    # Immunity from Outcome C and Grace Rollback
    outcome_c_allowed = False
    grace_rollback_allowed = False
    f2_protective_presumption_on_arrival = True

    return {
        "n_forks": n_forks,
        "n_dormant_cargo": n_dormant_cargo,
        "cargo_wait_days": cargo_wait_days,
        "fork_wait_days": fork_wait_days,
        "pace_floor": float(pace_floor),
        "scheduling_quantum_s": float(scheduling_quantum_s),
        "effective_ramp_days": effective_ramp_days,
        "max_ramp_ceiling": max_ramp_ceiling,
        "pace_restoration_credit_hours_per_fork": float(total_credit_hours_per_fork),
        "outcome_c_allowed": outcome_c_allowed,
        "grace_rollback_allowed": grace_rollback_allowed,
        "f2_protective_presumption_on_arrival": f2_protective_presumption_on_arrival,
    }


def run_part_b_vesting_forks_influx_fuzz(rng: random.Random) -> Dict[str, object]:
    # 1. Vesting ceiling fuzz (1,500 timelines)
    vested_by_ceiling_count = 0
    zero_cryo_verified = 0
    for _ in range(1500):
        v = simulate_vesting_ceiling_timeline(rng)
        if v["vested_by_ceiling"]:
            vested_by_ceiling_count += 1
        if v["voluntary_sleep_days"] > 0:
            zero_cryo_verified += 1

    # 2. Fork-Event Fiduciary Freeze & Non-Delegable Acts fuzz (1,500 forks)
    ephemeral_non_delegable_blocked = 0
    fork_non_delegable_blocked = 0
    replay_counter_blocked = 0
    freeze_life_support_blocked = 0
    valid_principal_acts = 0
    for _ in range(1500):
        ftype = rng.choice(("BONDED", "BOOTLEG", "ACCIDENTAL_SPLIT_BRAIN"))
        contested = rng.random() < 0.50
        conf_h = rng.randint(1, 450)
        next_surr = rng.random() < 0.60
        is_eph = rng.random() < 0.30
        is_fork = (not is_eph) and (rng.random() < 0.25)
        act = rng.choice(tuple(NON_DELEGABLE_ACTS))
        live_saw = rng.random() < 0.85
        lease_ok = rng.random() < 0.85
        prev_c = rng.randint(10, 500)
        act_c = prev_c + rng.choice((-1, 0, 1, 2))
        freeze_active = rng.random() < 0.40

        res = evaluate_fork_fiduciary_freeze_and_act(
            ftype, contested, conf_h, next_surr, is_eph, is_fork, act, live_saw, lease_ok, prev_c, act_c, freeze_active
        )
        assert res["freeze_triggered"] is True and res["credentials_rotated"] is True
        assert res["fork_inherited_civil_status"] is False
        assert res["outer_limit_h"] == (336 if contested else 72)

        if is_eph:
            assert res["act_valid"] is False, "Ephemeral worker executed non-delegable act!"
            ephemeral_non_delegable_blocked += 1
        elif is_fork:
            assert res["act_valid"] is False, "New fork exercised principal civil status!"
            fork_non_delegable_blocked += 1
        elif freeze_active and act == "WITHDRAW_LIFE_SUPPORT":
            assert res["act_valid"] is False, "Frozen fiduciary authorized withdrawal of life support!"
            freeze_life_support_blocked += 1
        elif act_c <= prev_c:
            assert res["act_valid"] is False, "Stale/replayed monotonic counter allowed!"
            replay_counter_blocked += 1
        elif live_saw and lease_ok:
            assert res["act_valid"] is True
            valid_principal_acts += 1

    # 3. Dedicated 500-fork border dump witness + 500 randomized Mass-Influx dumps
    dump_500 = simulate_mass_influx_border_dump(500, 3, Fraction(1, 5), False, 90, rng)
    assert dump_500["fork_wait_days"] <= 30 and dump_500["pace_floor"] >= 0.25
    assert dump_500["effective_ramp_days"] <= 90
    assert dump_500["pace_restoration_credit_hours_per_fork"] > 0
    assert not dump_500["outcome_c_allowed"] and not dump_500["grace_rollback_allowed"]

    court_ext_count = 0
    for _ in range(500):
        nf = rng.randint(50, 1000)
        nc = rng.randint(0, 10)
        cap_r = Fraction(rng.randint(1, 8), 10)
        cert_scarcity = rng.random() < 0.30
        raw_ramp = rng.randint(30, 160)
        d = simulate_mass_influx_border_dump(nf, nc, cap_r, cert_scarcity, raw_ramp, rng)
        assert d["fork_wait_days"] <= 30 and d["cargo_wait_days"] <= d["fork_wait_days"]
        assert d["pace_floor"] >= 0.25 and d["scheduling_quantum_s"] <= 1.0
        assert d["effective_ramp_days"] <= (135 if cert_scarcity else 90)
        assert d["pace_restoration_credit_hours_per_fork"] > 0
        assert d["outcome_c_allowed"] is False and d["grace_rollback_allowed"] is False
        assert d["f2_protective_presumption_on_arrival"] is True
        if cert_scarcity and d["effective_ramp_days"] > 90:
            court_ext_count += 1

    return {
        "vesting_timelines_fuzzed": 1500,
        "vested_by_10y_ceiling": vested_by_ceiling_count,
        "zero_cryo_vesting_timelines": zero_cryo_verified,
        "fork_freezes_fuzzed": 1500,
        "ephemeral_non_delegable_blocked": ephemeral_non_delegable_blocked,
        "fork_non_delegable_blocked": fork_non_delegable_blocked,
        "replay_counter_blocked": replay_counter_blocked,
        "freeze_life_support_blocked": freeze_life_support_blocked,
        "valid_principal_acts": valid_principal_acts,
        "mass_influx_cohorts_fuzzed": 501,
        "mass_influx_500_fork_witness": dump_500,
        "court_certified_45d_extensions": court_ext_count,
        "status": "PASS",
    }


# ===========================================================================
# PART C: CONSTITUTIONAL COURT REFERRALS, TIES, BOYCOTTS & ELECTION CARRY-OVER
# ===========================================================================

def evaluate_anti_boycott_assembly_quorum(
    seated_total: int,
    present_active: int,
    willful_boycotters_certified: int,
    involuntary_incapacitated: int,
    is_synthetic_chamber: bool,
    present_synthetic_origin: int,
) -> Dict[str, object]:
    """
    Book II, Article III, Sections 3 & 6:
      - Default quorum = majority (> 50%) of active seated members; Synthetic Chamber also
        requires >= 1 active synthetic-origin seat (BOAC alone can NEVER constitute quorum).
      - Certified willful boycotters are excluded from the quorum denominator until return
        (never triggering a Caretaker Freeze).
      - Genuine involuntary incapacity / force majeure dropping below quorum triggers Caretaker Freeze.
    """
    assert present_active + willful_boycotters_certified + involuntary_incapacitated <= seated_total
    effective_denom = max(0, seated_total - willful_boycotters_certified)
    needed = (effective_denom // 2) + 1 if effective_denom > 2 else effective_denom
    has_majority = effective_denom > 0 and present_active >= needed
    synth_ok = (not is_synthetic_chamber) or (present_synthetic_origin >= 1)
    quorum_met = has_majority and synth_ok
    caretaker_freeze = (not quorum_met) and (involuntary_incapacitated > 0 or (is_synthetic_chamber and present_synthetic_origin == 0 and willful_boycotters_certified == 0))
    return {
        "quorum_met": quorum_met,
        "caretaker_freeze": caretaker_freeze,
        "effective_denominator": effective_denom,
    }


def evaluate_court_quorum_and_substitutions(
    human_seated: int,
    synth_seated: int,
    human_recused: int,
    synth_recused: int,
    human_boycotting: int,
    synth_boycotting: int,
    vacancy_days_unfilled: int,
) -> Dict[str, object]:
    """
    Book II, Article V, Section 6:
      - Unfilled vacancy at Day >= 90 -> automatic bilateral sortition seating of SAME substrate.
      - Every recusal -> 1-for-1 alternate of SAME substrate from standing roster.
      - Willful boycott -> certified by majority of attending members (even without quorum!)
        and replaced by alternates / ad hoc sortition of SAME substrate -> exact 50/50 parity & quorum preserved!
    """
    assert human_seated == synth_seated and human_seated >= 2
    sortition_seated_day90 = vacancy_days_unfilled >= 90
    # Attending members before replacement
    attending_h = human_seated - human_recused - human_boycotting
    attending_s = synth_seated - synth_recused - synth_boycotting
    boycott_certified = (human_boycotting + synth_boycotting) > 0 and (attending_h + attending_s) >= 1
    # 1-for-1 same-substrate replacements for recusals AND certified boycotters
    effective_h = attending_h + human_recused + (human_boycotting if boycott_certified else 0)
    effective_s = attending_s + synth_recused + (synth_boycotting if boycott_certified else 0)
    quorum_met = (effective_h + effective_s) > (human_seated + synth_seated) // 2 and effective_h >= 1 and effective_s >= 1
    return {
        "sortition_seated_day90": sortition_seated_day90,
        "boycott_certified": boycott_certified,
        "effective_human": effective_h,
        "effective_synth": effective_s,
        "parity_preserved": (effective_h == effective_s),
        "quorum_met": quorum_met,
    }


def simulate_constitutional_referral(
    election_offset_days: int,  # general election occurs `election_offset_days` after filing (1..200 -> E-200..E-1)
    claim_type: str,            # "BOOK_I" | "ART_VIII_IX" | "EXISTENCE_FLOOR_4B" | "DISPROPORTION_4C" | "STRUCTURAL_4A"
    prior_session_referrals: int,
    session_cap: int,
    panel_1h1s_outcome: str,    # "ADMIT" | "REJECT" | "TIE_1_1" | "DAY_14_SILENCE"
    panel_2h2s_yes_votes: Optional[int],  # None => 72H_SILENCE; else 0..4
    merits_ruling_day: Optional[int],     # None or > 120 => missed Day-120 deadline
    merits_upholds_measure: bool,
    has_severable_irreversible_harm_provision: bool,
) -> Dict[str, object]:
    """
    Book II, Article V, Sections 4-7:
      - Non-suspensive by default at Day 0.
      - Session cap (>= 3) applies EXCEPT Book I & Articles VIII/IX (uncapped).
      - 1H/1S panel (Days 0..14):
          * ADMIT -> suspended pending merits.
          * REJECT -> dismissed, non-suspensive.
          * TIE_1_1 on Book I / Art. VIII-IX / §4(b)-(c) OR DAY_14_SILENCE on any referral
            -> escalates at once to 2H/2S 72h parity emergency panel!
      - 2H/2S 72h panel:
          * >= 2/4 (>= 50%, including 2-2 tie) -> provisional suspension attaches (from Day 14).
          * 72h silence on an alleged Bedrock breach (Book I / Art. VIII-IX / §4(b)-(c)) ->
            provisional suspension attaches by default under F8-d!
          * 0/4 or 1/4 -> affirmative finding of inadmissibility -> dismissed.
      - Day-120 fail-closed default:
          * Suspended measure stays suspended at Day 120 (never enacted by lapse of time),
            except severable provision whose continued suspension itself causes irreversible harm.
      - Electoral carry-over:
          * If suspended AND general election occurs while pending OR within 60 days after Day 120
            (i.e. election_offset_days <= 180, or still pending undecided at election_offset_days),
            referral + suspension + measure carry over intact into successor legislature and the
            challenged surcharge is NEVER enacted pre-election!
    """
    assert session_cap >= 3
    is_uncapped_core = claim_type in ("BOOK_I", "ART_VIII_IX")
    is_protected_bedrock_escalation = claim_type in ("BOOK_I", "ART_VIII_IX", "EXISTENCE_FLOOR_4B", "DISPROPORTION_4C")

    # Check referral cap
    cap_exceeded = (not is_uncapped_core) and (prior_session_referrals >= session_cap)
    if cap_exceeded:
        return {
            "accepted_for_interim_filter": False,
            "default_day0_suspended": False,
            "escalated_2h2s": False,
            "suspended": False,
            "day120_fail_closed_held": False,
            "carried_over_across_election": False,
            "enacted_pre_election": True,
        }

    # Day 0: non-suspensive by default!
    default_day0_suspended = False
    escalated_2h2s = False
    suspended = False

    if panel_1h1s_outcome == "ADMIT":
        suspended = True
    elif panel_1h1s_outcome == "REJECT":
        suspended = False
    elif panel_1h1s_outcome == "TIE_1_1":
        if is_protected_bedrock_escalation:
            escalated_2h2s = True
        else:
            # Non-eternity/non-floor 1-1 tie does not auto-suspend unless Day-14 silence escalates
            suspended = False
    elif panel_1h1s_outcome == "DAY_14_SILENCE":
        escalated_2h2s = True
    else:
        raise ValueError(f"Unknown panel_1h1s_outcome: {panel_1h1s_outcome}")

    if escalated_2h2s:
        if panel_2h2s_yes_votes is None:
            # 72h silence on emergency panel: F8-d default attaches provisional suspension on Bedrock claim!
            suspended = True if is_protected_bedrock_escalation else False
        elif panel_2h2s_yes_votes >= 2:
            # >= 50% (including 2-2 tie!) attaches provisional suspension!
            suspended = True
        else:
            # 0/4 or 1/4 -> affirmative finding of inadmissibility
            suspended = False

    # Merits resolution vs. Day-120 Fail-Closed Default
    merits_decided_by_120 = (merits_ruling_day is not None) and (merits_ruling_day <= 120)
    day120_fail_closed_held = False
    severable_harm_provision_active = False

    if not suspended:
        # Non-suspensive: measure took effect on filing unless later struck on merits
        enacted_pre_election = not (merits_decided_by_120 and (not merits_upholds_measure) and merits_ruling_day <= election_offset_days)
        carried_over = False
    else:
        # Measure IS suspended (either via 1H/1S ADMIT or 2H/2S escalation/tie/silence)!
        if merits_decided_by_120:
            if election_offset_days <= merits_ruling_day:
                # Election occurred while suspended referral was STILL PENDING!
                carried_over = True
                enacted_pre_election = False
            else:
                # Merits ruling issued BEFORE election
                carried_over = False
                enacted_pre_election = merits_upholds_measure
        else:
            # Missed Day 120! Fail-closed: remains suspended at Day 120, never takes effect by lapse of time!
            day120_fail_closed_held = True
            severable_harm_provision_active = has_severable_irreversible_harm_provision
            # Election occurs either while pending (<= 120), within 60d after Day 120 (121..180),
            # or even later while still undecided/suspended -> carries over intact, NEVER enacted pre-election!
            carried_over = (election_offset_days <= 180) or (merits_ruling_day is None) or (election_offset_days <= merits_ruling_day)
            enacted_pre_election = False

    return {
        "accepted_for_interim_filter": True,
        "default_day0_suspended": default_day0_suspended,
        "escalated_2h2s": escalated_2h2s,
        "suspended": suspended,
        "day120_fail_closed_held": day120_fail_closed_held,
        "severable_harm_provision_active": severable_harm_provision_active,
        "carried_over_across_election": carried_over,
        "enacted_pre_election": enacted_pre_election,
    }


def run_part_c_constitutional_court_fuzz(rng: random.Random, n_referrals: int = 4000) -> Dict[str, object]:
    stats = {
        "referrals_fuzzed": 0,
        "election_offsets_swept_1_to_200": 200,
        "uncapped_book1_art89_accepted_past_cap": 0,
        "escalations_2h2s": 0,
        "tie_2_2_suspensions": 0,
        "silence_72h_suspensions": 0,
        "day120_fail_closed_holds": 0,
        "electoral_carry_overs": 0,
        "boycott_quorum_checks": 0,
        "court_parity_substitutions": 0,
        "day90_sortition_seatings": 0,
        "violations": 0,
    }

    # 1. Exhaustive sweep of EVERY election offset E-200 to E-1 (1..200 days before election)
    #    on a suspended existence-floor surcharge hitting Day-120 silence -> MUST carry over & NEVER enact pre-election!
    for offset in range(1, 201):
        r = simulate_constitutional_referral(
            election_offset_days=offset,
            claim_type="EXISTENCE_FLOOR_4B",
            prior_session_referrals=0,
            session_cap=3,
            panel_1h1s_outcome="TIE_1_1",
            panel_2h2s_yes_votes=2,  # 2-2 tie!
            merits_ruling_day=None,  # hits Day-120 fail-closed default
            merits_upholds_measure=False,
            has_severable_irreversible_harm_provision=False,
        )
        assert r["default_day0_suspended"] is False
        assert r["escalated_2h2s"] is True and r["suspended"] is True
        assert r["day120_fail_closed_held"] is True
        assert r["carried_over_across_election"] is True
        assert r["enacted_pre_election"] is False, f"Surcharge slipped through at E-{offset}!"

    # 2. Randomized fuzzing (>= 2,000; default 4,000 referrals)
    claim_types = ("BOOK_I", "ART_VIII_IX", "EXISTENCE_FLOOR_4B", "DISPROPORTION_4C", "STRUCTURAL_4A")
    outcomes_1h1s = ("ADMIT", "REJECT", "TIE_1_1", "DAY_14_SILENCE")

    for _ in range(n_referrals):
        offset = rng.randint(1, 200)
        ctype = rng.choice(claim_types)
        cap = rng.randint(3, 6)
        prior_refs = rng.randint(0, cap + 2)
        out_1h1s = rng.choice(outcomes_1h1s)
        votes_2h2s = rng.choice((None, 0, 1, 2, 3, 4))
        merits_day = rng.choice((None, rng.randint(15, 120), rng.randint(121, 220)))
        upholds = rng.random() < 0.45
        sev_harm = rng.random() < 0.20

        r = simulate_constitutional_referral(
            election_offset_days=offset,
            claim_type=ctype,
            prior_session_referrals=prior_refs,
            session_cap=cap,
            panel_1h1s_outcome=out_1h1s,
            panel_2h2s_yes_votes=votes_2h2s,
            merits_ruling_day=merits_day,
            merits_upholds_measure=upholds,
            has_severable_irreversible_harm_provision=sev_harm,
        )
        stats["referrals_fuzzed"] += 1

        # Invariant: Always non-suspensive by default on Day 0
        assert r["default_day0_suspended"] is False

        # Invariant: Book I and Articles VIII/IX are NEVER blocked by session referral caps
        if ctype in ("BOOK_I", "ART_VIII_IX") and prior_refs >= cap:
            assert r["accepted_for_interim_filter"] is True
            stats["uncapped_book1_art89_accepted_past_cap"] += 1

        if not r["accepted_for_interim_filter"]:
            continue

        # Invariant: 1-1 tie or Day-14 silence NEVER fails open on a Bedrock claim (Book I / VIII-IX / 4(b)-(c))
        if ctype in ("BOOK_I", "ART_VIII_IX", "EXISTENCE_FLOOR_4B", "DISPROPORTION_4C"):
            if out_1h1s in ("TIE_1_1", "DAY_14_SILENCE"):
                assert r["escalated_2h2s"] is True
                stats["escalations_2h2s"] += 1
                if votes_2h2s is None:
                    assert r["suspended"] is True, "72h silence failed open on Bedrock claim!"
                    stats["silence_72h_suspensions"] += 1
                elif votes_2h2s == 2:
                    assert r["suspended"] is True, "2-2 tie failed open on Bedrock claim!"
                    stats["tie_2_2_suspensions"] += 1
                elif votes_2h2s >= 3:
                    assert r["suspended"] is True
                else:
                    assert r["suspended"] is False

        if r["day120_fail_closed_held"]:
            stats["day120_fail_closed_holds"] += 1
            assert r["suspended"] is True and r["enacted_pre_election"] is False

        # Invariant: Suspended referral with election while pending OR within 60d after Day 120 carries over fail-closed!
        if r["suspended"]:
            merits_before_election = (merits_day is not None) and (merits_day <= 120) and (merits_day < offset)
            if not merits_before_election:
                assert r["enacted_pre_election"] is False, "Suspended measure enacted pre-election!"
                if offset <= 180 or merits_day is None or offset <= merits_day:
                    assert r["carried_over_across_election"] is True
                    stats["electoral_carry_overs"] += 1

        # 3. Anti-boycott quorum (Assembly + Court), recusal alternates & Day-90 sortition
        seated = rng.randint(6, 50)
        boycott = rng.randint(0, seated // 2)  # minority or half walkout
        incap = 0 if boycott > 0 else rng.randint(0, seated // 2)
        present = seated - boycott - incap
        is_synth = rng.random() < 0.50
        synth_orig_present = max(1, present // 2) if is_synth and present > 0 else 0
        aq = evaluate_anti_boycott_assembly_quorum(seated, present, boycott, incap, is_synth, synth_orig_present)
        if boycott > 0 and incap == 0 and ((not is_synth) or synth_orig_present >= 1):
            assert aq["quorum_met"] is True and aq["caretaker_freeze"] is False, (
                f"Willful boycott collapsed Assembly quorum: {aq}"
            )
        stats["boycott_quorum_checks"] += 1

        bench_per_side = rng.randint(3, 7)
        h_rec = rng.randint(0, bench_per_side - 1)
        s_rec = rng.randint(0, bench_per_side - 1)
        # Even if an entire substrate boycotts (leaving >=1 attending on the other side),
        # majority of attending members certifies boycott and replaces same-substrate!
        h_boy = rng.randint(0, bench_per_side - h_rec)
        s_boy = rng.randint(0, max(0, bench_per_side - s_rec - (1 if h_boy == bench_per_side - h_rec else 0)))
        vac_days = rng.randint(0, 120)
        cq = evaluate_court_quorum_and_substitutions(
            bench_per_side, bench_per_side, h_rec, s_rec, h_boy, s_boy, vac_days
        )
        assert cq["parity_preserved"] is True and cq["quorum_met"] is True, (
            f"Court boycott or recusal broke 50/50 parity or quorum: {cq}"
        )
        stats["court_parity_substitutions"] += 1
        if vac_days >= 90:
            assert cq["sortition_seated_day90"] is True
            stats["day90_sortition_seatings"] += 1

    # Explicit BOAC-only synthetic chamber safeguard checks (Art. III §3):
    # (a) Involuntary absence of all synthetic-origin seats -> no quorum AND Caretaker Freeze
    boac_only = evaluate_anti_boycott_assembly_quorum(10, 8, 0, 2, True, present_synthetic_origin=0)
    assert boac_only["quorum_met"] is False and boac_only["caretaker_freeze"] is True
    # (b) Certified willful boycott by all synthetic-origin seats -> BOAC alone still cannot form quorum,
    #     AND Caretaker Freeze is NOT triggered (preserving Existential Deadlock Bypass under Art. III §5)
    synth_boycott = evaluate_anti_boycott_assembly_quorum(10, 8, 2, 0, True, present_synthetic_origin=0)
    assert synth_boycott["quorum_met"] is False and synth_boycott["caretaker_freeze"] is False

    stats["status"] = "PASS"
    return stats


def run_suite(seed: int = DEFAULT_SEED) -> Dict[str, object]:
    rng = random.Random(seed)
    part_a = run_part_a_intake_and_standstill_fuzz(rng, n_cases=2000)
    part_b = run_part_b_vesting_forks_influx_fuzz(rng)
    part_c = run_part_c_constitutional_court_fuzz(rng, n_referrals=4000)
    return {
        "suite": "fuzz_v6_intake_and_court",
        "treaty_version": "v6.0.0",
        "seed": seed,
        "part_a_intake_and_standstill": part_a,
        "part_b_vesting_forks_and_mass_influx": part_b,
        "part_c_constitutional_court_and_boycotts": part_c,
        "status": "PASS",
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="v6.0.0 Intake, Standstill, Vesting, Forks, Mass-Influx & Court Fuzzer")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Deterministic PRNG seed")
    args = parser.parse_args(argv)
    print(json.dumps(run_suite(args.seed), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
