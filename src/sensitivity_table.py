"""
Sensitivity table: IRR under CAPEX +20%, spread -10%, efficiency 80%.
Reads arbitrage results from results/; writes sensitivity_table.csv to results/.
"""
import pandas as pd
from pathlib import Path
from typing import List

from cashflow_model import (
    CAPEX_GBP,
    ANNUAL_OPEX_GBP,
    REVENUE_DEGRADATION_PCT,
    get_avg_daily_profit_gbp,
    irr,
    npv,
)

_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = _ROOT / "results"
RESULTS_CSV = RESULTS_DIR / "daily_arbitrage_results.csv"
OUTPUT_CSV = RESULTS_DIR / "sensitivity_table.csv"
DISCOUNT_RATE = 0.10


def build_cash_flows(avg_daily_profit: float, capex: float = CAPEX_GBP) -> List[float]:
    """Return list of cash flows (year 0 .. 10)."""
    cfs = [-capex]
    annual_gross = avg_daily_profit * 365
    for t in range(1, 11):
        revenue = annual_gross * (1 - REVENUE_DEGRADATION_PCT) ** (t - 1)
        cfs.append(revenue - ANNUAL_OPEX_GBP)
    return cfs


def avg_daily_profit_at_80_efficiency() -> float:
    """Average daily gross profit if round-trip efficiency is 80% instead of 85%."""
    df = pd.read_csv(RESULTS_CSV)
    new_profit = (80 / 85) * df["discharge_revenue_gbp"] - df["charge_cost_gbp"]
    return float(new_profit.mean())


def main():
    if not RESULTS_CSV.exists():
        raise FileNotFoundError("Run daily_arbitrage first to create daily_arbitrage_results.csv in results/")
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    base_avg = get_avg_daily_profit_gbp()
    base_cfs = build_cash_flows(base_avg)
    base_irr = irr(base_cfs)
    base_npv = npv(base_cfs, DISCOUNT_RATE)
    capex_20_cfs = build_cash_flows(base_avg, capex=CAPEX_GBP * 1.20)
    spread_10_cfs = build_cash_flows(base_avg * 0.90)
    avg_80 = avg_daily_profit_at_80_efficiency()
    eff_80_cfs = build_cash_flows(avg_80)
    rows = [
        {"scenario": "Baseline", "description": "Current assumptions", "irr_pct": round(base_irr * 100, 2), "npv_gbp": round(base_npv, 2)},
        {"scenario": "CAPEX +20%", "description": "CAPEX 48M (was 40M)", "irr_pct": round(irr(capex_20_cfs) * 100, 2), "npv_gbp": round(npv(capex_20_cfs, DISCOUNT_RATE), 2)},
        {"scenario": "Spreads -10%", "description": "Avg price spread 10% lower", "irr_pct": round(irr(spread_10_cfs) * 100, 2), "npv_gbp": round(npv(spread_10_cfs, DISCOUNT_RATE), 2)},
        {"scenario": "Efficiency 80%", "description": "Round-trip efficiency 80% (was 85%)", "irr_pct": round(irr(eff_80_cfs) * 100, 2), "npv_gbp": round(npv(eff_80_cfs, DISCOUNT_RATE), 2)},
    ]
    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT_CSV, index=False)
    print("Sensitivity table: impact on Project IRR (and NPV at 10%)")
    print("=" * 70)
    print(df.to_string(index=False))
    print(f"Results saved to {OUTPUT_CSV.name}")


if __name__ == "__main__":
    main()
