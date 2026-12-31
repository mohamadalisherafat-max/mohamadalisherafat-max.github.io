# Battery arbitrage on PJM real-time prices

## Quick start with synthetic prices

From this folder with Python 3.12, use a fresh virtual environment. The example creates an artificial hourly price series with a fixed seed. It exercises the code without distributing the original PJM workbook. Results below refer to the historical study, so the example will give different numbers.

```sh
python -m pip install -r requirements.txt
python -m unittest
python sample.py
python benchmark.py example.xlsx
```

Mohammad Ali Sherafat · Milestone 0

How much does a threshold strategy gain from knowing the evaluation period during tuning? This benchmark separates historical calibration from dispatch on subsequent prices. It compares a threshold search, tabular backward dynamic programming (DP) and regression-based backward approximate dynamic programming (ADP).

## Run
With Python 3.10+ and the supplied workbook, run from this directory

    python -m pip install -r requirements.txt
    python -m unittest
    python benchmark.py "Parameters(6).xlsx"

The workbook is separate. Only the first 192 hourly PJM RT LMP values in Raw Data are used. The script writes evaluation.csv in the current directory. Hour 0 is the first test hour. Price is USD/MWh.

## Results
The full-sample threshold search reproduces $331.71 at buy 34 and sell 47. This descriptive result uses future information. For the chronological test, calibration uses January 1–6, 2005 and evaluation uses January 7–8. Training selects 34 and 64 from 4,005 valid threshold pairs.

| Method | Test cash flow | Charges | Discharges |
|---|---:|---:|---:|
| Threshold | $92.48 | 1 | 2 |
| DP | $96.61 | 0 | 1 |
| ADP | $96.61 | 0 | 1 |

All three sold the initial inventory at $107.34/MWh. The threshold method then spent $34.00 recharging and recovered $29.87 at mandatory liquidation. Both DP methods made identical decisions on this short sample. A single price spike dominates these results. Longer rolling evaluations across seasons are needed before ranking strategies.

## Model and scope
Each run starts with 1 MWh in a 1 MWh battery. Charge and discharge efficiencies are each 90%, giving 81% round-trip efficiency. Only empty and full states are allowed. The battery ends empty. Cash flow excludes initial inventory cost, transaction fees, degradation and capital costs. It is not net profit.

Both DP policies use a 50-bin distribution of hourly price changes from training only. Future prices are clipped to the training range. Tabular DP interpolates marginal stored energy values on a grid with spacing up to $0.30/MWh. ADP fits a separate least-squares model per hour using price, energy, their product, squared price and an intercept. It samples 200 states per step with seed 42 and integrates over all price-change bins.

This standalone reimplementation standardizes time indexing, efficiency conventions and terminal liquidation. It replaces Colab module generation and random subsampling of price shocks. The original report's DP and ADP figures describe a different experiment. The DRL agent is a later research objective.

Baseline acknowledged in the milestone report — [EnergyStorage_I](https://github.com/wbpowell328/stochastic-optimization/tree/master/EnergyStorage_I).
