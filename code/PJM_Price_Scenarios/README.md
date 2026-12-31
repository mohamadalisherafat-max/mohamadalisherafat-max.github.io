# How do simulated PJM prices change battery trading returns?

## Quick start with synthetic prices

From this folder with Python 3.12, use a fresh virtual environment. The example creates an artificial hourly price series with a fixed seed. It exercises the code without distributing the original PJM workbook. Results below refer to the historical study, so the example will give different numbers.

```sh
python -m pip install -r requirements.txt
python -m unittest
python sample.py
python scenarios.py example.xlsx
```

Mohammad Ali Sherafat · Milestone 2

This experiment holds a threshold controller fixed and varies the price generator. It uses PJM real-time prices, separate from the Italian day-ahead scenarios.

## Reproduce
Use Python 3.12 and the original workbook (supplied separately).

    python -m pip install -r requirements.txt
    python -m unittest -v
    python scenarios.py "Parameters(7).xlsx"

The script regenerates results.csv and validation.png. Each model has its own reproducible random stream. The CSV records each path's cash flow, final inventory and price extremes. The chart shows pointwise price percentiles and cash distributions.

## Experiment
The first 160 consecutive hourly observations calibrate both models and the controller. An undated numeric cell at Excel row 62259 is excluded. Each path starts at the first observed test price and covers 39 hours with 38 subsequent price changes.

* Empirical paths draw independent changes from the training increments.
* The AR model fits an intercept and lagged changes by least squares. Stable orders 1–24 compete on the same estimation rows using AIC. The selected order is 22. Simulation starts with known changes through the first test observation and adds Gaussian innovations. Both models accumulate changes without clipping. Long paths may drift and the short training history limits confidence in the fitted coefficients.

The controller buys at or below 23.23 USD/MWh and sells at or above 35.206 USD/MWh. Each episode starts at 0.5 MWh. Capacity is 1 MWh, grid power is limited to 1 MW and each direction has 90% efficiency. Only feasible energy is settled. These assumptions follow the power and initial inventory settings of the Milestone 2 comparison, which differ from Milestone 1.

| Price source | Paths | Mean cash USD | 5th–95th percentiles USD | Mean final MWh |
|---|---:|---:|---:|---:|
| Observed | 1 | 21.39 | — | 1.000 |
| Empirical | 1000 | 30.26 | −9.02 to 80.86 | 0.478 |
| AR | 1000 | 85.41 | 37.70 to 135.92 | 0.068 |

The observed cash flow falls inside the empirical range and below the AR range. AR paths ended much emptier on average, which increases cash received relative to holding inventory. Cash flow excludes remaining inventory value, capital costs, degradation and fees. These are scenario percentiles, not confidence intervals. One short historical window cannot establish which model generalizes better. Further testing should compare matched terminal inventory over multiple seasons.

## Original experiment
The original notebook yielded 510.29, 465.69 and 1490.49 for observed, empirical and AR respectively. These were single 192-hour runs, with thresholds estimated from each entire episode and requested trades settled before capacity clipping. The historical episode overlapped training. The revised experiment changes the horizon, calibration and settlement together, so its values cannot be used to attribute the effect of any single change.
