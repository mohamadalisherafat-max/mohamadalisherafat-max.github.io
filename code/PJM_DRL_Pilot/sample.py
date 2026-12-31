"""Create a synthetic 199-hour demonstration input. No historical prices."""
from pathlib import Path
import numpy as np
import pandas as pd

if __name__ == "__main__":
    path = Path("example.xlsx")
    if path.exists():
        raise SystemExit("example.xlsx already exists. Move it before generating another.")
    hour = np.arange(199)
    price = 37 + 13*np.sin(2*np.pi*(hour-10)/24)
    price += np.random.default_rng(42).normal(0, 4, len(hour))
    pd.DataFrame({"Day": pd.date_range("2025-01-01", periods=len(hour), freq="h"),
                  "PJM RT LMP": price.round(2)}).to_excel(path, sheet_name="Raw Data", index=False)
