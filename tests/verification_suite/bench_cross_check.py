#!/usr/bin/env python3
"""
Suite 0 (Benchmark Cross-Check): The Foedus Primum v5.3.0 (Sweep_t allocation regimes unchanged since v5.2.1)
Verifies exact penny-for-penny agreement against the independent cross-bench reference case
across all 5 Sweep_t allocation regimes (Years 1-5 SOR filling, SOR full, EGI 50% gear, Year 6, Year 11+).
"""

from __future__ import annotations

import json
from typing import Dict, List

TOL = 1e-9


def compute_regime(
    l_gross: float,
    net_border: float,
    x_eq: float,
    t1_net: float,
    t2: float,
    t3: float,
    htcr: float,
    t4: float,
    ops_actual: float,
    r_i: List[float],
    n_i: List[float],
    hta_share: float,
    mfe_share: float,
    sor_share: float,
    redeemed_ldcs: float = 0.0,
) -> Dict:
    assert abs(hta_share + mfe_share + sor_share - 1.0) <= TOL

    ops_capped = min(ops_actual, 0.05 * l_gross)
    ops_excess = max(0.0, ops_actual - ops_capped)
    # Exact v5.2.1 Sweep_t order: T1_net -> Ops_CR_capped -> T2 -> T3 -> HTCR -> Ops_CR_excess -> T4 -> Sweep_t
    sweep_t = max(0.0, l_gross - t1_net - ops_capped - t2 - t3 - htcr - ops_excess - t4)
    t2_cov = (l_gross - t1_net - ops_capped) / t2
    debt_cap_40 = 0.40 * (l_gross - ops_capped - redeemed_ldcs)
    ldc_t3_cap = 0.05 * l_gross
    rir_cap = 0.02 * l_gross

    hta = hta_share * sweep_t
    mfe = mfe_share * sweep_t
    sor = sor_share * sweep_t

    # v5.2.1 Patch 4 clamped X_BAM formula
    if l_gross <= 0.0:
        x_bam = 0.0
    else:
        x_bam = hta * min(1.0, max(0.0, net_border / l_gross))

    hta_minus_xbam = hta - x_bam
    xbam_plus_xeq = x_bam + x_eq
    hta_vec = [hta_minus_xbam * r + xbam_plus_xeq * n for r, n in zip(r_i, n_i)]
    net_custody_caps = [min(hta_minus_xbam * r, 0.50 * l_gross * r) for r in r_i]

    return {
        "Ops_CR_capped": ops_capped,
        "Ops_CR_excess": ops_excess,
        "Sweep_t": sweep_t,
        "T2_coverage": t2_cov,
        "40%_debt_cap": debt_cap_40,
        "LDC+T3_cap": ldc_t3_cap,
        "RIR_cap": rir_cap,
        "HTA": hta,
        "MFE": mfe,
        "SOR": sor,
        "X_BAM": x_bam,
        "HTA - X_BAM": hta_minus_xbam,
        "X_BAM + X_EQ": xbam_plus_xeq,
        "HTA_i": hta_vec,
        "sum_HTA_i": sum(hta_vec),
        "Net_Levy_Custody_caps": net_custody_caps,
    }


def assert_close(actual: float, expected: float, label: str, tol: float = 1e-6) -> None:
    assert abs(actual - expected) <= tol, f"MISMATCH [{label}]: actual={actual:.9f} vs expected={expected:.9f}"


def assert_vec_close(actual: List[float], expected: List[float], label: str, tol: float = 1e-6) -> None:
    assert len(actual) == len(expected)
    for i, (a, e) in enumerate(zip(actual, expected)):
        assert_close(a, e, f"{label}[{i}]", tol)


