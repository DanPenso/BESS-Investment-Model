"""
Project paths: data and results directories for professional folder structure.
Run scripts from project root: python src/run_full_analysis.py
"""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RESULTS_DIR = PROJECT_ROOT / "results"

DEMAND_CSV_PATH = DATA_DIR / "response_1772998895321.csv"
DAILY_ARBITRAGE_RESULTS_CSV = RESULTS_DIR / "daily_arbitrage_results.csv"
CASHFLOW_MODEL_CSV = RESULTS_DIR / "cashflow_model.csv"
SENSITIVITY_TABLE_CSV = RESULTS_DIR / "sensitivity_table.csv"
SENSITIVITY_HEATMAP_IRR_CSV = RESULTS_DIR / "sensitivity_heatmap_irr.csv"
DEMAND_MERGED_WITH_MID_CSV = RESULTS_DIR / "demand_merged_with_mid.csv"

DEMAND_CHART_PNG = RESULTS_DIR / "demand_chart.png"
DEMAND_PRICE_CHART_PNG = RESULTS_DIR / "demand_price_chart.png"
DEMAND_PRICE_WINDOWS_CHART_PNG = RESULTS_DIR / "demand_price_windows_chart.png"
SENSITIVITY_HEATMAP_IRR_PNG = RESULTS_DIR / "sensitivity_heatmap_irr.png"
