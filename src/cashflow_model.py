"""
10-year BESS cash flow table: Year 0 = CAPEX; Years 1-10 = (Average Daily Profit * 365) - OPEX,
with 1.5% annual revenue degradation (battery health). Reads arbitrage results from results/,
writes cashflow_model.csv to results/. Computes NPV at 10% and IRR.
"""
import pandas as pd
from pathlib import Path
from typing import List

_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = _ROOT / "results"

CAPEX_GBP = 40_000_000
ANNUAL_OPEX_GBP = 300_000
REVENUE_DEGRADATION_PCT = 0.015
DISCOUNT_RATE = 0.10
YEARS = 11

RESULTS_CSV = RESULTS_DIR / "daily_arbitrage_results.csv"
OUTPUT_CSV = RESULTS_DIR / "cashflow_model.csv"


def get_avg_daily_profit_gbp() -> float:
    """Average daily gross profit (GBP) from arbitrage results in results/."""
    if not RESULTS_CSV.exists():
        raise FileNotFoundError("Run daily_arbitrage first to create daily_arbitrage_results.csv in results/")
    df = pd.read_csv(RESULTS_CSV)
    return df["gross_profit_gbp"].mean()


def build_cashflow_df(avg_daily_profit: float) -> pd.DataFrame:
    """Build 10-year cash flow table."""
    rows = []
    annual_revenue_base = avg_daily_profit * 365
    rows.append({
        "year": 0,
        "annual_revenue_gbp": 0,
        "battery_degradation_factor": 0,
        "opex_gbp": 0,
        "cash_flow_gbp": -CAPEX_GBP,
    })
    for year_index in range(1, 11):
        battery_degradation_factor = (1 - REVENUE_DEGRADATION_PCT) ** (year_index - 1)
        annual_revenue_gbp = annual_revenue_base * battery_degradation_factor
        annual_cash_flow_gbp = annual_revenue_gbp - ANNUAL_OPEX_GBP
        rows.append({
            "year": year_index,
            "annual_revenue_gbp": round(annual_revenue_gbp, 2),
            "battery_degradation_factor": round(battery_degradation_factor, 6),
            "opex_gbp": ANNUAL_OPEX_GBP,
            "cash_flow_gbp": round(annual_cash_flow_gbp, 2),
        })
    return pd.DataFrame(rows)


def npv(cash_flows: List[float], rate: float) -> float:
    """NPV at given discount rate. cash_flows[0] = year 0."""
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(cash_flows))


def irr(cash_flows: List[float], guess: float = 0.1) -> float:
    """IRR: rate at which NPV = 0."""
    def pv(r):
        return sum(cf / (1 + r) ** t for t, cf in enumerate(cash_flows))
    def pv_deriv(r):
        return sum(-t * cf / (1 + r) ** (t + 1) for t, cf in enumerate(cash_flows))
    r = guess
    for _ in range(100):
        p = pv(r)
        if abs(p) < 1:
            return r
        dp = pv_deriv(r)
        if abs(dp) < 1e-12:
            break
        r = r - p / dp
        if r < -0.99:
            r = -0.99
    return r


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    avg_daily = get_avg_daily_profit_gbp()
    df = build_cashflow_df(avg_daily)
    df.to_csv(OUTPUT_CSV, index=False)
    print("10-year cash flow table")
    print("=" * 70)
    print(f"Average daily profit (arbitrage): {avg_daily:,.2f} GBP")
    print(f"Annual revenue (year 1, pre-degradation): {avg_daily * 365:,.2f} GBP")
    print()
    print(df.to_string(index=False))
    print()
    cash_flows_list = df["cash_flow_gbp"].tolist()
    project_npv = npv(cash_flows_list, DISCOUNT_RATE)
    project_irr = irr(cash_flows_list)
    print("=" * 70)
    print(f"Net Present Value (NPV) at 10% discount rate: {project_npv:,.2f} GBP")
    print(f"Internal Rate of Return (IRR):                {project_irr*100:.2f}%")
    print(f"Table saved to {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
