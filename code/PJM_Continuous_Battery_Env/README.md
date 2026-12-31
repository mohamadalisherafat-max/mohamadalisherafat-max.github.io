# Continuous battery dispatch on PJM real-time prices

## Quick start with synthetic prices

From this folder with Python 3.12, use a fresh virtual environment. The example creates an artificial hourly price series with a fixed seed. It exercises the code without distributing the original PJM workbook. Results below refer to the historical study, so the example will give different numbers.

```sh
python -m pip install -r requirements.txt
python -m unittest
python sample.py
python evaluate.py example.xlsx
```

Mohammad Ali Sherafat · Milestone 1

This Gymnasium environment evaluates continuous power requests. The two benchmark controllers use random actions and percentile thresholds. No trained agent is included.

## Reproduce the experiment
Use Python 3.12 and the original workbook (supplied separately). Run in this directory.

    python -m pip install -r requirements.txt
    python -m unittest -v
    python evaluate.py "Parameters(7).xlsx"

The script regenerates the three CSV files from the first 192 PJM RT LMP prices in the Raw Data sheet. Each row represents one hour. All episodes start empty, as in the two milestone scripts. This overrides R0=1 and T=195 in the workbook. The initial inventory and power limits differ from Milestone 0, so results are not directly comparable.

## Dispatch and settlement
The observation contains stored MWh and the current price in USD/MWh. The action is a one-element array in MW, positive for import. The default 1 MWh battery can import or export up to 0.1 MW. Each direction has 90% efficiency (81% round trip). The simulator limits requested power to feasible power before calculating both energy and cash flow. A positive grid input of E adds 0.9 E to storage. Delivering E consumes E/0.9. The final price is settled once. No inventory is liquidated automatically.

The price observation has unbounded limits so the agent cannot infer future sample extrema. Gymnasium's checker warns about these limits. Input prices must still be finite. For shorter intervals set dt in hours and provide the corresponding price series.

## Results
The threshold controller requests full charging power at or below the 30th percentile and full discharging power at or above the 70th percentile. Otherwise it holds.

| Output | Threshold calibration | Evaluation | Cash flow | Ending MWh |
|---|---|---|---:|---:|
| reference.csv | Hours 1–192 | Hours 1–192 | $100.13 | 0 |
| holdout.csv | Hours 1–144 | Hours 145–192 | $23.73 | 0 |
| random.csv | Uniform actions, seeds 0–99 | Hours 145–192 | −$13.64 mean | 0.184 mean |

The original report's $108.33 is reproducible with the historical implementation, which settled requested power even when the battery could only partially fill the order and skipped the last interval. The reference run retains full-sample calibration for comparison. Only the holdout separates calibration and evaluation. The random runs use the same price path and vary the actions. Cash flow excludes remaining inventory value, fees, degradation and capital costs. These short simulations do not establish expected profitability.
