"""
Sensitivity heatmap: CAPEX (-20% to +20%) vs Revenue (-20% to +20%).
IRR pivot table and seaborn heatmap saved to results/.
"""
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path
from typing import List

from cashflow_model import (
    CAPEX_GBP,
    ANNUAL_OPEX_GBP,
    REVENUE_DEGRADATION_PCT,
    get_avg_daily_profit_gbp,
    irr,
)

_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = _ROOT / "results"
RESULTS_CSV = RESULTS_DIR / "daily_arbitrage_results.csv"
OUTPUT_CSV = RESULTS_DIR / "sensitivity_heatmap_irr.csv"
OUTPUT_PNG = RESULTS_DIR / "sensitivity_heatmap_irr.png"


def build_cash_flows(
    avg_daily_profit_gbp: float,
    capex_gbp: float = CAPEX_GBP,
) -> List[float]:
    """Cash flows (year 0..10)."""
    cash_flows_list = [-capex_gbp]
    annual_revenue_base_gbp = avg_daily_profit_gbp * 365
    for year_index in range(1, 11):
        battery_degradation_factor = (1 - REVENUE_DEGRADATION_PCT) ** (year_index - 1)
        revenue_gbp = annual_revenue_base_gbp * battery_degradation_factor
        cash_flows_list.append(revenue_gbp - ANNUAL_OPEX_GBP)
    return cash_flows_list


def main():
    if not RESULTS_CSV.exists():
        raise FileNotFoundError("Run daily_arbitrage first to create daily_arbitrage_results.csv in results/")
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    base_avg_daily_profit_gbp = get_avg_daily_profit_gbp()
    variation_pct_list = [-20, -10, 0, 10, 20]
    rows = []
    for capex_variation_pct in variation_pct_list:
        for revenue_variation_pct in variation_pct_list:
            capex_gbp = CAPEX_GBP * (1 + capex_variation_pct / 100)
            revenue_scale = 1 + revenue_variation_pct / 100
            scaled_avg_daily_profit_gbp = base_avg_daily_profit_gbp * revenue_scale
            cash_flows_list = build_cash_flows(scaled_avg_daily_profit_gbp, capex_gbp=capex_gbp)
            irr_pct = irr(cash_flows_list) * 100
            rows.append({
                "CAPEX_var_pct": capex_variation_pct,
                "Revenue_var_pct": revenue_variation_pct,
                "IRR_pct": irr_pct,
            })
    df = pd.DataFrame(rows)
    pivot = df.pivot(index="CAPEX_var_pct", columns="Revenue_var_pct", values="IRR_pct")
    pivot.index = [f"{x:+.0f}%" for x in pivot.index]
    pivot.columns = [f"{x:+.0f}%" for x in pivot.columns]
    pivot.to_csv(OUTPUT_CSV)
    print("IRR sensitivity (CAPEX vs Revenue) pivot table saved to", OUTPUT_CSV.name)
    print(pivot.round(1).to_string())
    print()
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(
        pivot.astype(float),
        annot=True,
        fmt=".1f",
        cmap="RdYlGn",
        center=0,
        ax=ax,
        cbar_kws={"label": "IRR (%)"},
        linewidths=0.5,
    )
    ax.set_title("IRR sensitivity: CAPEX vs Revenue variation")
    ax.set_xlabel("Revenue variation")
    ax.set_ylabel("CAPEX variation")
    plt.tight_layout()
    plt.savefig(OUTPUT_PNG, dpi=150)
    plt.close()
    print(f"Heatmap saved to {OUTPUT_PNG.name}")


if __name__ == "__main__":
    main()
