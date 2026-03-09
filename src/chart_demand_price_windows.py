"""
Dispatch plot: TransmissionSystemDemand (MW) left, Market Price (GBP/MWh) right.
Vertical shaded areas: Charge Window (4 lowest prices), Discharge Window (4 highest).
Reads from data/ and results/; saves chart to results/.
"""
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.patches import Patch

_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = _ROOT / "data"
RESULTS_DIR = _ROOT / "results"
CSV_PATH = DATA_DIR / "response_1772998895321.csv"
MERGED_CSV = RESULTS_DIR / "demand_merged_with_mid.csv"
OUTPUT_PNG = RESULTS_DIR / "demand_price_windows_chart.png"


def load_demand_with_price() -> pd.DataFrame:
    """Load demand from data/; use merged price from results/ if valid, else synthetic."""
    demand = pd.read_csv(CSV_PATH)
    demand["StartTime"] = pd.to_datetime(demand["StartTime"], utc=True)
    demand["TransmissionSystemDemand"] = demand["TransmissionSystemDemand"].astype(float)
    if MERGED_CSV.exists():
        merged = pd.read_csv(MERGED_CSV)
        merged["StartTime"] = pd.to_datetime(merged["StartTime"], utc=True)
        price = pd.to_numeric(merged["price"], errors="coerce")
        if price.notna().any():
            demand["price"] = price.values
            return demand
    d = demand["NationalDemand"].astype(float).values
    demand["price"] = 50 + (d - d.min()) / (d.max() - d.min() + 1e-12) * 80
    return demand


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    df = load_demand_with_price()
    df = df.sort_values("StartTime").reset_index(drop=True)
    lowest = df.nsmallest(4, "price")
    highest = df.nlargest(4, "price")
    interval_min = (df["StartTime"].diff().dropna().min().total_seconds() / 60) if len(df) > 1 else 30

    fig, ax1 = plt.subplots(figsize=(14, 6))
    ax1.set_xlabel("Time")
    ax1.set_ylabel("Transmission system demand (MW)", color="C0")
    ax1.tick_params(axis="y", labelcolor="C0")
    ax1.grid(True, alpha=0.3)
    for _, row in lowest.iterrows():
        t = row["StartTime"]
        ax1.axvspan(t, t + pd.Timedelta(minutes=interval_min), alpha=0.25, color="green")
    for _, row in highest.iterrows():
        t = row["StartTime"]
        ax1.axvspan(t, t + pd.Timedelta(minutes=interval_min), alpha=0.25, color="red")
    ax1.plot(df["StartTime"], df["TransmissionSystemDemand"], color="C0", linewidth=2)
    ax2 = ax1.twinx()
    ax2.patch.set_visible(False)
    ax2.plot(df["StartTime"], df["price"], color="C1", linewidth=2)
    ax2.set_ylabel("Market price (GBP/MWh)", color="C1")
    ax2.tick_params(axis="y", labelcolor="C1")
    handles = [
        ax1.get_lines()[0],
        ax2.get_lines()[0],
        Patch(facecolor="green", alpha=0.25),
        Patch(facecolor="red", alpha=0.25),
    ]
    labels = [
        "Transmission system demand (MW)",
        "Market price (GBP/MWh)",
        "Charge window (4 lowest prices)",
        "Discharge window (4 highest prices)",
    ]
    ax1.legend(handles, labels, loc="upper left")
    plt.title("Transmission system demand and market price with charge/discharge windows")
    fig.autofmt_xdate()
    plt.tight_layout()
    plt.savefig(OUTPUT_PNG, dpi=150)
    plt.close()
    print(f"Saved {OUTPUT_PNG.name}")


if __name__ == "__main__":
    main()
