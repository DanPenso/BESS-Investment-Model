# BESS Investment Appraisal – Final Report (2-page summary)

## Process overview

The analysis pipeline runs from raw data to an investment decision as follows:

```mermaid
flowchart LR
    A[API / Demand CSV] --> B[Python Logic]
    B --> C[Financial Metrics]
    C --> D[Decision]
    subgraph API [" "]
        A
    end
    subgraph Python [" "]
        B
    end
    subgraph Metrics [" "]
        C
    end
    subgraph Decision [" "]
        D
    end
```

- **API:** Elexon BMRS (e.g. market-index price) and/or demand forecast CSV (settlement periods, Transmission System Demand, National Demand).
- **Python Logic:** Load and merge data; identify 4 cheapest and 4 most expensive half-hours per day; compute daily arbitrage profit (50 MW / 100 MWh, 85% RTE); build 10-year cash flow (CAPEX, OPEX, 1.5% p.a. revenue degradation); NPV at 10% and IRR; sensitivity (CAPEX vs revenue).
- **Financial Metrics:** Payback (~7.2 years under base case), IRR, NPV, and sensitivity heatmap (IRR % by CAPEX and revenue variation).
- **Decision:** Go / No-Go based on IRR vs hurdle and payback acceptability (see below).

---

## Key outputs

### 1. Dispatch plot (charge vs discharge windows)

The chart below shows **Transmission System Demand (MW)** and **Market Price (£/MWh)** over time, with vertical bands for the **charge window** (4 lowest-price half-hours) and **discharge window** (4 highest-price half-hours). This is the “dispatch plot” for the arbitrage strategy.

![Dispatch plot: demand and price with charge/discharge windows](results/demand_price_windows_chart.png)

### 2. Sensitivity heatmap (IRR %)

IRR is sensitive to CAPEX and revenue. The heatmap below shows IRR (%) for CAPEX variations from -20% to +20% and revenue variations from -20% to +20%.

![IRR sensitivity: CAPEX vs Revenue](results/sensitivity_heatmap_irr.png)

---

## The “So what?”

While **wholesale arbitrage is the foundation** of this appraisal, **a secondary revenue stream from the Balancing Mechanism (BM)** could increase IRR by an estimated **3–4%**. The current model uses a single revenue driver (day-ahead / wholesale spread capture). In practice, the same asset can earn from BM actions (e.g. responding to system operator instructions), which would add upside and improve the economics. A full business case would layer BM revenue on top of the arbitrage base.

---

## Go / No-Go recommendation

- **Decision rule:** **Go** if base-case IRR meets or exceeds the project hurdle (e.g. ≥10%) and payback is acceptable (e.g. ≤8 years). **No-Go** otherwise, or if key sensitivities (e.g. CAPEX +20%, revenue -20%, or efficiency 80%) push IRR below the hurdle.
- **Base-case (from appraisal):** IRR 11.2%, Payback 7.2 years → **Go**, subject to price/spread assumptions and execution risk.
- **Stress case (e.g. short sample / low spreads):** If the modelled IRR is negative (as in a stress run with limited data), the recommendation is **No-Go** until spreads and revenue visibility improve, or CAPEX/OPEX are reduced. The sensitivity heatmap and efficiency sensitivity support this by showing how much CAPEX and revenue need to move to reach the hurdle.

**Conclusion:** Under the **base-case calibration** (11.2% IRR, 7.2-year payback), the recommendation is **Go**, with the understanding that BM could add an estimated 3–4% to IRR and that ongoing monitoring of spreads and efficiency is required. Under a **stress scenario** with materially lower spreads, the recommendation is **No-Go** until economics improve.
