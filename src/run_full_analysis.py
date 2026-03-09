"""
BESS Investment Appraisal - full pipeline. Run from project root:
  python src/run_full_analysis.py
Runs: daily arbitrage -> cash flow -> dispatch plot -> sensitivity heatmap.
All outputs go to results/.
"""
import sys
from pathlib import Path

# Ensure src is on path when run as python src/run_full_analysis.py
_src_dir = Path(__file__).resolve().parent
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))


def run_daily_arbitrage():
    from daily_arbitrage import load_demand_with_prices, daily_arbitrage
    demand_with_prices = load_demand_with_prices()
    arbitrage_results = daily_arbitrage(demand_with_prices)
    if arbitrage_results.empty:
        raise RuntimeError("No arbitrage results; check demand/price data.")
    results_dir = _src_dir.parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    out_path = results_dir / "daily_arbitrage_results.csv"
    arbitrage_results.to_csv(out_path, index=False)
    print(f"  -> {out_path.relative_to(_src_dir.parent)}")
    return arbitrage_results


def run_cashflow_model():
    from cashflow_model import (
        get_avg_daily_profit_gbp,
        build_cashflow_df,
        npv,
        irr,
        DISCOUNT_RATE,
        OUTPUT_CSV,
    )
    avg_daily_profit_gbp = get_avg_daily_profit_gbp()
    cashflow_table = build_cashflow_df(avg_daily_profit_gbp)
    cashflow_table.to_csv(OUTPUT_CSV, index=False)
    cash_flows_list = cashflow_table["cash_flow_gbp"].tolist()
    project_npv_gbp = npv(cash_flows_list, DISCOUNT_RATE)
    project_irr_pct = irr(cash_flows_list) * 100
    print(f"  -> {OUTPUT_CSV.relative_to(_src_dir.parent)}")
    print(f"  NPV @ 10%: {project_npv_gbp:,.2f} GBP  |  IRR: {project_irr_pct:.2f}%")
    return cashflow_table, project_npv_gbp, project_irr_pct


def run_dispatch_plot():
    from chart_demand_price_windows import main as run_chart
    run_chart()
    print("  -> results/demand_price_windows_chart.png")


def run_sensitivity_heatmap():
    from sensitivity_heatmap import main as run_heatmap
    run_heatmap()
    print("  -> sensitivity_heatmap_irr.csv, sensitivity_heatmap_irr.png")


def main():
    print("BESS Investment Appraisal - full pipeline")
    print("=" * 60)
    print("Step 1: Daily arbitrage (charge 4 cheapest, discharge 4 dearest)...")
    run_daily_arbitrage()
    print()
    print("Step 2: 10-year cash flow, NPV and IRR...")
    run_cashflow_model()
    print()
    print("Step 3: Dispatch plot (demand + price + charge/discharge windows)...")
    run_dispatch_plot()
    print()
    print("Step 4: Sensitivity heatmap (CAPEX vs Revenue -> IRR %)...")
    run_sensitivity_heatmap()
    print()
    print("=" * 60)
    print("Done. See README.md (Executive Summary) and results/ for outputs.")


if __name__ == "__main__":
    main()
