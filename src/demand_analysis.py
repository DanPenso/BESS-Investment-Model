"""
UK demand forecast analysis: load CSV from data/, plot demand series,
compute overhead, find peak/trough. Saves chart to results/.
"""
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = _ROOT / "data"
RESULTS_DIR = _ROOT / "results"
CSV_PATH = DATA_DIR / "response_1772998895321.csv"


def main():
    df = pd.read_csv(CSV_PATH)
    df["StartTime"] = pd.to_datetime(df["StartTime"], utc=True)
    df["TransmissionSystemDemand"] = df["TransmissionSystemDemand"].astype(float)
    df["NationalDemand"] = df["NationalDemand"].astype(float)
    df["SystemOverhead"] = df["TransmissionSystemDemand"] - df["NationalDemand"]

    idx_peak = df["NationalDemand"].idxmax()
    idx_trough = df["NationalDemand"].idxmin()
    peak_time = df.loc[idx_peak, "StartTime"]
    trough_time = df.loc[idx_trough, "StartTime"]
    peak_mw = df.loc[idx_peak, "NationalDemand"]
    trough_mw = df.loc[idx_trough, "NationalDemand"]

    print("Peak Demand (NationalDemand):")
    print(f"  Time:  {peak_time}")
    print(f"  Value: {peak_mw:,.0f} MW")
    print()
    print("Trough (lowest demand):")
    print(f"  Time:  {trough_time}")
    print(f"  Value: {trough_mw:,.0f} MW")
    print()
    print("System overhead (Transmission - National) range:")
    print(f"  Min: {df['SystemOverhead'].min():,.0f} MW")
    print(f"  Max: {df['SystemOverhead'].max():,.0f} MW")

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(df["StartTime"], df["TransmissionSystemDemand"], label="Transmission system demand", color="C0")
    ax.plot(df["StartTime"], df["NationalDemand"], label="National demand", color="C1")
    ax.set_xlabel("Time")
    ax.set_ylabel("Demand (MW)")
    ax.set_title("UK demand forecast: Transmission system vs national demand")
    ax.legend(loc="upper right")
    ax.grid(True, alpha=0.3)
    ax.axvline(peak_time, color="C1", linestyle="--", alpha=0.5)
    ax.axvline(trough_time, color="C2", linestyle="--", alpha=0.5)
    fig.autofmt_xdate()
    plt.tight_layout()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.savefig(RESULTS_DIR / "demand_chart.png", dpi=150)
    plt.close()
    print(f"Saved {RESULTS_DIR / 'demand_chart.png'}")


if __name__ == "__main__":
    main()
