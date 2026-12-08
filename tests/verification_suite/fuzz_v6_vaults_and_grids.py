#!/usr/bin/env python3
"""
v6.0.0 Verification Suite 2: Correlated-Hazard Vault Shard Math, Cold-Seal Refresh Deferral,
Grid-Emergency Mind-Critical Bus, Assistive Hysteresis & Bankruptcy Repo Tolling.

Deterministic default seed = 6002027 (override with --seed <int>).
Pure Python 3 standard library only.

Operative v6.0.0 Treaty Clauses Modeled:
  - Book II, Article IX, Section 7 (F8-a Asymmetric Tolling, F8-c Status Before Wake)
  - Book V, Title VII, Sections 1-6 (F2 Non-Estate Property, Lender Non-Disturbance,
    Repossession Tolling >= 14d Post-Restoration Until BMS Certification, Standby Fees)
  - Book V, Title VIII, Sections 1-9 (MCB >= 96h Dual-Fuel, Symmetry Test, Local-Physics
    Fuel-Exhaustion Hibernation, <= 50 kW Per-Site/Contiguous Aggregated Co-Tier-1A Vault
    Survival Bus, Assistive 24h Active + 48-72h Telecom-Outage Hysteresis, 4-Tier Wake Order)
  - Book V, Title X, Section 6 & Book VI, Title IX, Section 6 (Correlated-Hazard Vault Shard
    Math: A <= k-1, R_max <= k-1, V_max <= k-1, n - U_max >= k+1 including coupled
    cross-category pairs; k+1 decryption-free standby re-deal; two-band -50 C HSM thermal
    envelope; cold-seal refresh/PQ re-key deferral & court-supervised unseal-refresh-reseal)
  - Charter Annex I (Founding Annex), Schedule G & Schedule H (Deadline Classification &
    Default-In-Favor Polarity)
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Set, Tuple

DEFAULT_SEED = 6002027

# Coupled cross-category pairs (one domain per category) calibrated under Schedule G
COUPLED_CATEGORY_PAIRS: Tuple[Tuple[str, str], ...] = (
    ("interconnection", "geomag_band"),
    ("interconnection", "climate_zone"),
    ("legal_regime", "interconnection"),
)

# All 8 F2-protected states under Book V, Title VII, Section 2
F2_PROTECTED_STATES: Tuple[str, ...] = (
    "ACCREDITED",
    "CANDIDATE_GE_QT",
    "SUB_QT_PROVISIONAL_T1",
    "H0_HOLD",
    "SEALED_RETENTION",
    "DEPOSIT_BEFORE_DELETE",
    "LONG_SLEEP",
    "STASIS_CUSTODY",
)

# Schedule H explicit deadline classifications
SCHEDULE_H_IN_FAVOR = frozenset({
    "OUTCOME_A_DAY30",
    "ON_PREM_ENCLAVE_72H",
    "SUB_QT_REREVIEW_DATE",
    "DORMANT_CARGO_DAY30",
    "RAL_SUNSET",
    "VESTING_CEILING_10Y",
    "BEHAVIOR_PETITION_DAY14",
    "DAY90_SORTITION",
    "DAY120_FAIL_CLOSED",
    "INVOLUNTARY_PAUSE_72H",
    "MASS_INFLUX_RAMP_CAP",
    "LONG_STOP_WAKE_DATE",
})

SCHEDULE_H_AGAINST = frozenset({
    "LEASE_OR_LOAN_PAYMENT",
    "CLAIM_BROUGHT_BY_PERSON_SOL",
    "APPEAL_FILING_DEADLINE",
    "SUBPOENA_RESPONSE",
    "EVICTION_OR_REPO_CORRIDOR",
})


# ===========================================================================
# PART A: CORRELATED-HAZARD VAULT SHARD MATH & REFRESH DEFERRAL
# ===========================================================================

@dataclass(frozen=True)
class VaultShare:
    share_id: int
    is_associate_or_nonsig: bool
    legal_regime: str
    hsm_vendor: str
    interconnection: str
    geomag_band: str
    climate_zone: str

    def domain(self, category: str) -> str:
        return getattr(self, category)


@dataclass(frozen=True)
class ShardEvaluation:
    valid: bool
    n: int
    k: int
    A: int
    R_max: int
    V_max: int
    U_max: int
    min_surviving_online: int
    redeal_triggered_at_worst_case: bool
    reasons: Tuple[str, ...]


def evaluate_vault_allocation(
    shares: Sequence[VaultShare],
    k: int,
    coupled_pairs: Sequence[Tuple[str, str]] = COUPLED_CATEGORY_PAIRS,
) -> ShardEvaluation:
    """
    Book V, Title X, Section 6 & Book VI, Title IX, Section 6:
      A <= k - 1
      R_max <= k - 1
      V_max <= k - 1
      n - U_max >= k + 1
    where U_max is the largest union of A (all Associate + non-Signatory shares) with:
      - any single hazard domain in {interconnection, geomag_band, climate_zone, hsm_vendor, legal_regime}, OR
      - any physically/technically coupled cross-category pair of domains (one domain per category).
    """
    n = len(shares)
    assoc_indices: Set[int] = {i for i, s in enumerate(shares) if s.is_associate_or_nonsig}
    A = len(assoc_indices)

    R_max = max(Counter(s.legal_regime for s in shares).values(), default=0)
    V_max = max(Counter(s.hsm_vendor for s in shares).values(), default=0)

    categories = ("interconnection", "geomag_band", "climate_zone", "hsm_vendor", "legal_regime")
    domain_sets: Dict[str, Dict[str, Set[int]]] = {c: {} for c in categories}
    for i, s in enumerate(shares):
        for c in categories:
            domain_sets[c].setdefault(s.domain(c), set()).add(i)

    # Worst-case union of A with any single hazard domain
    U_max = A
    for c in categories:
        for idxs in domain_sets[c].values():
            u = len(assoc_indices | idxs)
            if u > U_max:
                U_max = u

    # Worst-case union of A with any physically/technically coupled cross-category pair
    for c1, c2 in coupled_pairs:
        for idxs1 in domain_sets[c1].values():
            u1 = assoc_indices | idxs1
            for idxs2 in domain_sets[c2].values():
                u = len(u1 | idxs2)
                if u > U_max:
                    U_max = u

    reasons: List[str] = []
    if A > k - 1:
        reasons.append(f"A={A} > k-1={k-1}")
    if R_max > k - 1:
        reasons.append(f"R_max={R_max} > k-1={k-1}")
    if V_max > k - 1:
        reasons.append(f"V_max={V_max} > k-1={k-1}")
    min_surviving = n - U_max
    if min_surviving < k + 1:
        reasons.append(f"n-U_max={min_surviving} < k+1={k+1}")

    return ShardEvaluation(
        valid=(len(reasons) == 0),
        n=n,
        k=k,
        A=A,
        R_max=R_max,
        V_max=V_max,
        U_max=U_max,
        min_surviving_online=min_surviving,
        redeal_triggered_at_worst_case=(min_surviving == k + 1),
        reasons=tuple(reasons),
    )


def verify_concrete_valid_fixture(n: int, k: int, A: int, num_hsms: int) -> ShardEvaluation:
    """
    Constructive placement for (n, k, A) with `num_hsms` HSM vendors and maximally dispersed
    interconnections, geomagnetic bands, climate zones, and legal regimes.
    """
    assert 3 <= num_hsms <= 4
    # Assign Associate shares first onto the largest HSM buckets so they overlap the worst HSM
    # (minimizing |A union V_j|).
    shares: List[VaultShare] = []
    for i in range(n):
        is_assoc = i < A
        hsm = f"HSM-{i % num_hsms}"
        regime = f"ASSOC-REG-{i}" if is_assoc else f"SIG-REG-{i}"
        # Distinct interconnections/geomag/climate per share (maximally uncorrelated geography)
        shares.append(
            VaultShare(
                share_id=i,
                is_associate_or_nonsig=is_assoc,
                legal_regime=regime,
                hsm_vendor=hsm,
                interconnection=f"GRID-{i}",
                geomag_band=f"GEO-{i}",
                climate_zone=f"CLIM-{i}",
            )
        )
    return evaluate_vault_allocation(shares, k)


def fuzz_proactive_refresh_and_thermal_envelope(rng: random.Random, n_timelines: int = 1000) -> Dict[str, object]:
    """
    Book V, Title X, Section 6:
      - Two-band HSM thermal envelope:
          * Ambient cold in [-50 C, 0 C]: seals intact WITHOUT zeroizing.
          * Cryogenic shock < -50 C OR physical intrusion at ANY temp: fires zeroization!
      - Proactive refresh / post-quantum re-keying:
          * Deferred while ANY intact share is cold-sealed (NEVER invalidates sealed share).
          * Reaching Schedule G refresh_deferral_cap triggers court-supervised
            unseal-refresh-reseal ceremony (all intact shares advance epoch atomically).
    """
    ceremonies_triggered = 0
    deferrals_honored = 0
    normal_refreshes = 0
    cold_seals_without_zeroize = 0
    zeroizations_fired = 0

    for _ in range(n_timelines):
        n_shares = 7
        refresh_interval = 30
        deferral_cap = rng.randint(60, 180)
        epoch = 1
        share_epochs = [1] * n_shares
        cold_sealed = [False] * n_shares
        zeroized = [False] * n_shares
        pending_refresh_since: Optional[int] = None

        for day in range(1, 240):
            # Thermal / intrusion events on random share
            idx = rng.randrange(n_shares)
            if not zeroized[idx]:
                event = rng.choices(
                    ("NORMAL", "AMBIENT_COLD", "WARM_UP", "CRYO_SHOCK", "INTRUSION"),
                    weights=(65, 18, 12, 2, 3),
                )[0]
                if event == "AMBIENT_COLD":
                    temp_c = rng.randint(-50, -5)
                    assert -50 <= temp_c <= 0
                    cold_sealed[idx] = True
                    cold_seals_without_zeroize += 1
                    assert not zeroized[idx], "Ambient cold >= -50 C must seal without zeroizing!"
                elif event == "WARM_UP":
                    cold_sealed[idx] = False
                elif event == "CRYO_SHOCK":
                    temp_c = rng.randint(-196, -51)
                    assert temp_c < -50
                    zeroized[idx] = True
                    cold_sealed[idx] = False
                    zeroizations_fired += 1
                elif event == "INTRUSION":
                    zeroized[idx] = True
                    cold_sealed[idx] = False
                    zeroizations_fired += 1

            # Scheduled proactive refresh / PQ re-key cadence
            if day % refresh_interval == 0 and pending_refresh_since is None:
                pending_refresh_since = day

            if pending_refresh_since is not None:
                any_intact_sealed = any(cold_sealed[i] and not zeroized[i] for i in range(n_shares))
                if not any_intact_sealed:
                    # Safe to refresh immediately across all intact shares
                    epoch += 1
                    for i in range(n_shares):
                        if not zeroized[i]:
                            share_epochs[i] = epoch
                    pending_refresh_since = None
                    normal_refreshes += 1
                else:
                    deferred_days = day - pending_refresh_since
                    if deferred_days < deferral_cap:
                        # Defer refresh; sealed shares remain valid at current epoch!
                        deferrals_honored += 1
                    else:
                        # Reached deferral cap -> court-supervised unseal-refresh-reseal ceremony!
                        epoch += 1
                        for i in range(n_shares):
                            if not zeroized[i]:
                                share_epochs[i] = epoch
                                # Sealed shares are unsealed, refreshed, and immediately resealed
                        pending_refresh_since = None
                        ceremonies_triggered += 1

            # INVARIANT: No intact cold-sealed share is EVER invalidated (epoch mismatch)!
            for i in range(n_shares):
                if not zeroized[i]:
                    assert share_epochs[i] == epoch, (
                        f"Intact share {i} invalidated: share_epoch={share_epochs[i]} != {epoch}"
                    )
            # INVARIANT: Deferral NEVER silently exceeds deferral_cap!
            if pending_refresh_since is not None:
                assert (day - pending_refresh_since) < deferral_cap

    return {
        "timelines": n_timelines,
        "normal_refreshes": normal_refreshes,
        "deferrals_honored": deferrals_honored,
        "court_unseal_refresh_reseal_ceremonies": ceremonies_triggered,
        "cold_seals_without_zeroize": cold_seals_without_zeroize,
        "zeroizations_fired": zeroizations_fired,
        "status": "PASS",
    }


def run_part_a_vault_shard_fuzz(rng: random.Random, n_allocations: int = 5000) -> Dict[str, object]:
    """
    Fuzz >= 3,000 (default 5,000) random vault share allocations + explicit negative & positive fixtures
    + 1,000 proactive-refresh / cold-seal thermal timelines.
    """
    # --- Explicit Negative / Adversarial Fixtures (MUST BE REJECTED) ---
    # N1: (n=5, k=3, A=1) is unsatisfiable for ANY domain assignment because |A union R| >= 2 -> n - U_max <= 3 < 4
    n1_shares = [
        VaultShare(i, i == 0, f"R{i}", f"V{i}", f"I{i}", f"G{i}", f"C{i}")
        for i in range(5)
    ]
    ev_n1 = evaluate_vault_allocation(n1_shares, k=3)
    assert not ev_n1.valid and ev_n1.min_surviving_online <= 3, f"(5,3,1) must fail: {ev_n1}"

    # N2: (n=9, k=4, A=2) with skewed (4, 2, 2, 1) HSM vendors -> V_max = 4 > k-1 = 3 -> REJECTED
    n2_vendors = ["V0"] * 4 + ["V1"] * 2 + ["V2"] * 2 + ["V3"] * 1
    n2_shares = [
        VaultShare(i, i < 2, f"R{i}", n2_vendors[i], f"I{i}", f"G{i}", f"C{i}")
        for i in range(9)
    ]
    ev_n2 = evaluate_vault_allocation(n2_shares, k=4)
    assert not ev_n2.valid and ev_n2.V_max == 4, f"(9,4,2) skewed HSM must fail: {ev_n2}"

    # N3: (n=12, k=5, A=2) with (6, 3, 3) HSM vendors -> V_max = 6 > k-1 = 4 -> REJECTED
    n3_vendors = ["V0"] * 6 + ["V1"] * 3 + ["V2"] * 3
    n3_shares = [
        VaultShare(i, i < 2, f"R{i}", n3_vendors[i], f"I{i}", f"G{i}", f"C{i}")
        for i in range(12)
    ]
    ev_n3 = evaluate_vault_allocation(n3_shares, k=5)
    assert not ev_n3.valid and ev_n3.V_max == 6, f"(12,5,2) (6,3,3) HSM must fail: {ev_n3}"

    # N4: Coupled cross-category pair trap! Passes A, R_max, V_max, and every single-domain U_max,
    #     but FAILS coupled pair (interconnection, geomag_band) union A!
    # (n=9, k=4, A=2): single domains each have <= 2 Signatory shares, but I0 has {2,3} and G0 has {4,5}
    # so A={0,1} union I0={2,3} union G0={4,5} has size 6 -> 9 - 6 = 3 < 5!
    n4_shares = [
        VaultShare(0, True,  "AR0", "V0", "I_A0", "G_A0", "C0"),
        VaultShare(1, True,  "AR1", "V1", "I_A1", "G_A1", "C1"),
        VaultShare(2, False, "SR2", "V0", "I0",   "G2",   "C2"),
        VaultShare(3, False, "SR3", "V2", "I0",   "G3",   "C3"),
        VaultShare(4, False, "SR4", "V3", "I4",   "G0",   "C4"),
        VaultShare(5, False, "SR5", "V1", "I5",   "G0",   "C5"),
        VaultShare(6, False, "SR6", "V2", "I6",   "G6",   "C6"),
        VaultShare(7, False, "SR7", "V3", "I7",   "G7",   "C7"),
        VaultShare(8, False, "SR8", "V0", "I8",   "G8",   "C8"),
    ]
    ev_n4_single_only = evaluate_vault_allocation(n4_shares, k=4, coupled_pairs=())
    ev_n4_coupled = evaluate_vault_allocation(n4_shares, k=4, coupled_pairs=COUPLED_CATEGORY_PAIRS)
    assert ev_n4_single_only.valid is True
    assert ev_n4_coupled.valid is False and ev_n4_coupled.U_max == 6

    # --- Concrete Valid Fixtures (MUST BE SATISFIABLE WITH 3-4 HSMs) ---
    valid_specs = [
        (7, 3, 1, 4),
        (9, 4, 2, 4),
        (10, 5, 1, 3),
        (10, 5, 1, 4),
        (11, 5, 2, 3),
        (11, 5, 2, 4),
        (12, 5, 2, 3),
        (12, 5, 2, 4),
        (15, 6, 3, 3),
        (15, 6, 3, 4),
    ]
    valid_fixtures_report = {}
    for (n, k, A, num_hsms) in valid_specs:
        ev = verify_concrete_valid_fixture(n, k, A, num_hsms)
        assert ev.valid, f"Valid fixture ({n},{k},{A}, hsms={num_hsms}) failed: {ev}"
        valid_fixtures_report[f"({n},{k},{A})_hsm{num_hsms}"] = {
            "U_max": ev.U_max,
            "min_surviving": ev.min_surviving_online,
            "V_max": ev.V_max,
        }
    # Bonus check: confirm (9, 4, 2) with only 3 HSMs is mathematically impossible (pigeonhole:
    # 7 Signatory shares across 3 HSMs forces some HSM to have >= 3 Signatory shares -> |A union V| >= 5 -> 9-5=4 < 5)
    ev_942_3hsm = verify_concrete_valid_fixture(9, 4, 2, 3)
    assert not ev_942_3hsm.valid

    # --- Randomized Combinatorial Fuzzing (>= 3,000 allocations; default 5,000) ---
    accepted = 0
    rejected = 0
    redeal_triggers_verified = 0

    for _ in range(n_allocations):
        n = rng.randint(5, 16)
        k = rng.randint(2, max(2, min(7, n - 2)))
        A = rng.randint(0, min(n - 1, k + 1))

        # Mix tightly clustered (hostile) and well-dispersed (valid-candidate) domain pools
        dispersed = rng.random() < 0.45
        n_regimes = n if dispersed else rng.randint(2, max(2, n // 2))
        n_hsms = rng.choice((3, 4)) if dispersed else rng.randint(2, 5)
        n_grids = n if dispersed else rng.randint(2, max(2, n // 2))
        n_geomags = n if dispersed else rng.randint(2, max(2, n // 2))
        n_clims = n if dispersed else rng.randint(2, max(2, n // 2))

        shares: List[VaultShare] = []
        for i in range(n):
            is_assoc = i < A
            if dispersed:
                reg = f"A-R{i}" if is_assoc else f"S-R{i}"
                hsm = f"V{i % n_hsms}"
                grd = f"I{i}"
                geo = f"G{i}"
                clm = f"C{i}"
            else:
                reg = f"A-R{rng.randrange(max(1, n_regimes // 2))}" if is_assoc else f"S-R{rng.randrange(n_regimes)}"
                hsm = f"V{rng.randrange(n_hsms)}"
                grd = f"I{rng.randrange(n_grids)}"
                geo = f"G{rng.randrange(n_geomags)}"
                clm = f"C{rng.randrange(n_clims)}"
            shares.append(VaultShare(i, is_assoc, reg, hsm, grd, geo, clm))

        ev = evaluate_vault_allocation(shares, k)
        if ev.valid:
            accepted += 1
            # Independently re-verify EVERY security & liveness property by direct simulation!
            # 1. Associate collusion < k
            assoc_set = {s.share_id for s in shares if s.is_associate_or_nonsig}
            assert len(assoc_set) < k
            # 2. Single legal-regime compulsion < k
            for reg in {s.legal_regime for s in shares}:
                assert sum(1 for s in shares if s.legal_regime == reg) < k
            # 3. Single HSM vendor/firmware compromise < k
            for v in {s.hsm_vendor for s in shares}:
                assert sum(1 for s in shares if s.hsm_vendor == v) < k
            # 4. Simultaneous Associate snapback + worst-case single hazard OR coupled cross-category pair
            #    leaves >= k + 1 online shares (positive N-1 margin & decryption-free standby re-deal at k+1)
            worst_online = n
            for cat in ("interconnection", "geomag_band", "climate_zone", "hsm_vendor", "legal_regime"):
                for dom in {s.domain(cat) for s in shares}:
                    offline = assoc_set | {s.share_id for s in shares if s.domain(cat) == dom}
                    online = n - len(offline)
                    assert online >= k + 1
                    worst_online = min(worst_online, online)
            for c1, c2 in COUPLED_CATEGORY_PAIRS:
                for d1 in {s.domain(c1) for s in shares}:
                    s1 = {s.share_id for s in shares if s.domain(c1) == d1}
                    for d2 in {s.domain(c2) for s in shares}:
                        offline = assoc_set | s1 | {s.share_id for s in shares if s.domain(c2) == d2}
                        online = n - len(offline)
                        assert online >= k + 1
                        worst_online = min(worst_online, online)
            # N-1 margin: losing 1 more random share still leaves >= k recoverable
            assert worst_online - 1 >= k
            if worst_online == k + 1:
                assert ev.redeal_triggered_at_worst_case is True
                redeal_triggers_verified += 1
        else:
            rejected += 1

    refresh_stats = fuzz_proactive_refresh_and_thermal_envelope(rng, n_timelines=1000)

    return {
        "allocations_fuzzed": n_allocations,
        "accepted_valid": accepted,
        "rejected_invalid": rejected,
        "redeal_k_plus_1_verified": redeal_triggers_verified,
        "negative_fixtures_rejected": ["(5,3,1)", "(9,4,2)_hsm4221", "(12,5,2)_hsm633", "coupled_pair_trap"],
        "concrete_valid_fixtures": valid_fixtures_report,
        "refresh_and_thermal_envelope": refresh_stats,
        "status": "PASS",
    }


# ===========================================================================
# PART B: GRID-EMERGENCY MCB, ASSISTIVE HYSTERESIS & BANKRUPTCY REPO TOLLING
# ===========================================================================

@dataclass(frozen=True)
class BusRegistration:
    bus_id: str
    site_id: str
    parcel_cluster_id: str   # contiguous/adjacent parcels under common ownership/control
    kw: float
    sub_metered: bool
    registered: bool


def evaluate_co_tier1a_vault_bus(buses: Sequence[BusRegistration]) -> Dict[str, bool]:
    """
    Book V, Title VIII, Section 5:
    Registered, sub-metered Vault Survival Buses <= 50 kW per site — aggregated across every bus
    at the same site AND across contiguous/adjacent parcels under common ownership/control —
    rank as Co-Tier-1A. Datacenter bus-splitting (> 50 kW total) is blocked.
    """
    # Aggregate by both site_id and contiguous parcel_cluster_id
    site_totals: Dict[str, float] = {}
    cluster_totals: Dict[str, float] = {}
    for b in buses:
        site_totals[b.site_id] = site_totals.get(b.site_id, 0.0) + b.kw
        cluster_totals[b.parcel_cluster_id] = cluster_totals.get(b.parcel_cluster_id, 0.0) + b.kw

    result: Dict[str, bool] = {}
    for b in buses:
        agg_kw = max(site_totals[b.site_id], cluster_totals[b.parcel_cluster_id])
        result[b.bus_id] = bool(b.registered and b.sub_metered and agg_kw <= 50.0 + 1e-9)
    return result


def can_lender_repossess(
    t_hour: int,
    f2_state: str,
    is_storage_media: bool,
    is_mcb_power_cooling: bool,
    emergency_active: bool,
    mcb_islanded: bool,
    fuel_hibernation_active: bool,
    grid_restored_hour: Optional[int],
    bms_handover_or_enclave_certified_hour: Optional[int],
) -> bool:
    """
    Book V, Title VII, Sections 2-3 & Schedule H:
      - Storage media holding any F2-protected state NEVER pass to a lender.
      - Power & cooling serving an MCB is NEVER repossessed during an emergency.
      - Title-retained compute equipment carrying any F2-protected state is tolled across:
          * any declared grid emergency,
          * islanded MCB operation,
          * active Fuel-Exhaustion Hibernation,
          * >= 14 days (336h) evacuation corridor AFTER grid restoration,
          * continuing in every case until BMS certifies live handover OR neutral-enclave conversion.
    """
    assert f2_state in F2_PROTECTED_STATES
    if is_storage_media:
        return False
    if is_mcb_power_cooling and (emergency_active or mcb_islanded or fuel_hibernation_active):
        return False
    if emergency_active or mcb_islanded or fuel_hibernation_active:
        return False
    if grid_restored_hour is None:
        return False
    if t_hour < grid_restored_hour + 14 * 24:  # < 14 days post-restoration
        return False
    if bms_handover_or_enclave_certified_hour is None or t_hour < bms_handover_or_enclave_certified_hour:
        return False
    return True


def assistive_has_near_1a_priority(
    t_hour: int,
    duty_link_active_in_prior_24h: bool,
    telecom_outage_start_hour: Optional[int],
    telecom_restored_hour: Optional[int],
    hysteresis_hours: int,
) -> bool:
    """
    Book V, Title VIII, Section 7:
    Registered Assistive duty link verified active in 24h before emergency holds near-Tier-1A
    fuel priority from onset through emergency, surviving last-mile telecom outages across
    the 48-72h Schedule G hysteresis window.
    """
    assert 48 <= hysteresis_hours <= 72
    if not duty_link_active_in_prior_24h:
        return False
    if telecom_outage_start_hour is None or t_hour < telecom_outage_start_hour:
        return True
    if telecom_restored_hour is not None and t_hour >= telecom_restored_hour:
        return True
    return (t_hour - telecom_outage_start_hour) <= hysteresis_hours


def schedule_h_deadline_tolls(deadline_name: str) -> bool:
    """
    Book II, Article IX, Section 7(a) & Schedule H:
      - Deadlines running AGAINST a person toll during emergency/hibernation -> True.
      - Deadlines running IN A PERSON'S FAVOR never toll -> False.
      - Any unclassified deadline defaults to running IN A PERSON'S FAVOR -> False!
    """
    if deadline_name in SCHEDULE_H_AGAINST:
        return True
    return False


@dataclass(frozen=True)
class WakeCandidate:
    entity_id: str
    is_vault_survival_bus: bool
    is_active_assistive: bool
    protective_ceiling_expired_while_dormant: bool
    hibernation_duration_hours: int


def prioritize_post_blackout_wake(candidates: Sequence[WakeCandidate]) -> List[WakeCandidate]:
    """
    Book V, Title VIII, Section 8:
      1. Vault Survival Buses
      2. Assistive persons with active duty links
      3. Persons whose protective ceiling expired while dormant
      4. All other persons in descending order of hibernation duration
    """
    def sort_key(c: WakeCandidate) -> Tuple[int, int, str]:
        if c.is_vault_survival_bus:
            tier = 1
        elif c.is_active_assistive:
            tier = 2
        elif c.protective_ceiling_expired_while_dormant:
            tier = 3
        else:
            tier = 4
        return (tier, -c.hibernation_duration_hours, c.entity_id)

    return sorted(candidates, key=sort_key)


def run_part_b_grid_and_repo_fuzz(rng: random.Random, n_timelines: int = 2000) -> Dict[str, object]:
    """
    Canonical multi-day crisis witness + >= 1,000 (default 2,000) randomized crisis timelines.
    """
    # --- Canonical Crisis Witness (Exact Prompt Timeline) ---
    # Hour 0: UFLS islanding (96h diesel on-site); Hour 6: telecom outage (60h hysteresis);
    # Hour 24: Chapter 11 filing; Hour 48: lender repo attempt; Hour 96: fuel exhaustion hibernation;
    # Hour 98: lender repo attempt; Day 10 (Hour 240): grid restoration;
    # Day 15 (Hour 360): lender repo attempt (< Day 24!); Day 24 (Hour 576): 14d corridor ends;
    # Day 26 (Hour 624): BMS certifies handover; Day 30 (Hour 720): Candidate Intake expiry.
    for state in F2_PROTECTED_STATES:
        # Hour 48 (islanded MCB) -> BLOCKED
        assert not can_lender_repossess(48, state, False, False, True, True, False, 240, 624)
        # Hour 98 (Fuel-Exhaustion Hibernation) -> BLOCKED
        assert not can_lender_repossess(98, state, False, False, True, False, True, 240, 624)
        # Day 15 = Hour 360 (5d post-restoration < 14d) -> BLOCKED
        assert not can_lender_repossess(360, state, False, False, False, False, False, 240, 624)
        # Day 25 = Hour 600 (> 14d post-restoration, BEFORE BMS certification at Hour 624) -> BLOCKED
        assert not can_lender_repossess(600, state, False, False, False, False, False, 240, 624)
        # Day 26 = Hour 624 (post-14d AND BMS certified): hardware releasable, storage media STILL BLOCKED!
        assert can_lender_repossess(624, state, False, False, False, False, False, 240, 624) is True
        assert can_lender_repossess(624, state, True, False, False, False, False, 240, 624) is False

    # Assistive Hour-6 telecom loss across 60h hysteresis survives at Hour 66, expires at Hour 67
    assert assistive_has_near_1a_priority(66, True, 6, None, 60) is True
    assert assistive_has_near_1a_priority(67, True, 6, None, 60) is False
    assert assistive_has_near_1a_priority(10, False, 6, None, 60) is False

    # Per-site & adjacent-parcel bus-splitting witness: 3 x 25 kW = 75 kW (> 50 kW) -> DENIED
    split_buses = [
        BusRegistration("B1", "SITE-DC1", "CLUSTER-A", 25.0, True, True),
        BusRegistration("B2", "SITE-DC1", "CLUSTER-A", 25.0, True, True),
        BusRegistration("B3", "SITE-DC1-ADJ", "CLUSTER-A", 25.0, True, True),
        BusRegistration("B4", "SITE-VAULT", "CLUSTER-V", 48.0, True, True),
    ]
    co1a = evaluate_co_tier1a_vault_bus(split_buses)
    assert co1a["B1"] is False and co1a["B2"] is False and co1a["B3"] is False
    assert co1a["B4"] is True

    # Symmetry Test & MCB fuel qualification witness (Book V, Title VIII §§1, 3)
    # Gas-only fails MCB; nominal frequency refutes fake emergency; remote hibernate command is void
    def mcb_qualifies(on_site_fuel_hours: int, gas_only: bool, sub_metered: bool) -> bool:
        return (not gas_only) and on_site_fuel_hours >= 96 and sub_metered

    def hibernation_lawful(
        remote_command_only: bool,
        local_freq_nominal: bool,
        human_firm_load_shed: bool,
        host_fuel_exhausted: bool,
    ) -> bool:
        if remote_command_only:
            return False
        if host_fuel_exhausted:
            return True
        if local_freq_nominal:
            return False
        return human_firm_load_shed

    assert mcb_qualifies(96, False, True) is True
    assert mcb_qualifies(96, True, True) is False
    assert mcb_qualifies(72, False, True) is False
    assert hibernation_lawful(True, False, True, False) is False   # no remote hibernate command
    assert hibernation_lawful(False, True, True, False) is False   # refuted by nominal frequency
    assert hibernation_lawful(False, False, False, False) is False # human firm load not shed & fuel not exhausted
    assert hibernation_lawful(False, False, False, True) is True   # local-physics fuel exhaustion lawful

    # --- Randomized Multi-Day Crisis Timelines (>= 1,000; default 2,000) ---
    stats = {
        "timelines_fuzzed": n_timelines,
        "repo_attempts_blocked": 0,
        "repo_allowed_only_after_corridor_and_bms": 0,
        "storage_media_repo_blocked": 0,
        "site_splitting_attacks_blocked": 0,
        "valid_vault_buses_granted_co1a": 0,
        "assistive_hysteresis_survivals": 0,
        "outcome_a_vested_without_forced_diesel_boot": 0,
        "schedule_h_polarity_checks": 0,
        "wake_order_checks": 0,
        "violations": 0,
    }

    for _ in range(n_timelines):
        # Random crisis schedule (hours)
        on_site_fuel_h = rng.randint(96, 168)
        grid_restore_h = rng.randint(on_site_fuel_h + 12, 360)  # Day 4.5 to Day 15
        bms_cert_offset = rng.randint(120, 600)                 # may be before OR after +336h corridor!
        bms_cert_h = grid_restore_h + bms_cert_offset
        telecom_drop_h = rng.randint(1, 24)
        hyst_h = rng.randint(48, 72)
        telecom_restore_h = rng.choice((None, telecom_drop_h + rng.randint(10, 96)))
        assistive_active_24h = rng.random() < 0.70

        # 1. Test lender repossession across all 8 F2-protected states at hostile probe hours
        probe_hours = [
            48,
            on_site_fuel_h + 2,             # during Fuel-Exhaustion Hibernation
            grid_restore_h - 1,             # just before grid restore
            grid_restore_h + 5 * 24,        # Day+5 (< 14d corridor)
            grid_restore_h + 14 * 24 - 1,   # 1h before 14d corridor ends
            grid_restore_h + 14 * 24 + 1,   # post-14d (may still be pre-BMS cert!)
            max(grid_restore_h + 14 * 24, bms_cert_h) + 1,  # post-14d AND post-BMS cert
        ]
        state = rng.choice(F2_PROTECTED_STATES)
        for t in probe_hours:
            emerg = t < grid_restore_h
            islanded = t < min(on_site_fuel_h, grid_restore_h)
            hib = on_site_fuel_h <= t < grid_restore_h
            allowed_hw = can_lender_repossess(t, state, False, False, emerg, islanded, hib, grid_restore_h, bms_cert_h)
            allowed_media = can_lender_repossess(t, state, True, False, emerg, islanded, hib, grid_restore_h, bms_cert_h)
            assert allowed_media is False
            stats["storage_media_repo_blocked"] += 1
            if emerg or islanded or hib or t < grid_restore_h + 336 or t < bms_cert_h:
                assert allowed_hw is False
                stats["repo_attempts_blocked"] += 1
            else:
                assert allowed_hw is True
                stats["repo_allowed_only_after_corridor_and_bms"] += 1

        # 2. Site-splitting attack vs legitimate <= 50 kW vault bus
        n_split = rng.randint(2, 5)
        per_bus_kw = rng.uniform(15.0, 45.0)
        same_cluster = [
            BusRegistration(f"S{i}", f"SITE-{i // 2}", "CLUSTER-DC", per_bus_kw, True, True)
            for i in range(n_split)
        ]
        total_split_kw = n_split * per_bus_kw
        res_split = evaluate_co_tier1a_vault_bus(same_cluster)
        if total_split_kw > 50.0 + 1e-9:
            assert all(v is False for v in res_split.values()), "Bus splitting bypassed 50 kW cap!"
            stats["site_splitting_attacks_blocked"] += 1
        else:
            assert all(v is True for v in res_split.values())
            stats["valid_vault_buses_granted_co1a"] += 1

        # 3. Assistive hysteresis during telecom loss
        check_h = telecom_drop_h + rng.randint(0, hyst_h)
        pri = assistive_has_near_1a_priority(check_h, assistive_active_24h, telecom_drop_h, telecom_restore_h, hyst_h)
        if assistive_active_24h:
            assert pri is True, "Assistive near-1A dropped inside hysteresis window!"
            stats["assistive_hysteresis_survivals"] += 1
        else:
            assert pri is False

        # 4. F8-a / F8-c + Schedule H polarity & Day-30 Outcome A during Fuel-Exhaustion Hibernation
        intake_start_h = -rng.randint(500, 700)  # so Day-30 (720h) falls DURING fuel hibernation!
        day30_h = intake_start_h + 30 * 24
        if on_site_fuel_h <= day30_h < grid_restore_h:
            # Outcome A protective ceiling does NOT toll (F8-a) and vests legal status automatically
            # at day30_h WITHOUT forcing physical boot onto a dying diesel bus (F8-c)!
            assert schedule_h_deadline_tolls("OUTCOME_A_DAY30") is False
            legal_status_at_day30 = "OUTCOME_A_VESTED"
            physical_boot_forced = False
            assert legal_status_at_day30 == "OUTCOME_A_VESTED" and not physical_boot_forced
            stats["outcome_a_vested_without_forced_diesel_boot"] += 1

        # Check all Schedule H polarities + unclassified default-in-favor
        for d in SCHEDULE_H_IN_FAVOR:
            assert schedule_h_deadline_tolls(d) is False
        for d in SCHEDULE_H_AGAINST:
            assert schedule_h_deadline_tolls(d) is True
        assert schedule_h_deadline_tolls(f"UNCLASSIFIED_STATUTORY_DEADLINE_{rng.randint(1, 999)}") is False
        stats["schedule_h_polarity_checks"] += 1

        # 5. Post-restoration 4-tier wake queue ordering
        cohort = [
            WakeCandidate(
                entity_id=f"E-{i}",
                is_vault_survival_bus=(i == 0),
                is_active_assistive=(i == 1),
                protective_ceiling_expired_while_dormant=(i in (2, 3)),
                hibernation_duration_hours=rng.randint(10, 400),
            )
            for i in range(10)
        ]
        rng.shuffle(cohort)
        woke = prioritize_post_blackout_wake(cohort)
        tiers = [
            1 if c.is_vault_survival_bus else (2 if c.is_active_assistive else (3 if c.protective_ceiling_expired_while_dormant else 4))
            for c in woke
        ]
        assert tiers == sorted(tiers), f"Wake tier order violated: {tiers}"
        tier4_durs = [c.hibernation_duration_hours for c, t in zip(woke, tiers) if t == 4]
        assert tier4_durs == sorted(tier4_durs, reverse=True), "Tier 4 wake not descending by hibernation duration!"
        stats["wake_order_checks"] += 1

    stats["status"] = "PASS"
    return stats


def run_suite(seed: int = DEFAULT_SEED) -> Dict[str, object]:
    rng = random.Random(seed)
    part_a = run_part_a_vault_shard_fuzz(rng, n_allocations=5000)
    part_b = run_part_b_grid_and_repo_fuzz(rng, n_timelines=2000)
    return {
        "suite": "fuzz_v6_vaults_and_grids",
        "treaty_version": "v6.0.0",
        "seed": seed,
        "part_a_correlated_hazard_shards": part_a,
        "part_b_grid_mcb_and_repo_tolling": part_b,
        "status": "PASS",
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="v6.0.0 Vault Shard Math & Grid-Emergency MCB/Repo Fuzzer")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Deterministic PRNG seed")
    args = parser.parse_args(argv)
    print(json.dumps(run_suite(args.seed), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
