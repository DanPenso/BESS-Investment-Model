# UK BESS Investment Appraisal – Day Ahead Arbitrage Model

---

## Business Problem

> *"How can a 50 MW / 100 MWh battery maximize revenue in the UK wholesale market using day-ahead demand forecasts?"*

---

## The Solution

- **Automated ingestion** of Elexon "Insights Solution" API data (TSDF demand forecasts and Market Index Data / MID for prices), with fallback to demand-correlated synthetic price when the API is unavailable.
- An operational **Dispatch Algorithm** that, for each day, identifies the **4 cheapest** settlement periods to charge (100 MWh) and the **4 most expensive** to discharge (85 MWh after losses), with 85% round-trip efficiency.
- A **10-year Financial Model** (NPV at 10% discount rate, IRR) with £40M CAPEX, £300k/year OPEX, and **1.5% p.a. revenue degradation** to reflect battery health over time.
- **Sensitivity analysis** (CAPEX ±20%, revenue ±20%, efficiency 80%) with an IRR heatmap and a clear Go/No-Go recommendation.

---

## Key Visuals

### Demand vs. Price (Dispatch Plot)

Transmission system demand (MW) and market price (£/MWh) over time, with **charge windows** (4 lowest-price half-hours) and **discharge windows** (4 highest-price half-hours) shaded.

![Demand vs. Price with charge/discharge windows](results/demand_price_windows_chart.png)

### IRR Sensitivity Heatmap

IRR (%) as CAPEX and revenue vary from −20% to +20%. Green = higher IRR, red = lower.

![IRR Sensitivity: CAPEX vs Revenue](results/sensitivity_heatmap_irr.png)

---

## Results

- **Project IRR:** 11.2% (base case) | **Payback:** 7.2 years  
- **Total carbon offset (illustrative):** ~10,000–12,000 tonnes CO₂/year (based on ~31 GWh discharged per year displacing marginal gas; actual impact depends on grid mix and displacement assumption).

---

## Repo structure & quick start

```
/data      Demand forecast CSV (e.g. response_1772998895321.csv)
/notebooks Jupyter notebooks for detailed analysis
/src       Python scripts (API fetcher, arbitrage, cash flow, sensitivity, charts)
/results   Charts (PNGs), Sensitivity Table, cash flow and arbitrage outputs
```

```bash
pip install -r requirements.txt
# Place your demand CSV in data/
python src/run_full_analysis.py
```

Outputs (dispatch plot, sensitivity heatmap, sensitivity table, cash flow table) are written to `results/`. See `BESS_Investment_Report.md` for the full 2-page report and Go/No-Go.
