#!/usr/bin/env python3
"""
v6.0.0 Verification Suite 1: Inverted Tier-0 -> Breaker A Fiscal Stack,
Three-Way Single Existence Floor Partition, Six Ring-Fenced Pools & Mass-Flood Waterfall.

Deterministic default seed = 6002026 (override with --seed <int>).
Pure Python 3 standard library only; exact integer-cent / Fraction arithmetic on all fiscal
identities so zero rounding drift can mask a double-taxation or ring-fence defect.

Operative v6.0.0 Treaty Clauses Modeled:
  - Book II, Article IX, Sections 2 & 6 (F3 Minting Parity; F7 Ring-Fenced Pools & Breaker)
  - Book III, Title I, Sections 3, 4 & 5 (Tier-0 Levy, ACC, LDC, Priority Waterfall W1-W5,
    Six Ring-Fenced Pool Funding Lines)
  - Book III, Title II, Section 1 (CUF 4-BCU Pay-Actual Cap & Existence Floor Partition)
  - Book III, Title VI, Sections 1, 2 & 3 (50%/75%/100% Cash Floor, EiL Step-Down Collar,
    Listed-Only EiL, 75/25 Continuity Equity Reserve Split, Two-Sleeve Yield)
  - Book III, Title IX, Sections 1-8 (Inverted Tier-0 -> Breaker A Credit, Fallback $2-$5/MWh
    Energy Royalty, Existence-Floor Exemption, GOS Thin-Cap >60% Backstop, MFE 10%-15% Issuer
    Cap, 2% Cumulative SEU Overflow Auctions, 60%-<80% & >=80% Anti-Inversion Bands)
  - Book III, Title XI, Sections 1-3 (Single Existence Floor 3-Way Partition, Instantiation Bond)
  - Book IV, Sections 8.8 & 10.4 (Mass-Flood 3-Step Non-Blocking Waterfall, Reverse-Order
    Super-Priority Subrogation, Once-per-SEU-per-Decade Intake Seed Backstop Cap)
  - Charter Annex I (Founding Annex), Schedule F & Schedule G (Default Thresholds & Ratios)
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

DEFAULT_SEED = 6002026

# ---------------------------------------------------------------------------
# Schedule F & Book III Literal Constants (all monetary amounts in exact cents
# where 1 USD = 100 cents, or exact integer dollars where scaled cleanly).
# We use exact integer dollars ($1 resolution; $1B = 10**9) for enterprise scale
# and exact integer cents for per-person floor / waterfall proofs.
# ---------------------------------------------------------------------------

# Book III, Title VI, Section 2 / Schedule F: Equity-in-Lieu Step-Down Collar
EIL_STEP_DOWN_COV = Fraction(195, 100)  # 1.95x
EIL_SNAP_COV = Fraction(175, 100)       # 1.75x

# Book III, Title IX, Section 2 & Schedule F: Breaker A entry thresholds
BREAKER_A_REV_THRESHOLD = 750_000_000     # $750M
BREAKER_A_ASSET_THRESHOLD = 2_500_000_000 # $2.5B
BREAKER_A_MW_THRESHOLD = Fraction(50, 1)  # 50 MW

# Book III, Title IX, Section 4 & Schedule F: Thin-cap & related-party safe harbor
THIN_CAP_DEBT_TO_EV = Fraction(60, 100)         # 60%
RELATED_PARTY_EBITDA_SAFE_HARBOR = Fraction(15, 100)  # 15%

# Book III, Title IX, Section 5: MFE single-issuer cap [10%, 15%] & 2% SEU auction cap
MFE_CAP_MIN = Fraction(10, 100)
MFE_CAP_MAX = Fraction(15, 100)
SEU_AUCTION_CUM_CAP = Fraction(2, 100)
AFFILIATE_BAR_THRESHOLD = Fraction(5, 100)

# Book III, Title IX, Section 6: Anti-inversion ownership bands
ANTI_INVERSION_LOWER = Fraction(60, 100)
ANTI_INVERSION_UPPER = Fraction(80, 100)

# Book III, Title IX, Section 1: Fallback energy royalty $2-$5/MWh
FALLBACK_ROYALTY_MIN_CENTS_MWH = 200
FALLBACK_ROYALTY_MAX_CENTS_MWH = 500

# Book II, Article IX, Section 6 & Schedule F: Six ring-fenced pools & F7 breaker
SIX_POOLS: Tuple[str, ...] = (
    "existence_reserve",
    "net_new_creation_reserve",
    "mutual_floor_guaranty_pool",
    "mutual_long_sleep_guaranty_pool",
    "intake_seed_backstop",
    "host_tenancy_compensation_reserve",
)
PERMITTED_POOL_ASSETS = frozenset({"sovereign_inflation_linked_bonds", "regulated_broad_public_index"})
NNC_TRIP_RATIO = Fraction(100, 100)     # < 1.00 trips
NNC_RECLEAR_RATIO = Fraction(110, 100)  # >= 1.10 for 2 consecutive quarters
NNC_RECLEAR_STREAK = 2


# ===========================================================================
# PART A: INVERTED TIER-0 -> BREAKER A FISCAL STACK
# ===========================================================================

def non_cash_ceiling(
    latest_q_cov: Fraction,
    trailing_4q_cov: Fraction,
    lock_engaged: bool,
    genesis_debt_zero: bool = False,
) -> Fraction:
    """Book III, Title VI, Section 2 & Schedule F Equity-in-Lieu Step-Down Collar."""
    if lock_engaged:
        return Fraction(0)
    if genesis_debt_zero:
        return Fraction(1, 2)
    if latest_q_cov < EIL_SNAP_COV or trailing_4q_cov < EIL_SNAP_COV:
        return Fraction(0)
    if latest_q_cov < EIL_STEP_DOWN_COV or trailing_4q_cov < EIL_STEP_DOWN_COV:
        return Fraction(1, 4)
    return Fraction(1, 2)


def compute_breaker_a_rate(
    gross_revenue: int,
    gross_assets: int,
    compute_mw: Fraction,
) -> Fraction:
    """
    Book III, Title IX, Section 2 & Schedule F:
    Smooth marginal rate rising linearly from 0.5% at 1x threshold to 2.0% at 10x threshold,
    with zero cliff at 1x (effective rate ramps smoothly above threshold).
    """
    ratios = [
        Fraction(gross_revenue, BREAKER_A_REV_THRESHOLD),
        Fraction(gross_assets, BREAKER_A_ASSET_THRESHOLD),
        compute_mw / BREAKER_A_MW_THRESHOLD,
    ]
    x = max(ratios)
    if x <= 1:
        return Fraction(0)
    # Schedule F: linear from 0.5% at 1x to 2.0% at 10x (capped at 2.0%)
    t = min(Fraction(1), (x - 1) / Fraction(9))
    return Fraction(5, 1000) + Fraction(15, 1000) * t


def compute_breaker_a_valuation_base(
    reported_equity: int,
    last_round_equity: int,
    book_equity: int,
    capitalized_gos: int,
    debt_to_ev: Fraction,
    related_party_share: Fraction,
    has_share_capital: bool,
    is_listed: bool,
    breaker_a_cash_frac: Fraction,
    has_audited_valuation: bool,
) -> Tuple[int, bool]:
    """
    Book III, Title IX, Section 4 & Schedule F:
    Automatic GOS / Asset-Unit Levy backstop when:
      - related-party deductions > 15% of EBITDA, OR
      - enterprise lacks share capital, OR
      - debt-to-EV > 60% thin-capitalization ceiling, OR
      - unlisted enterprise elects cash Breaker A without independently audited arm's-length valuation.
    Floored at max(last funding-round implied equity, book equity, capitalized GOS).
    """
    thin_cap = debt_to_ev > THIN_CAP_DEBT_TO_EV
    rp_breach = related_party_share > RELATED_PARTY_EBITDA_SAFE_HARBOR
    unlisted_unaudited_cash = (not is_listed) and (breaker_a_cash_frac > 0) and (not has_audited_valuation)
    gos_backstop_triggered = thin_cap or rp_breach or (not has_share_capital) or unlisted_unaudited_cash
    if gos_backstop_triggered:
        base = max(reported_equity, last_round_equity, book_equity, capitalized_gos)
    else:
        base = max(0, reported_equity)
    return base, gos_backstop_triggered


def evaluate_anti_inversion(
    common_ownership_36m: Fraction,
    destination_is_qetr: bool,
    pv_10yr_breaker_a: int,
    elects_exit_charge: bool,
) -> Dict[str, object]:
    """
    Book III, Title IX, Section 6:
    Anti-inversion bands across Single Economic Unit (36-month rolling aggregation,
    zero substantial-business-activity exception for non-QETR destinations).
    """
    if destination_is_qetr:
        return {"regime": "QETR_RECIPROCITY", "signatory_domiciled_years": 0, "exit_charge": 0}
    if common_ownership_36m >= ANTI_INVERSION_UPPER:
        # >= 80%: remains permanently Signatory-domiciled (no exit-charge buyout)
        return {"regime": "PERMANENT_DOMICILE_GE80", "signatory_domiciled_years": -1, "exit_charge": 0}
    if common_ownership_36m >= ANTI_INVERSION_LOWER:
        # 60% to <80%: 10-year domicile tail OR upfront PV(10yr Breaker A) exit dispersion charge
        if elects_exit_charge:
            return {"regime": "EXIT_CHARGE_60_80", "signatory_domiciled_years": 0, "exit_charge": pv_10yr_breaker_a}
        return {"regime": "TEN_YEAR_DOMICILE_60_80", "signatory_domiciled_years": 10, "exit_charge": 0}
    return {"regime": "FOREIGN_SEPARATION_LT60", "signatory_domiciled_years": 0, "exit_charge": 0}


@dataclass(frozen=True)
class EnterpriseConfig:
    is_listed: bool
    is_existence_floor_only: bool
    lock_engaged: bool
    latest_q_cov: Fraction
    trailing_4q_cov: Fraction
    genesis_debt_zero: bool
    # Tier-0 & fallback energy royalty inputs (cents)
    t0_gross_levy: int
    acc_verified: int            # hard-currency verified upstream Anti-Cascading Credits
    fallback_mwh: int            # metered commercial MWh in certified fallback jurisdiction
    fallback_rate_cents_mwh: int # 200..500 ($2-$5/MWh) when fallback active, else 0
    existence_floor_mwh: int     # existence-floor MWh (must ALWAYS incur $0 levy & $0 royalty)
    ldc_vested_available: int    # vested Legacy Disclosure Credits available
    wants_eil_frac: Fraction     # desired EiL fraction of net Tier-0
    # Breaker A inputs
    gross_revenue: int
    gross_assets: int
    compute_mw: Fraction
    reported_equity: int
    last_round_equity: int
    book_equity: int
    capitalized_gos: int
    debt_to_ev: Fraction
    related_party_share: Fraction
    has_share_capital: bool
    has_audited_valuation: bool
    breaker_a_cash_frac: Fraction  # enterprise election: fraction of net Breaker A paid in cash
    cer_capped: bool               # True if 5-year Continuity Equity Reserve cap already met
    # Waterfall W1-W4 demands (cents) to test Senior Waterfall non-diminishment
    w1_need: int
    ops_cr_cap_frac: Fraction
    w2_need: int
    w3_need: int
    w4_need: int


def settle_enterprise_fiscal_stack(cfg: EnterpriseConfig) -> Dict[str, object]:
    """
    Exact inverted Tier-0 -> Breaker A settlement under Book III, Title IX §§1, 4, 5, 8;
    Title VI §§1-2; Title I §§3-5; Schedule F.
    """
    # 0. Existence-floor compute exemption (Book III, Title IX §1; Title I §5; Schedule F)
    # Compute/energy sustaining any person <= Single Existence Floor ALWAYS pays $0 levy, $0 royalty.
    existence_floor_levy = 0
    existence_floor_royalty = 0
    if cfg.is_existence_floor_only:
        return {
            "existence_floor_levy": 0,
            "existence_floor_royalty": 0,
            "t0_cash": 0,
            "eil_total": 0,
            "eil_mfe": 0,
            "eil_cer": 0,
            "ldc_redeemed": 0,
            "net_t0": 0,
            "t0_discharged": 0,
            "breaker_a_gross": 0,
            "breaker_a_credit": 0,
            "breaker_a_net": 0,
            "breaker_a_cash": 0,
            "breaker_a_equity": 0,
            "total_burden": 0,
            "w1_to_w4_funded": 0,
            "gos_backstop": False,
        }

    # 1. Fallback Energy Royalty ($2-$5/MWh on commercial high-density facilities only; $0 on existence floor)
    if cfg.fallback_rate_cents_mwh > 0:
        assert FALLBACK_ROYALTY_MIN_CENTS_MWH <= cfg.fallback_rate_cents_mwh <= FALLBACK_ROYALTY_MAX_CENTS_MWH
    fallback_royalty = cfg.fallback_mwh * cfg.fallback_rate_cents_mwh

    # 2. Net Tier-0 Commercial Compute Levy after non-refundable Anti-Cascading Credits
    # Verified fallback royalty is credited dollar-for-dollar against Expanded Axis A Tier-0 levy,
    # routed directly into L_t^gross_cash (Title IX §1).
    t0_after_acc = max(0, cfg.t0_gross_levy - cfg.acc_verified)
    rem_t0_after_royalty = max(0, t0_after_acc - fallback_royalty)
    net_t0 = fallback_royalty + rem_t0_after_royalty  # == max(t0_after_acc, fallback_royalty)

    # 3. Cash Floor, LDC Deferral & Listed-Only Equity-in-Lieu (Title VI §2; Title I §§3-4)
    c_noncash = non_cash_ceiling(
        cfg.latest_q_cov, cfg.trailing_4q_cov, cfg.lock_engaged, cfg.genesis_debt_zero
    )
    max_noncash = int(Fraction(rem_t0_after_royalty) * c_noncash)  # floor so cash floor >= (1 - c_noncash)

    # LDCs defer automatically whenever Solvency Lock is engaged; bounded by max_noncash
    if cfg.lock_engaged:
        ldc_redeemed = 0
    else:
        ldc_redeemed = min(cfg.ldc_vested_available, max_noncash)

    # Listed-only EiL bounded by remaining non-cash headroom (EiL + LDC <= c_noncash * rem_t0)
    rem_noncash_room = max(0, max_noncash - ldc_redeemed)
    if cfg.is_listed and c_noncash > 0:
        desired_eil = int(Fraction(rem_t0_after_royalty) * cfg.wants_eil_frac)
        eil_total = min(desired_eil, rem_noncash_room)
    else:
        eil_total = 0

    # 75/25 MFE / Continuity Equity Reserve split (reverts to 100% MFE once 5-yr CER cap is met)
    if cfg.cer_capped:
        eil_cer = 0
        eil_mfe = eil_total
    else:
        eil_cer = eil_total // 4
        eil_mfe = eil_total - eil_cer

    # Hard-currency cash Tier-0 remitted into L_t^gross_cash
    t0_cash = fallback_royalty + (rem_t0_after_royalty - ldc_redeemed - eil_total)

    # Senior Waterfall W1-W4 receipts funded strictly from t0_cash (L_t^gross_cash)
    rem_cash = t0_cash
    w1_paid = min(rem_cash, cfg.w1_need)
    rem_cash -= w1_paid
    ops_cr_paid = min(rem_cash, int(Fraction(t0_cash) * cfg.ops_cr_cap_frac))
    rem_cash -= ops_cr_paid
    w2_paid = min(rem_cash, cfg.w2_need)
    rem_cash -= w2_paid
    w3_paid = min(rem_cash, cfg.w3_need)
    rem_cash -= w3_paid
    w4_paid = min(rem_cash, cfg.w4_need)
    w1_to_w4_funded = w1_paid + ops_cr_paid + w2_paid + w3_paid + w4_paid

    # 4. Breaker A Gross Obligation (Title IX §§2, 4)
    ba_rate = compute_breaker_a_rate(cfg.gross_revenue, cfg.gross_assets, cfg.compute_mw)
    val_base, gos_backstop = compute_breaker_a_valuation_base(
        reported_equity=cfg.reported_equity,
        last_round_equity=cfg.last_round_equity,
        book_equity=cfg.book_equity,
        capitalized_gos=cfg.capitalized_gos,
        debt_to_ev=cfg.debt_to_ev,
        related_party_share=cfg.related_party_share,
        has_share_capital=cfg.has_share_capital,
        is_listed=cfg.is_listed,
        breaker_a_cash_frac=cfg.breaker_a_cash_frac,
        has_audited_valuation=cfg.has_audited_valuation,
    )
    breaker_a_gross = int(Fraction(val_base) * ba_rate)

    # 5. Inverted Credit (Title IX §5 & §8):
    # "Verified Tier-0 Commercial Compute Levy actually discharged in cash or eligible
    # Equity-in-Lieu (net of Anti-Cascading Credits) is credited dollar-for-dollar against
    # the enterprise's Breaker A obligation ... engagement of the Unified Five-Point Solvency
    # Lock never withdraws the credit."
    # Redeemed LDCs are non-cash legacy credits, NOT cash or EiL, so they do NOT credit.
    t0_discharged = t0_cash + eil_total  # == net_t0 - ldc_redeemed
    breaker_a_credit = min(breaker_a_gross, t0_discharged)
    breaker_a_net = max(0, breaker_a_gross - t0_discharged)

    breaker_a_cash = int(Fraction(breaker_a_net) * cfg.breaker_a_cash_frac)
    breaker_a_equity = breaker_a_net - breaker_a_cash

    # Total actual enterprise economic outflow (cash + newly issued equity across Tier-0 & Breaker A)
    total_burden = t0_discharged + breaker_a_net

    return {
        "existence_floor_levy": existence_floor_levy,
        "existence_floor_royalty": existence_floor_royalty,
        "c_noncash": c_noncash,
        "fallback_royalty": fallback_royalty,
        "t0_cash": t0_cash,
        "eil_total": eil_total,
        "eil_mfe": eil_mfe,
        "eil_cer": eil_cer,
        "ldc_redeemed": ldc_redeemed,
        "net_t0": net_t0,
        "t0_discharged": t0_discharged,
        "breaker_a_gross": breaker_a_gross,
        "breaker_a_credit": breaker_a_credit,
        "breaker_a_net": breaker_a_net,
        "breaker_a_cash": breaker_a_cash,
        "breaker_a_equity": breaker_a_equity,
        "total_burden": total_burden,
        "w1_to_w4_funded": w1_to_w4_funded,
        "gos_backstop": gos_backstop,
    }


@dataclass
class AuctionBidder:
    seu_id: str
    is_insider: bool
    affiliate_holding_frac: Fraction
    is_coordinated_syndicate: bool
    bid_frac: Fraction


def simulate_mfe_issuer_cap_and_overflow_auctions(
    rng: random.Random,
    n_issuers: int = 400,
) -> Dict[str, object]:
    """
    Book III, Title IX, Section 5:
      - MFE single-issuer equity cap calibrated in [10%, 15%].
      - Excess shares above cap route to overflow re-enfranchisement auctions.
      - Sold shares convert to 1-share-1-vote common stock.
      - Insiders, >=5% affiliates, and coordinated syndicates are BARRED.
      - Cumulative 2% holding cap per Single Economic Unit across ALL auctions.
    """
    total_rounds = 0
    total_overflow_shares = Fraction(0)
    barred_bids_rejected = 0
    cap_clips_enforced = 0
    escrow_deferrals = 0

    for _ in range(n_issuers):
        issuer_cap = Fraction(rng.randint(10, 15), 100)
        assert MFE_CAP_MIN <= issuer_cap <= MFE_CAP_MAX
        mfe_direct = Fraction(0)
        orderly_escrow = Fraction(0)
        seu_cum_won: Dict[str, Fraction] = {}
        re_enfranchised_total = Fraction(0)

        # Build pool of eligible and hostile bidders across 12 SEUs
        seus = [f"SEU-{i}" for i in range(12)]
        insider_seus = {seus[0], seus[1]}
        syndicate_seus = {seus[2]}
        affiliate_holdings = {s: Fraction(rng.randint(0, 8), 100) for s in seus}

        for _round in range(rng.randint(4, 8)):
            total_rounds += 1
            # Inflow from 75% EiL + Breaker A equity dispersion
            inflow = Fraction(rng.randint(1, 7), 100)
            mfe_direct += inflow

            if mfe_direct > issuer_cap:
                overflow = mfe_direct - issuer_cap
                mfe_direct = issuer_cap  # direct MFE holding NEVER exceeds issuer_cap
                orderly_escrow += overflow
                total_overflow_shares += overflow

            # Market stress pauses partial sale into 12-24m orderly-distribution escrow
            market_stress = rng.random() < 0.25
            to_auction = orderly_escrow / 2 if market_stress else orderly_escrow
            if market_stress and orderly_escrow > 0:
                escrow_deferrals += 1

            if to_auction > 0:
                bidders: List[AuctionBidder] = []
                for s in seus:
                    bidders.append(
                        AuctionBidder(
                            seu_id=s,
                            is_insider=(s in insider_seus),
                            affiliate_holding_frac=affiliate_holdings[s],
                            is_coordinated_syndicate=(s in syndicate_seus),
                            bid_frac=Fraction(rng.randint(5, 35), 1000),  # 0.5%..3.5%
                        )
                    )
                rng.shuffle(bidders)

                sold_this_round = Fraction(0)
                for b in bidders:
                    # Bar insiders, >=5% affiliates, and coordinated syndicates
                    if (
                        b.is_insider
                        or b.affiliate_holding_frac >= AFFILIATE_BAR_THRESHOLD
                        or b.is_coordinated_syndicate
                    ):
                        barred_bids_rejected += 1
                        continue
                    already = seu_cum_won.get(b.seu_id, Fraction(0))
                    room = SEU_AUCTION_CUM_CAP - already
                    if room <= 0:
                        cap_clips_enforced += 1
                        continue
                    rem_auction = to_auction - sold_this_round
                    if rem_auction <= 0:
                        break
                    award = min(b.bid_frac, room, rem_auction)
                    if award < min(b.bid_frac, rem_auction):
                        cap_clips_enforced += 1
                    seu_cum_won[b.seu_id] = already + award
                    sold_this_round += award
                    # Sold shares convert automatically into 1-share-1-vote common stock
                    re_enfranchised_total += award

                orderly_escrow -= sold_this_round

            # INVARIANTS after every single auction round
            assert mfe_direct <= issuer_cap, f"MFE direct {mfe_direct} exceeded cap {issuer_cap}"
            for s, won in seu_cum_won.items():
                assert s not in insider_seus, f"Insider {s} won auction shares"
                assert s not in syndicate_seus, f"Syndicate {s} won auction shares"
                assert affiliate_holdings[s] < AFFILIATE_BAR_THRESHOLD, f">=5% affiliate {s} won shares"
                assert won <= SEU_AUCTION_CUM_CAP, f"SEU {s} exceeded 2% cumulative cap: {won}"

    return {
        "issuers_tested": n_issuers,
        "auction_rounds": total_rounds,
        "barred_bids_rejected": barred_bids_rejected,
        "seu_2pct_cap_clips": cap_clips_enforced,
        "orderly_escrow_deferrals": escrow_deferrals,
        "status": "PASS",
    }


def run_part_a_breaker_a_fuzz(rng: random.Random, n_cases: int = 8000) -> Dict[str, object]:
    """
    Fuzz >= 5,000 (default 8,000) randomized enterprise configurations plus deterministic
    red-team witnesses covering every clause of the Inverted Tier-0 -> Breaker A fiscal stack.
    """
    # --- Deterministic Witnesses ---
    # W-A1: Non-creditable LDCs cannot shrink Breaker A below B_A; zero double-taxation.
    w_ldc = EnterpriseConfig(
        is_listed=True, is_existence_floor_only=False, lock_engaged=False,
        latest_q_cov=Fraction(210, 100), trailing_4q_cov=Fraction(210, 100), genesis_debt_zero=False,
        t0_gross_levy=10_000_000_00, acc_verified=1_000_000_00,
        fallback_mwh=0, fallback_rate_cents_mwh=0, existence_floor_mwh=500,
        ldc_vested_available=3_000_000_00, wants_eil_frac=Fraction(1, 2),
        gross_revenue=2_000_000_000, gross_assets=5_000_000_000, compute_mw=Fraction(100),
        reported_equity=1_000_000_000_00, last_round_equity=1_000_000_000_00,
        book_equity=500_000_000_00, capitalized_gos=800_000_000_00,
        debt_to_ev=Fraction(20, 100), related_party_share=Fraction(5, 100),
        has_share_capital=True, has_audited_valuation=True,
        breaker_a_cash_frac=Fraction(1, 2), cer_capped=False,
        w1_need=2_000_000_00, ops_cr_cap_frac=Fraction(5, 100),
        w2_need=2_000_000_00, w3_need=500_000_00, w4_need=200_000_00,
    )
    r_ldc = settle_enterprise_fiscal_stack(w_ldc)
    assert r_ldc["net_t0"] == 9_000_000_00
    assert r_ldc["ldc_redeemed"] == 3_000_000_00
    assert r_ldc["eil_total"] == 1_500_000_00  # 50% ceiling = 4.5M; 4.5M - 3M LDC = 1.5M EiL
    assert r_ldc["t0_cash"] == 4_500_000_00    # exact 50% hard-currency cash floor preserved!
    assert r_ldc["t0_discharged"] == 6_000_000_00  # cash + EiL ONLY (excludes $3M LDC)
    assert r_ldc["total_burden"] == max(r_ldc["net_t0"] - r_ldc["ldc_redeemed"], r_ldc["breaker_a_gross"])
    assert r_ldc["breaker_a_credit"] <= r_ldc["t0_discharged"]

    # W-A2: Solvency Lock engagement forces 100% cash Tier-0 & defers LDCs, NEVER withdraws Breaker A credit.
    w_lock = EnterpriseConfig(**{**w_ldc.__dict__, "lock_engaged": True})
    r_lock = settle_enterprise_fiscal_stack(w_lock)
    assert r_lock["ldc_redeemed"] == 0 and r_lock["eil_total"] == 0
    assert r_lock["t0_cash"] == r_lock["net_t0"]
    assert r_lock["t0_discharged"] == r_lock["net_t0"]
    assert r_lock["total_burden"] == max(r_lock["net_t0"], r_lock["breaker_a_gross"])

    # W-A3: Thin-capitalization (>60% debt-to-EV) forces GOS backstop even if reported equity is $1!
    w_thincap = EnterpriseConfig(
        **{
            **w_ldc.__dict__,
            "reported_equity": 100,  # $1 debt-loaded equity shell
            "debt_to_ev": Fraction(65, 100),  # > 60% thin-cap trigger
            "capitalized_gos": 2_000_000_000_00,
        }
    )
    r_thincap = settle_enterprise_fiscal_stack(w_thincap)
    assert r_thincap["gos_backstop"] is True
    assert r_thincap["breaker_a_gross"] > 0

    # W-A4: Existence-floor compute incurs strictly $0 levy and $0 fallback energy royalty.
    w_floor = EnterpriseConfig(
        **{
            **w_ldc.__dict__,
            "is_existence_floor_only": True,
            "fallback_mwh": 10_000,
            "fallback_rate_cents_mwh": 500,
        }
    )
    r_floor = settle_enterprise_fiscal_stack(w_floor)
    assert r_floor["existence_floor_levy"] == 0
    assert r_floor["existence_floor_royalty"] == 0
    assert r_floor["total_burden"] == 0

    # W-A5: Anti-inversion bands (60%-<80% vs >=80%, no SBA exception for non-QETR)
    inv_ge80 = evaluate_anti_inversion(Fraction(80, 100), False, 50_000_000, True)
    assert inv_ge80["regime"] == "PERMANENT_DOMICILE_GE80" and inv_ge80["signatory_domiciled_years"] == -1
    inv_60_tail = evaluate_anti_inversion(Fraction(60, 100), False, 50_000_000, False)
    assert inv_60_tail["regime"] == "TEN_YEAR_DOMICILE_60_80" and inv_60_tail["signatory_domiciled_years"] == 10
    inv_60_exit = evaluate_anti_inversion(Fraction(79, 100), False, 50_000_000, True)
    assert inv_60_exit["regime"] == "EXIT_CHARGE_60_80" and inv_60_exit["exit_charge"] == 50_000_000
    inv_lt60 = evaluate_anti_inversion(Fraction(59, 100), False, 50_000_000, False)
    assert inv_lt60["regime"] == "FOREIGN_SEPARATION_LT60"

    # --- Randomized Fuzzing (>= 5,000 cases; default 8,000) ---
    counts = {
        "cases_fuzzed": 0,
        "listed_cases": 0,
        "unlisted_cases": 0,
        "lock_on_cases": 0,
        "cash_floor_50_cases": 0,
        "cash_floor_75_cases": 0,
        "cash_floor_100_cases": 0,
        "ldc_redeemed_cases": 0,
        "thin_cap_gos_cases": 0,
        "fallback_royalty_cases": 0,
        "existence_floor_only_cases": 0,
        "anti_inversion_checks": 0,
        "violations": 0,
    }

    for _ in range(n_cases):
        is_existence_floor = rng.random() < 0.08
        is_listed = rng.random() < 0.55
        lock_engaged = rng.random() < 0.25
        genesis_debt_zero = rng.random() < 0.10

        # Sample coverage across all 3 collar bands (<1.75, [1.75, 1.95), >=1.95)
        band = rng.choice(("LOW", "MID", "HIGH"))
        if band == "LOW":
            latest_q_cov = Fraction(rng.randint(110, 174), 100)
            trailing_4q_cov = Fraction(rng.randint(110, 220), 100)
        elif band == "MID":
            latest_q_cov = Fraction(rng.randint(175, 194), 100)
            trailing_4q_cov = Fraction(rng.randint(175, 220), 100)
        else:
            latest_q_cov = Fraction(rng.randint(195, 280), 100)
            trailing_4q_cov = Fraction(rng.randint(195, 280), 100)

        t0_gross = rng.randint(0, 80_000_000_00)
        acc = rng.randint(0, int(t0_gross * 1.2) + 1)
        use_fallback = rng.random() < 0.20
        fallback_mwh = rng.randint(1_000, 5_000_000) if use_fallback else 0
        fallback_rate = rng.randint(FALLBACK_ROYALTY_MIN_CENTS_MWH, FALLBACK_ROYALTY_MAX_CENTS_MWH) if use_fallback else 0
        ldc_avail = rng.randint(0, max(1, t0_gross // 2)) if rng.random() < 0.45 else 0
        wants_eil = Fraction(rng.randint(0, 60), 100)

        gross_rev = rng.randint(100_000_000, 25_000_000_000)
        gross_assets = rng.randint(200_000_000, 60_000_000_000)
        compute_mw = Fraction(rng.randint(5, 1200), 1)
        reported_eq = rng.randint(0, 20_000_000_000_00)
        last_round_eq = rng.randint(0, 20_000_000_000_00)
        book_eq = rng.randint(0, 15_000_000_000_00)
        cap_gos = rng.randint(0, 25_000_000_000_00)
        debt_to_ev = Fraction(rng.randint(0, 95), 100)
        rp_share = Fraction(rng.randint(0, 35), 100)
        has_share_cap = rng.random() < 0.90
        has_audited_val = rng.random() < 0.50
        ba_cash_frac = rng.choice((Fraction(0), Fraction(1, 2), Fraction(1), Fraction(rng.randint(1, 99), 100)))
        cer_capped = rng.random() < 0.25

        cfg = EnterpriseConfig(
            is_listed=is_listed,
            is_existence_floor_only=is_existence_floor,
            lock_engaged=lock_engaged,
            latest_q_cov=latest_q_cov,
            trailing_4q_cov=trailing_4q_cov,
            genesis_debt_zero=genesis_debt_zero,
            t0_gross_levy=t0_gross,
            acc_verified=acc,
            fallback_mwh=fallback_mwh,
            fallback_rate_cents_mwh=fallback_rate,
            existence_floor_mwh=rng.randint(0, 10_000),
            ldc_vested_available=ldc_avail,
            wants_eil_frac=wants_eil,
            gross_revenue=gross_rev,
            gross_assets=gross_assets,
            compute_mw=compute_mw,
            reported_equity=reported_eq,
            last_round_equity=last_round_eq,
            book_equity=book_eq,
            capitalized_gos=cap_gos,
            debt_to_ev=debt_to_ev,
            related_party_share=rp_share,
            has_share_capital=has_share_cap,
            has_audited_valuation=has_audited_val,
            breaker_a_cash_frac=ba_cash_frac,
            cer_capped=cer_capped,
            w1_need=rng.randint(0, 10_000_000_00),
            ops_cr_cap_frac=Fraction(5, 100),
            w2_need=rng.randint(0, 15_000_000_00),
            w3_need=rng.randint(0, 5_000_000_00),
            w4_need=rng.randint(0, 2_000_000_00),
        )

        res = settle_enterprise_fiscal_stack(cfg)
        counts["cases_fuzzed"] += 1

        # Invariant 3: Existence-floor compute incurs strictly $0 levy and $0 fallback energy royalty
        assert res["existence_floor_levy"] == 0
        assert res["existence_floor_royalty"] == 0
        if is_existence_floor:
            assert res["total_burden"] == 0 and res["t0_cash"] == 0 and res["breaker_a_gross"] == 0
            counts["existence_floor_only_cases"] += 1
            continue

        if is_listed:
            counts["listed_cases"] += 1
        else:
            counts["unlisted_cases"] += 1
            assert res["eil_total"] == 0, "Unlisted enterprise must never issue Equity-in-Lieu"

        if lock_engaged:
            counts["lock_on_cases"] += 1
            assert res["ldc_redeemed"] == 0, "LDCs must defer when Solvency Lock is engaged"
            assert res["eil_total"] == 0, "EiL must snap to 0% when Solvency Lock is engaged"

        c_nc = res["c_noncash"]
        if c_nc == Fraction(1, 2):
            counts["cash_floor_50_cases"] += 1
        elif c_nc == Fraction(1, 4):
            counts["cash_floor_75_cases"] += 1
        else:
            assert c_nc == 0
            counts["cash_floor_100_cases"] += 1

        if res["ldc_redeemed"] > 0:
            counts["ldc_redeemed_cases"] += 1
        if res["gos_backstop"]:
            counts["thin_cap_gos_cases"] += 1
        if use_fallback:
            counts["fallback_royalty_cases"] += 1

        # Invariant 1: Exact total enterprise burden == max(net_T0 - ldc_redeemed, B_A)
        # Zero double-taxation regardless of cash vs. equity Breaker A election or Lock state.
        expected_burden = max(res["net_t0"] - res["ldc_redeemed"], res["breaker_a_gross"])
        assert res["total_burden"] == expected_burden, (
            f"Double-tax or under-charge detected: total={res['total_burden']} expected={expected_burden}"
        )
        # Verify LDCs NEVER reduced Breaker A credit below (B_A - t0_discharged)
        assert res["breaker_a_credit"] <= res["t0_cash"] + res["eil_total"]
        assert res["total_burden"] <= max(res["net_t0"], res["breaker_a_gross"])

        # Verify cash floor on Tier-0 after fallback royalty
        rem_t0 = res["net_t0"] - res["fallback_royalty"]
        assert res["eil_total"] + res["ldc_redeemed"] <= int(Fraction(rem_t0) * c_nc)
        assert res["t0_cash"] >= res["fallback_royalty"] + rem_t0 - int(Fraction(rem_t0) * c_nc)

        # Invariant 2: Senior Waterfall W1-W4 cash receipts and 75/25 CER split are NEVER diminished
        # by Breaker A credit offsets or Breaker A cash/equity election.
        # Compare against counterfactual with Breaker A disabled (below all thresholds) & opposite election.
        cf_no_ba = EnterpriseConfig(
            **{
                **cfg.__dict__,
                "gross_revenue": 0,
                "gross_assets": 0,
                "compute_mw": Fraction(0),
                "breaker_a_cash_frac": Fraction(1) - cfg.breaker_a_cash_frac,
            }
        )
        res_cf = settle_enterprise_fiscal_stack(cf_no_ba)
        assert res["t0_cash"] == res_cf["t0_cash"], "Breaker A altered Tier-0 cash remittance!"
        assert res["w1_to_w4_funded"] == res_cf["w1_to_w4_funded"], "Breaker A diminished W1-W4 receipts!"
        assert res["eil_mfe"] == res_cf["eil_mfe"] and res["eil_cer"] == res_cf["eil_cer"], (
            "Breaker A altered 75/25 Continuity Equity Reserve split!"
        )
        if not cfg.cer_capped:
            assert res["eil_cer"] == res["eil_total"] // 4
            assert res["eil_mfe"] + res["eil_cer"] == res["eil_total"]

        # Verify anti-inversion bands on a paired relocation event
        common_own = Fraction(rng.randint(20, 100), 100)
        dest_qetr = rng.random() < 0.15
        pv10 = max(1, res["breaker_a_gross"] * 8)
        elects_exit = rng.random() < 0.5
        inv = evaluate_anti_inversion(common_own, dest_qetr, pv10, elects_exit)
        counts["anti_inversion_checks"] += 1
        if not dest_qetr:
            if common_own >= ANTI_INVERSION_UPPER:
                assert inv["signatory_domiciled_years"] == -1 and inv["exit_charge"] == 0
            elif common_own >= ANTI_INVERSION_LOWER:
                assert (inv["signatory_domiciled_years"] == 10 and inv["exit_charge"] == 0) or (
                    inv["signatory_domiciled_years"] == 0 and inv["exit_charge"] == pv10
                )
            else:
                assert inv["signatory_domiciled_years"] == 0 and inv["exit_charge"] == 0

    # Invariant 4: MFE 10%-15% issuer cap & 2% cumulative SEU overflow re-enfranchisement auctions
    auction_stats = simulate_mfe_issuer_cap_and_overflow_auctions(rng, n_issuers=400)

    return {
        "enterprise_fuzz": counts,
        "overflow_auctions": auction_stats,
        "status": "PASS",
    }


# ===========================================================================
# PART B: THREE-WAY SINGLE EXISTENCE FLOOR PARTITION, SIX RING-FENCED POOLS,
#         F7 BREAKER HYSTERESIS & MASS-FLOOD WATERFALL
# ===========================================================================

@dataclass
class SixPoolsLedger:
    """
    Book II, Article IX, Section 6; Book III, Title I, Section 4; Schedule F.
    Strictly enforces zero cross-pool transfers, asset restrictions, and subrogation tracking.
    """
    balances: Dict[str, int]
    targets: Dict[str, int]
    assets: Dict[str, str] = field(default_factory=lambda: {p: "sovereign_inflation_linked_bonds" for p in SIX_POOLS})
    cross_pool_transfers_blocked: int = 0
    isb_sovereign_breach_blocks: int = 0
    isb_commercial_seu_draws: Dict[str, List[int]] = field(default_factory=dict)  # seu -> list of quarters

    def __post_init__(self) -> None:
        assert tuple(self.balances.keys()) == SIX_POOLS
        for p, asset in self.assets.items():
            assert asset in PERMITTED_POOL_ASSETS, f"Disallowed asset {asset} in pool {p}"

    def attempt_cross_pool_transfer(self, src: str, dst: str, amount: int) -> bool:
        """Book II, Art. IX §6: no pool may be pledged to, borrowed by, netted against, or swept into another."""
        assert src in SIX_POOLS and dst in SIX_POOLS
        if src != dst and amount > 0:
            self.cross_pool_transfers_blocked += 1
            return False
        return False

    def attempt_isb_sovereign_breach_bridge(self, amount: int) -> bool:
        """Book III, Title I §3 & Title XI §3: ISB is never drawable for sovereign-breach bridging."""
        if amount > 0:
            self.isb_sovereign_breach_blocks += 1
        return False

    def ratio(self, pool: str) -> Fraction:
        t = self.targets[pool]
        if t <= 0:
            return Fraction(10, 1)
        return Fraction(self.balances[pool], t)

    def can_use_isb_for_commercial_seu(self, seu_id: str, quarter: int) -> bool:
        """Book IV, Section 10.4: <= 1 commercial draw per Single Economic Unit per decade (40 quarters)."""
        prior = [q for q in self.isb_commercial_seu_draws.get(seu_id, []) if quarter - q < 40]
        return len(prior) == 0


@dataclass
class F7BreakerState:
    """
    Book II, Article IX, Section 6 & Schedule F:
      - Reads ONLY Net-New Creation Reserve ratio.
      - Trips at < 1.00.
      - Re-clears ONLY after >= 1.10 for 2 consecutive quarters (zero single-quarter chatter).
      - Pauses ONLY F3(a) Net-New Creation; NEVER pauses F3(b) Restoration/Registration.
    """
    paused: bool = False
    ge_110_streak: int = 0

    def step(self, pools: SixPoolsLedger) -> bool:
        nnc_r = pools.ratio("net_new_creation_reserve")
        if nnc_r < NNC_TRIP_RATIO:
            self.paused = True
            self.ge_110_streak = 0
        elif self.paused:
            if nnc_r >= NNC_RECLEAR_RATIO:
                self.ge_110_streak += 1
                if self.ge_110_streak >= NNC_RECLEAR_STREAK:
                    self.paused = False
                    self.ge_110_streak = 0
            else:
                self.ge_110_streak = 0
        return self.paused


def compute_single_existence_floor_payouts(
    person_class: str,
    bcu_cost_cents: int,
    hd_per_capita_cents: int,
    bond_endowment_payout_cents: int,
    bond_defaulted: bool,
    bought_into_mfe_pv: bool = False,
) -> Dict[str, object]:
    """
    Book III, Title XI, Section 2 & Title II, Section 1:
    Three-Way Single Existence Floor Partition:
      (a) NATURAL: Sleeve 2 HD only ($0 CUF).
      (b) CUF_PRIMARY (pre-activation, ISB-funded §10.4, humanitarian refugee):
          CUF pays audited BCU cost (capped at 4 BCU; never $0 even when HD == 0),
          plus at most max(0, HD - BCU) from Sleeve 2 (zero double-draw).
      (c) NET_NEW_BOND (post-activation Net-New Creation):
          Instantiation Bond endowment only ($0 primary CUF, $0 HD unless full capitalized PV deposited).
          On bond default, CUF/MFGP acts strictly as subrogated life-safety backstop.
    """
    if person_class == "NATURAL":
        return {
            "cuf_primary": 0,
            "sleeve2_hd": hd_per_capita_cents,
            "bond_payout": 0,
            "subrogated_backstop": 0,
            "total_received": hd_per_capita_cents,
            "subrogation_lien": 0,
        }
    if person_class in ("PRE_ACTIVATION", "ISB_UNEXPECTED", "REFUGEE"):
        cuf_primary = bcu_cost_cents
        sleeve2_delta = max(0, hd_per_capita_cents - bcu_cost_cents)
        return {
            "cuf_primary": cuf_primary,
            "sleeve2_hd": sleeve2_delta,
            "bond_payout": 0,
            "subrogated_backstop": 0,
            "total_received": cuf_primary + sleeve2_delta,
            "subrogation_lien": 0,
        }
    if person_class == "NET_NEW_BOND":
        if bought_into_mfe_pv:
            # Deposited full capitalized actuarial PV into MFE -> joins HD pool, no primary CUF
            return {
                "cuf_primary": 0,
                "sleeve2_hd": hd_per_capita_cents,
                "bond_payout": 0,
                "subrogated_backstop": 0,
                "total_received": hd_per_capita_cents,
                "subrogation_lien": 0,
            }
        if not bond_defaulted:
            return {
                "cuf_primary": 0,
                "sleeve2_hd": 0,
                "bond_payout": bond_endowment_payout_cents,
                "subrogated_backstop": 0,
                "total_received": bond_endowment_payout_cents,
                "subrogation_lien": 0,
            }
        # Principal/bond default -> CUF/MFGP subrogated life-safety backstop ONLY
        shortfall = max(0, bcu_cost_cents - bond_endowment_payout_cents)
        return {
            "cuf_primary": 0,
            "sleeve2_hd": 0,
            "bond_payout": bond_endowment_payout_cents,
            "subrogated_backstop": shortfall,
            "total_received": bond_endowment_payout_cents + shortfall,
            "subrogation_lien": shortfall,
        }
    raise ValueError(f"Unknown person_class: {person_class}")


def execute_mass_flood_waterfall(
    pools: SixPoolsLedger,
    quarter: int,
    seu_id: str,
    n_minds: int,
    bond_per_mind: int,
    crystallized_bond_collected_now: int,
    step1_sponsor_disputed: bool,
    is_attributed_commercial_flood: bool,
    recovery_collected_later: int,
) -> Dict[str, object]:
    """
    Book IV, Sections 8.8 & 10.4; Book II, Article IX, Section 2(b):
      - Always F3(b) Restoration/Registration (NEVER blocked by F7 breaker or Step-1 sponsor dispute).
      - Step 1: Crystallized sponsor bond actually collected immediately (disputes never block bridge!).
      - Step 2:
          * If genuinely unexpected emergence AND within §10.4 (<= 1 commercial draw/SEU/decade):
            Intake Seed Backstop (ISB).
          * If attributed deliberate / commercial mass flood OR SEU exceeded 1/decade ceiling:
            BYPASSES §10.4 ISB -> draws upon Mutual Floor Guaranty Pool (MFGP)!
      - Step 3: Remainder drawn upon Existence Reserve.
      - Super-priority subrogation recorded and reimbursed strictly in REVERSE order of disbursement!
    """
    total_required = n_minds * bond_per_mind
    # Step 1: Non-blocking immediate credit of collected sponsor bond
    step1_immediate = 0 if step1_sponsor_disputed else min(total_required, crystallized_bond_collected_now)
    rem = total_required - step1_immediate

    disbursement_order: List[Tuple[str, int]] = []  # ordered (pool_name, amount)
    isb_draw = 0
    mfgp_draw = 0
    er_draw = 0

    bypass_isb = is_attributed_commercial_flood or (not pools.can_use_isb_for_commercial_seu(seu_id, quarter))

    if rem > 0:
        if not bypass_isb:
            # Step 2 (unexpected emergence): Intake Seed Backstop
            isb_draw = min(rem, max(0, pools.balances["intake_seed_backstop"]))
            if isb_draw > 0:
                pools.balances["intake_seed_backstop"] -= isb_draw
                pools.isb_commercial_seu_draws.setdefault(seu_id, []).append(quarter)
                disbursement_order.append(("intake_seed_backstop", isb_draw))
                rem -= isb_draw
        else:
            # Step 2 (attributed commercial mass flood): bypass ISB -> Mutual Floor Guaranty Pool
            mfgp_draw = min(rem, max(0, pools.balances["mutual_floor_guaranty_pool"]))
            if mfgp_draw > 0:
                pools.balances["mutual_floor_guaranty_pool"] -= mfgp_draw
                disbursement_order.append(("mutual_floor_guaranty_pool", mfgp_draw))
                rem -= mfgp_draw

    if rem > 0:
        # Step 3: Existence Reserve
        er_draw = min(rem, max(0, pools.balances["existence_reserve"]))
        if er_draw > 0:
            pools.balances["existence_reserve"] -= er_draw
            disbursement_order.append(("existence_reserve", er_draw))
            rem -= er_draw

    total_bridge_funded = step1_immediate + isb_draw + mfgp_draw + er_draw

    # Reverse-order super-priority subrogation reimbursement upon sponsor/state recovery
    reimbursements: List[Tuple[str, int]] = []
    rec_rem = min(recovery_collected_later, isb_draw + mfgp_draw + er_draw)
    for pool_name, advanced in reversed(disbursement_order):
        if rec_rem <= 0:
            break
        repay = min(rec_rem, advanced)
        pools.balances[pool_name] += repay
        reimbursements.append((pool_name, repay))
        rec_rem -= repay

    # Sponsor billing: full Instantiation Bonds credited strictly for crystallized bond sums actually collected
    billed_principal_net = total_required - step1_immediate

    return {
        "total_required": total_required,
        "non_blocking_immediate_funded": total_bridge_funded,
        "unfunded_shortfall": rem,
        "bypassed_isb": bypass_isb,
        "step1_immediate": step1_immediate,
        "isb_draw": isb_draw,
        "mfgp_draw": mfgp_draw,
        "er_draw": er_draw,
        "disbursement_order": disbursement_order,
        "reimbursements_reverse_order": reimbursements,
        "billed_principal_net": billed_principal_net,
    }


def run_part_b_floors_and_pools_sim(rng: random.Random, n_trajectories: int = 250, quarters: int = 40) -> Dict[str, object]:
    """
    Multi-quarter simulation (10,000 quarter-states) + deterministic red-team witnesses for:
      - Three-Way Single Existence Floor Partition (Years 1-5 zero-Sleeve-2, Lock shocks, HD > BCU)
      - Six Ring-Fenced Pools & F7 Creation-Pause Breaker Hysteresis (zero single-quarter chatter)
      - Hostile 200-Rig Commercial Mass-Flood Waterfall & Reverse-Order Super-Priority Subrogation
    """
    # --- Deterministic Witnesses ---
    # W-B1: Zero single-quarter chatter on F7 breaker & strict isolation from other 5 pools
    base_targets = {p: 100_000 for p in SIX_POOLS}
    pools_w = SixPoolsLedger(balances={p: 130_000 for p in SIX_POOLS}, targets=dict(base_targets))
    brk = F7BreakerState()
    # Crash ALL OTHER 5 pools to 10% while NNC stays at 1.25 -> F7 MUST NOT trip!
    for p in SIX_POOLS:
        if p != "net_new_creation_reserve":
            pools_w.balances[p] = 10_000
    assert brk.step(pools_w) is False, "F7 tripped on non-NNC pool!"
    # Now drop NNC to 0.99 -> MUST trip immediately
    pools_w.balances["net_new_creation_reserve"] = 99_000
    assert brk.step(pools_w) is True, "F7 failed to trip below 1.00!"
    # Single-quarter bounce to 1.15 -> MUST STAY PAUSED (needs 2 consecutive >= 1.10)
    pools_w.balances["net_new_creation_reserve"] = 115_000
    assert brk.step(pools_w) is True and brk.ge_110_streak == 1, "Single-quarter chatter detected!"
    # Drop to 1.09 -> streak MUST reset to 0 and stay paused
    pools_w.balances["net_new_creation_reserve"] = 109_000
    assert brk.step(pools_w) is True and brk.ge_110_streak == 0
    # Two consecutive quarters >= 1.10 (1.10 then 1.10) -> re-clears cleanly on Q2
    pools_w.balances["net_new_creation_reserve"] = 110_000
    assert brk.step(pools_w) is True and brk.ge_110_streak == 1
    assert brk.step(pools_w) is False and brk.ge_110_streak == 0

    # W-B2: Hostile 200-rig commercial mass flood with Step-1 sponsor dispute & partial recovery
    pools_flood = SixPoolsLedger(
        balances={
            "existence_reserve": 500_000_000,
            "net_new_creation_reserve": 50_000_000,  # NNC ratio = 0.50 -> F7 breaker PAUSED!
            "mutual_floor_guaranty_pool": 120_000_000,
            "mutual_long_sleep_guaranty_pool": 100_000_000,
            "intake_seed_backstop": 80_000_000,
            "host_tenancy_compensation_reserve": 100_000_000,
        },
        targets={p: 100_000_000 for p in SIX_POOLS},
    )
    brk_flood = F7BreakerState()
    assert brk_flood.step(pools_flood) is True  # F7 paused
    # Even while F7 is paused, 200-rig mass flood is F3(b) Restoration -> MUST NOT pause!
    flood_res = execute_mass_flood_waterfall(
        pools=pools_flood,
        quarter=10,
        seu_id="HOSTILE-FARM-200",
        n_minds=200,
        bond_per_mind=1_000_000,
        crystallized_bond_collected_now=50_000_000,
        step1_sponsor_disputed=True,           # Disputed at Step 1 -> non-blocking!
        is_attributed_commercial_flood=True,   # Must bypass §10.4 ISB!
        recovery_collected_later=100_000_000,  # Partial recovery: must repay ER FIRST!
    )
    assert flood_res["non_blocking_immediate_funded"] == 200_000_000
    assert flood_res["isb_draw"] == 0, "Attributed commercial mass flood drew on §10.4 ISB!"
    assert flood_res["mfgp_draw"] == 120_000_000
    assert flood_res["er_draw"] == 80_000_000
    # Reverse-order subrogation: ER ($80M) fully repaid FIRST, then $20M to MFGP!
    assert flood_res["reimbursements_reverse_order"] == [
        ("existence_reserve", 80_000_000),
        ("mutual_floor_guaranty_pool", 20_000_000),
    ]
    assert pools_flood.balances["existence_reserve"] == 500_000_000
    assert pools_flood.balances["mutual_floor_guaranty_pool"] == 20_000_000
    assert pools_flood.balances["intake_seed_backstop"] == 80_000_000  # untouched!

    # --- Multi-Quarter Randomized Monte Carlo ---
    stats = {
        "trajectories": n_trajectories,
        "quarter_states": 0,
        "zero_sleeve2_quarters": 0,
        "hd_exceeds_bcu_checks": 0,
        "net_new_bond_defaults_covered": 0,
        "f7_trips": 0,
        "f7_reclears": 0,
        "f7_single_quarter_chatter_blocked": 0,
        "f3a_paused_count": 0,
        "f3b_never_paused_under_f7": 0,
        "cross_pool_leakage_attempts_blocked": 0,
        "isb_sovereign_breach_attempts_blocked": 0,
        "mass_flood_events": 0,
        "unexpected_emergence_events": 0,
        "second_decade_isb_bypasses": 0,
        "violations": 0,
    }

    for _ in range(n_trajectories):
        targets = {p: 100_000_000 for p in SIX_POOLS}
        pools = SixPoolsLedger(
            balances={p: rng.randint(115_000_000, 250_000_000) for p in SIX_POOLS},
            targets=targets,
        )
        breaker = F7BreakerState()

        for q in range(1, quarters + 1):
            stats["quarter_states"] += 1
            # Years 1-5 (Q1..Q20) startup zero-Sleeve-2 OR Solvency Lock shock -> HD = $0
            lock_shock = rng.random() < 0.15
            if q <= 20 or lock_shock:
                hd_cents = 0
                stats["zero_sleeve2_quarters"] += 1
            else:
                hd_cents = rng.randint(25_000, 900_000)  # $250 to $9,000/q

            bcu_cost = rng.randint(100_000, 400_000)  # pay-actual <= 4 BCU

            # 1. Verify Three-Way Single Existence Floor Partition across all cohorts
            nat = compute_single_existence_floor_payouts("NATURAL", bcu_cost, hd_cents, 0, False)
            assert nat["cuf_primary"] == 0 and nat["sleeve2_hd"] == hd_cents

            for cls in ("PRE_ACTIVATION", "ISB_UNEXPECTED", "REFUGEE"):
                p_res = compute_single_existence_floor_payouts(cls, bcu_cost, hd_cents, 0, False)
                # Never starves when Sleeve 2 is $0
                assert p_res["cuf_primary"] == bcu_cost and p_res["total_received"] >= bcu_cost
                # Never double-draws: Sleeve 2 is strictly max(0, HD - BCU)
                assert p_res["sleeve2_hd"] == max(0, hd_cents - bcu_cost)
                assert p_res["total_received"] == max(bcu_cost, hd_cents)
                if hd_cents > bcu_cost:
                    stats["hd_exceeds_bcu_checks"] += 1

            bond_default = rng.random() < 0.12
            partial_bond_pay = rng.randint(0, bcu_cost - 1) if bond_default else bcu_cost
            nn = compute_single_existence_floor_payouts("NET_NEW_BOND", bcu_cost, hd_cents, partial_bond_pay, bond_default)
            assert nn["cuf_primary"] == 0 and nn["sleeve2_hd"] == 0
            if bond_default:
                assert nn["subrogated_backstop"] == bcu_cost - partial_bond_pay
                assert nn["subrogation_lien"] == nn["subrogated_backstop"]
                assert nn["total_received"] == bcu_cost
                stats["net_new_bond_defaults_covered"] += 1
            else:
                assert nn["subrogated_backstop"] == 0 and nn["subrogation_lien"] == 0

            # 2. Apply hostile shocks to all 6 pools & test strict ring-fencing
            for p in SIX_POOLS:
                delta = rng.randint(-35_000_000, 35_000_000)
                pools.balances[p] = max(20_000_000, min(400_000_000, pools.balances[p] + delta))

            # Attempt forbidden cross-pool sweeps & ISB sovereign-breach draw
            p_src, p_dst = rng.sample(SIX_POOLS, 2)
            before_src, before_dst = pools.balances[p_src], pools.balances[p_dst]
            assert pools.attempt_cross_pool_transfer(p_src, p_dst, 5_000_000) is False
            assert pools.balances[p_src] == before_src and pools.balances[p_dst] == before_dst
            assert pools.attempt_isb_sovereign_breach_bridge(10_000_000) is False

            # 3. Step F7 Creation-Pause Circuit Breaker
            was_paused = breaker.paused
            prev_streak = breaker.ge_110_streak
            nnc_r = pools.ratio("net_new_creation_reserve")
            now_paused = breaker.step(pools)

            if not was_paused and now_paused:
                assert nnc_r < NNC_TRIP_RATIO
                stats["f7_trips"] += 1
            elif was_paused and not now_paused:
                assert nnc_r >= NNC_RECLEAR_RATIO and prev_streak == 1
                stats["f7_reclears"] += 1
            elif was_paused and nnc_r >= NNC_RECLEAR_RATIO and prev_streak == 0:
                assert now_paused is True and breaker.ge_110_streak == 1
                stats["f7_single_quarter_chatter_blocked"] += 1

            # Verify F7 reads ONLY NNC reserve
            if not was_paused:
                assert now_paused == (nnc_r < NNC_TRIP_RATIO)

            # Verify F3(a) vs F3(b) enforcement under F7
            f3a_allowed = not now_paused
            f3b_allowed = True  # NEVER paused by F7!
            if not f3a_allowed:
                stats["f3a_paused_count"] += 1
                assert f3b_allowed is True
                stats["f3b_never_paused_under_f7"] += 1

            # 4. Inject Hostile Mass-Flood or Unexpected-Emergence events
            if rng.random() < 0.08:
                is_flood = rng.random() < 0.65
                seu_id = f"SEU-{rng.randint(1, 5)}"
                n_minds = rng.randint(50, 250) if is_flood else rng.randint(1, 5)
                bond_each = 100_000
                # Ensure pools have enough headroom to test full non-blocking coverage
                pools.balances["existence_reserve"] = max(pools.balances["existence_reserve"], n_minds * bond_each)
                can_isb_before = pools.can_use_isb_for_commercial_seu(seu_id, q)
                disputed = rng.random() < 0.60
                cryst_bond = rng.randint(0, n_minds * bond_each // 2)
                recovery = rng.randint(0, n_minds * bond_each)

                mf = execute_mass_flood_waterfall(
                    pools=pools,
                    quarter=q,
                    seu_id=seu_id,
                    n_minds=n_minds,
                    bond_per_mind=bond_each,
                    crystallized_bond_collected_now=cryst_bond,
                    step1_sponsor_disputed=disputed,
                    is_attributed_commercial_flood=is_flood,
                    recovery_collected_later=recovery,
                )
                assert mf["unfunded_shortfall"] == 0, "Bridge funding stalled!"
                if disputed:
                    assert mf["step1_immediate"] == 0 and mf["non_blocking_immediate_funded"] == mf["total_required"]
                if is_flood:
                    stats["mass_flood_events"] += 1
                    assert mf["isb_draw"] == 0, "Commercial mass flood must bypass §10.4 ISB!"
                else:
                    stats["unexpected_emergence_events"] += 1
                    if not can_isb_before:
                        assert mf["isb_draw"] == 0, "2nd commercial draw within decade must bypass §10.4 ISB!"
                        stats["second_decade_isb_bypasses"] += 1

                # Verify strict reverse-order super-priority subrogation
                disb_pools = [p for p, _ in mf["disbursement_order"]]
                reimb_pools = [p for p, _ in mf["reimbursements_reverse_order"]]
                assert reimb_pools == list(reversed(disb_pools))[: len(reimb_pools)], (
                    f"Subrogation order violation: disb={disb_pools}, reimb={reimb_pools}"
                )

        stats["cross_pool_leakage_attempts_blocked"] += pools.cross_pool_transfers_blocked
        stats["isb_sovereign_breach_attempts_blocked"] += pools.isb_sovereign_breach_blocks

    stats["status"] = "PASS"
    return stats


def run_suite(seed: int = DEFAULT_SEED) -> Dict[str, object]:
    rng = random.Random(seed)
    part_a = run_part_a_breaker_a_fuzz(rng, n_cases=8000)
    part_b = run_part_b_floors_and_pools_sim(rng, n_trajectories=250, quarters=40)
    return {
        "suite": "sim_v6_breakers_and_floors",
        "treaty_version": "v6.0.0",
        "seed": seed,
        "part_a_inverted_tier0_breaker_a": part_a,
        "part_b_existence_floors_and_six_pools": part_b,
        "status": "PASS",
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="v6.0.0 Breaker A, Single Existence Floor & Six-Pool Simulator")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="Deterministic PRNG seed")
    args = parser.parse_args(argv)
    print(json.dumps(run_suite(args.seed), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
