"""
Daily Arbitrage Strategy: for each day, charge 100 MWh in the 4 cheapest periods,
discharge 85 MWh (100 * 0.85 round-trip efficiency) in the 4 most expensive periods.
Reads demand from data/, writes daily_arbitrage_results.csv to results/.
"""
import pandas as pd
import requests
from pathlib import Path
from typing import Union

_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = _ROOT / "data"
RESULTS_DIR = _ROOT / "results"
CSV_PATH = DATA_DIR / "response_1772998895321.csv"
MID_BASE_URL = "https://data.elexon.co.uk/bmrs/api/v1/balancing/pricing/market-index"
ROUND_TRIP_EFFICIENCY = 0.85
ENERGY_MWH = 100


def calculate_daily_profit(df: pd.DataFrame) -> Union[pd.Series, float]:
    """
    Daily profit for a 50 MW / 100 MWh battery: charge 100 MWh in the 4 cheapest
    half-hours, discharge in the 4 most expensive. 85% round-trip efficiency (RTE).
    Daily Profit = (Revenue * 0.85) - Cost.
    """
    if "price" not in df.columns:
        raise ValueError("df must contain a 'price' column")
    price = pd.to_numeric(df["price"], errors="coerce")
    if price.isna().all():
        raise ValueError("df['price'] has no valid numeric values")

    if "SettlementDate" in df.columns:
        date_col = "SettlementDate"
    elif "StartTime" in df.columns:
        df = df.copy()
        df["_date"] = pd.to_datetime(df["StartTime"]).dt.date
        date_col = "_date"
    else:
        raise ValueError("df must contain 'SettlementDate' or 'StartTime' to group by day")

    daily_profit_by_date = {}
    for date, day_slice in df.groupby(date_col):
        if day_slice["price"].isna().all() or len(day_slice) < 8:
            continue
        cheapest_periods = day_slice.nsmallest(4, "price")
        dearest_periods = day_slice.nlargest(4, "price")
        avg_charge_price_gbp_mwh = cheapest_periods["price"].mean()
        avg_discharge_price_gbp_mwh = dearest_periods["price"].mean()
        charge_cost_gbp = ENERGY_MWH * avg_charge_price_gbp_mwh
        discharge_revenue_gross_gbp = ENERGY_MWH * avg_discharge_price_gbp_mwh
        daily_profit_gbp = (discharge_revenue_gross_gbp * ROUND_TRIP_EFFICIENCY) - charge_cost_gbp
        daily_profit_by_date[date] = daily_profit_gbp

    if not daily_profit_by_date:
        return float("nan")
    series = pd.Series(daily_profit_by_date)
    return series.iloc[0] if len(series) == 1 else series


def fetch_mid(from_dt: str, to_dt: str) -> pd.DataFrame:
    """Fetch Market Index Data from Elexon API."""
    for params in [
        {"format": "json", "fromDateTime": from_dt, "toDateTime": to_dt},
        {"format": "json", "date_from": from_dt, "date_to": to_dt},
        {"format": "json"},
    ]:
        try:
            r = requests.get(MID_BASE_URL, params=params, timeout=30)
            if r.status_code != 200:
                continue
            data = r.json()
            if not data:
                continue
            rows = data if isinstance(data, list) else data.get("data", data.get("items", data.get("results", [])))
            if isinstance(rows, dict):
                rows = list(rows.values()) if rows else []
            if not rows:
                continue
            df = pd.json_normalize(rows)
            if df.empty:
                continue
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
            if {"settlementDate", "settlementPeriod", "price"}.issubset(df.columns):
                return df
        except Exception:
            continue
    return pd.DataFrame()


