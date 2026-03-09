# Notebooks

Place Jupyter notebooks (`.ipynb`) here for detailed, step-by-step analysis.

Example: run the full pipeline from a notebook by adding the project root to the path and calling the scripts in `src/`:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd().parent / "src"))
from run_full_analysis import main
main()
```

Or run individual steps: `daily_arbitrage`, `cashflow_model`, `chart_demand_price_windows`, `sensitivity_heatmap`.
