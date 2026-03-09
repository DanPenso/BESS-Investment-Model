"""
Fetch Market Index Data (MID) JSON from Elexon API, merge with demand CSV from data/,
forward-fill missing values. Saves merged table to results/.
"""
import pandas as pd
import requests
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = _ROOT / "data"
RESULTS_DIR = _ROOT / "results"
API_URL = "https://data.elexon.co.uk/bmrs/api/v1/balancing/pricing/market-index?format=json"
CSV_PATH = DATA_DIR / "response_1772998895321.csv"
OUTPUT_CSV = RESULTS_DIR / "demand_merged_with_mid.csv"


def fetch_mid_json() -> pd.DataFrame:
    """Fetch JSON from Elexon market-index API."""
    r = requests.get(API_URL, timeout=30)
    r.raise_for_status()
    data = r.json()
    if data is None:
        return pd.DataFrame()
    if isinstance(data, list):
        rows = data
    elif isinstance(data, dict):
        rows = data.get("data", data.get("items", data.get("results", [])))
        if isinstance(rows, dict):
            rows = list(rows.values()) if rows else []
    else:
        return pd.DataFrame()
    if not rows:
        return pd.DataFrame()
    df = pd.json_normalize(rows)
    if df.empty:
        return pd.DataFrame()
    col_map = {}
    for c in df.columns:
        c_lower = c.lower()
        if "settlement" in c_lower and "date" in c_lower:
            col_map[c] = "settlementDate"
        elif "settlement" in c_lower and "period" in c_lower:
            col_map[c] = "settlementPeriod"
        elif "price" in c_lower or "marketindexprice" in c_lower or "market_index_price" in c_lower:
            col_map[c] = "price"
    df = df.rename(columns=col_map)
    if "startTime" in df.columns or "startDateTime" in df.columns:
        time_col = "startTime" if "startTime" in df.columns else "startDateTime"
        df[time_col] = pd.to_datetime(df[time_col], utc=True)
        df["settlementDate"] = df[time_col].dt.strftime("%Y-%m-%d")
        df["settlementPeriod"] = (df[time_col].dt.hour * 2 + df[time_col].dt.minute // 30 + 1).clip(1, 50)
    if "price" not in df.columns and any("price" in c.lower() for c in df.columns):
        pcol = [c for c in df.columns if "price" in c.lower()][0]
        df["price"] = pd.to_numeric(df[pcol], errors="coerce")
    out_cols = [c for c in ["settlementDate", "settlementPeriod", "price"] if c in df.columns]
    return df[out_cols].drop_duplicates(subset=["settlementDate", "settlementPeriod"], keep="first")


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    demand = pd.read_csv(CSV_PATH)
    demand["StartTime"] = pd.to_datetime(demand["StartTime"], utc=True)
    demand["SettlementDate"] = demand["SettlementDate"].astype(str).str[:10]
    demand["SettlementPeriod"] = pd.to_numeric(demand["SettlementPeriod"], errors="coerce").astype("Int64")
    try:
        mid = fetch_mid_json()
    except requests.RequestException as e:
        print(f"API request failed: {e}")
        mid = pd.DataFrame()
    if mid.empty:
        merged = demand.copy()
        merged["price"] = pd.NA
    else:
        mid["settlementDate"] = pd.to_datetime(mid["settlementDate"], errors="coerce").dt.strftime("%Y-%m-%d")
        mid["settlementPeriod"] = pd.to_numeric(mid["settlementPeriod"], errors="coerce").astype("Int64")
        merged = demand.merge(
            mid,
            left_on=["SettlementDate", "SettlementPeriod"],
            right_on=["settlementDate", "settlementPeriod"],
            how="left",
        )
        merged = merged.drop(columns=["settlementDate", "settlementPeriod"], errors="ignore")
    merged = merged.ffill()
    merged.to_csv(OUTPUT_CSV, index=False)
    print(f"Merged shape: {merged.shape}")
    print(f"Saved to {OUTPUT_CSV.name}")
    return merged


if __name__ == "__main__":
    main()