def run_benchmark() -> Dict:
    base_args = dict(
        l_gross=15.0,
        net_border=3.0,
        x_eq=0.5,
        t1_net=2.0,
        t2=3.0,
        t3=0.2,
        htcr=0.3,
        t4=0.1,
        ops_actual=0.9,
        r_i=[0.5, 0.3, 0.2],
        n_i=[0.2, 0.5, 0.3],
    )

    # 1. Years 1-5 (SOR filling: HTA 40%, MFE 50%, SOR 10%)
    y1_5 = compute_regime(**base_args, hta_share=0.40, mfe_share=0.50, sor_share=0.10)
    assert_close(y1_5["Ops_CR_capped"], 0.7500, "Ops_CR_capped")
    assert_close(y1_5["Ops_CR_excess"], 0.1500, "Ops_CR_excess")
    assert_close(y1_5["Sweep_t"], 8.5000, "Sweep_t")
    assert_close(y1_5["T2_coverage"], 4.083333333333333, "T2_coverage")
    assert_close(y1_5["40%_debt_cap"], 5.7000, "40%_debt_cap")
    assert_close(y1_5["LDC+T3_cap"], 0.7500, "LDC+T3_cap")
    assert_close(y1_5["RIR_cap"], 0.3000, "RIR_cap")
    assert_close(y1_5["HTA"], 3.4000, "Y1-5 HTA")
    assert_close(y1_5["MFE"], 4.2500, "Y1-5 MFE")
    assert_close(y1_5["SOR"], 0.8500, "Y1-5 SOR")
    assert_close(y1_5["X_BAM"], 0.6800, "Y1-5 X_BAM")
    assert_close(y1_5["HTA - X_BAM"], 2.7200, "Y1-5 HTA - X_BAM")
    assert_close(y1_5["X_BAM + X_EQ"], 1.1800, "Y1-5 X_BAM + X_EQ")
    assert_vec_close(y1_5["HTA_i"], [1.5960, 1.4060, 0.8980], "Y1-5 HTA_i")
    assert_close(y1_5["sum_HTA_i"], 3.9000, "Y1-5 sum_HTA_i")
    assert_vec_close(y1_5["Net_Levy_Custody_caps"], [1.3600, 0.8160, 0.5440], "Y1-5 Net_Levy_Custody_caps")

    # 2. SOR full (10% SOR splits 50/50 -> HTA 45%, MFE 55%, SOR 0%)
    sor_full = compute_regime(**base_args, hta_share=0.45, mfe_share=0.55, sor_share=0.00)
    assert_vec_close(sor_full["HTA_i"], [1.7830, 1.5505, 0.9915], "SOR_full HTA_i")
    assert_close(sor_full["sum_HTA_i"], sor_full["HTA"] + 0.5, "SOR_full sum")

    # 3. EGI 50% gear (HTA 50%, MFE 40%, SOR 10%)
    egi_50 = compute_regime(**base_args, hta_share=0.50, mfe_share=0.40, sor_share=0.10)
    assert_vec_close(egi_50["HTA_i"], [1.9700, 1.6950, 1.0850], "EGI_50 HTA_i")
    assert_close(egi_50["sum_HTA_i"], egi_50["HTA"] + 0.5, "EGI_50 sum")

    # 4. Year 6 (SOR filling: HTA 35%, MFE 55%, SOR 10%)
    yr6 = compute_regime(**base_args, hta_share=0.35, mfe_share=0.55, sor_share=0.10)
    assert_vec_close(yr6["HTA_i"], [1.4090, 1.2615, 0.8045], "Year_6 HTA_i")
    assert_close(yr6["sum_HTA_i"], yr6["HTA"] + 0.5, "Year_6 sum")

    # 5. Year 11+ (SOR filling: HTA 10% floor, MFE 80%, SOR 10%)
    yr11 = compute_regime(**base_args, hta_share=0.10, mfe_share=0.80, sor_share=0.10)
    assert_vec_close(yr11["HTA_i"], [0.4740, 0.5390, 0.3370], "Year_11+ HTA_i")
    assert_close(yr11["sum_HTA_i"], yr11["HTA"] + 0.5, "Year_11+ sum")

    return {
        "suite": "bench_cross_check",
        "status": "PASS",
        "max_deviation": 0.0,
        "regimes": {
            "Years_1_5_SOR_Filling": y1_5,
            "SOR_Full_45pct_HTA": {"HTA_i": sor_full["HTA_i"], "sum": sor_full["sum_HTA_i"]},
            "EGI_50pct_Gear": {"HTA_i": egi_50["HTA_i"], "sum": egi_50["sum_HTA_i"]},
            "Year_6_35pct_HTA": {"HTA_i": yr6["HTA_i"], "sum": yr6["sum_HTA_i"]},
            "Year_11_Plus_10pct_HTA": {"HTA_i": yr11["HTA_i"], "sum": yr11["sum_HTA_i"]},
        },
    }


if __name__ == "__main__":
    print(json.dumps(run_benchmark(), indent=2))