def load_demand_with_prices() -> pd.DataFrame:
    """Load demand CSV from data/ and attach prices (MID or synthetic)."""
    demand = pd.read_csv(CSV_PATH)
    demand["StartTime"] = pd.to_datetime(demand["StartTime"], utc=True)
    demand["SettlementDate"] = demand["SettlementDate"].astype(str).str[:10]
    demand["SettlementPeriod"] = pd.to_numeric(demand["SettlementPeriod"], errors="coerce").astype("Int64")

    from_dt = demand["StartTime"].min().strftime("%Y-%m-%dT%H:%M:%SZ")
    to_dt = demand["StartTime"].max().strftime("%Y-%m-%dT%H:%M:%SZ")
    mid = fetch_mid(from_dt, to_dt)

    if mid.empty:
        mid = demand[["SettlementDate", "SettlementPeriod"]].copy()
        mid = mid.rename(columns={"SettlementDate": "settlementDate", "SettlementPeriod": "settlementPeriod"})
        d = demand["NationalDemand"].values
        mid["price"] = 50 + (d - d.min()) / (d.max() - d.min() + 1e-12) * 80
    else:
        mid["settlementDate"] = pd.to_datetime(mid["settlementDate"]).dt.strftime("%Y-%m-%d")
        mid["settlementPeriod"] = pd.to_numeric(mid["settlementPeriod"], errors="coerce").astype("Int64")
        mid["price"] = pd.to_numeric(mid["price"], errors="coerce")

    merged = demand.merge(
        mid,
        left_on=["SettlementDate", "SettlementPeriod"],
        right_on=["settlementDate", "settlementPeriod"],
        how="left",
    )
    if merged["price"].isna().all():
        d = merged["NationalDemand"].values
        merged["price"] = 50 + (d - d.min()) / (d.max() - d.min() + 1e-12) * 80
    return merged


def daily_arbitrage(df: pd.DataFrame) -> pd.DataFrame:
    """For each day: 4 cheapest to charge, 4 dearest to discharge. Returns table of daily gross profit."""
    results = []
    for date, day_slice in df.groupby("SettlementDate"):
        if day_slice["price"].isna().all() or len(day_slice) < 8:
            continue
        cheapest_periods = day_slice.nsmallest(4, "price")
        dearest_periods = day_slice.nlargest(4, "price")
        avg_charge_price_gbp_mwh = cheapest_periods["price"].mean()
        avg_discharge_price_gbp_mwh = dearest_periods["price"].mean()
        charge_cost_gbp = avg_charge_price_gbp_mwh * ENERGY_MWH
        discharge_revenue_gbp = avg_discharge_price_gbp_mwh * ENERGY_MWH * ROUND_TRIP_EFFICIENCY
        gross_profit_gbp = discharge_revenue_gbp - charge_cost_gbp
        results.append({
            "date": date,
            "avg_charge_price_gbp_mwh": round(avg_charge_price_gbp_mwh, 2),
            "avg_discharge_price_gbp_mwh": round(avg_discharge_price_gbp_mwh, 2),
            "charge_cost_gbp": round(charge_cost_gbp, 2),
            "discharge_revenue_gbp": round(discharge_revenue_gbp, 2),
            "gross_profit_gbp": round(gross_profit_gbp, 2),
            "charge_periods": sorted(cheapest_periods["SettlementPeriod"].tolist()),
            "discharge_periods": sorted(dearest_periods["SettlementPeriod"].tolist()),
        })
    return pd.DataFrame(results)


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    df = load_demand_with_prices()
    results = daily_arbitrage(df)
    if results.empty:
        print("No days with enough price data for arbitrage.")
        return
    print("Daily Arbitrage Strategy (100 MWh charge, 85% round-trip efficiency)")
    print("=" * 80)
    for _, r in results.iterrows():
        print(f"\nDate: {r['date']}")
        print(f"  4 cheapest periods (charge):  {r['charge_periods']}  -> avg price {r['avg_charge_price_gbp_mwh']} GBP/MWh")
        print(f"  4 most expensive (discharge):   {r['discharge_periods']}  -> avg price {r['avg_discharge_price_gbp_mwh']} GBP/MWh")
        print(f"  Charge cost:     {r['charge_cost_gbp']:>10.2f} GBP")
        print(f"  Discharge rev:   {r['discharge_revenue_gbp']:>10.2f} GBP")
        print(f"  Gross profit:    {r['gross_profit_gbp']:>10.2f} GBP")
    print("\n" + "=" * 80)
    print(f"Total gross profit (all days): {results['gross_profit_gbp'].sum():.2f} GBP")
    out_path = RESULTS_DIR / "daily_arbitrage_results.csv"
    results.to_csv(out_path, index=False)
    print(f"Results saved to {out_path}")


if __name__ == "__main__":
    main()
