"""Summarise scenario matrices without assuming a sampling interval."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

def audit(frame):
    if frame.empty or frame.columns.has_duplicates:
        raise ValueError("Expected distinct paths and at least one observation")
    values = frame.to_numpy(dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("Missing or non-finite observations")
    return dict(paths=values.shape[1], steps=len(values),
                unique_paths=len(np.unique(values.T, axis=0)),
                mean=values.mean(), std=values.std(), minimum=values.min(),
                maximum=values.max(), mean_absolute_change=np.abs(np.diff(values,axis=0)).mean()
                if len(values)>1 else None)

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("files",nargs="+",type=Path)
    files=parser.parse_args().files
    print(pd.DataFrame([dict(file=f.name, **audit(pd.read_csv(f))) for f in files]).round(3).to_string(index=False))
