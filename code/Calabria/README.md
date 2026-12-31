# Day-ahead price scenarios for Calabria

I created two datasets using day-ahead prices from the Calabria bidding zone, sourced from the [ENTSO-E Transparency Platform](https://transparency.entsoe.eu/). Each matrix contains 100 simulated paths of 1,920 steps. The question for battery control is how often a change in price creates a trading opportunity.

## How the paths differ

| Price statistic | Empirical | Hybrid autoregressive |
|---|---:|---:|
| Mean | 114.99 | 111.17 |
| Standard deviation | 31.91 | 38.02 |
| Minimum | 0.00 | 41.66 |
| Maximum | 289.00 | 222.67 |
| Mean absolute change per step | 26.64 | 10.76 |

The hybrid paths had greater overall dispersion but smaller changes from one step to the next. A controller tuned on the empirical series therefore faces different short-term trading opportunities on the hybrid series. Both matrices contained 100 distinct paths and no missing or infinite observations.

## Reproduce the checks

Install NumPy and pandas. The audit accepts one numeric column per path with a header row. The original market files are separate. The tests use small in-memory examples.

    python -m unittest
    python audit.py empirical_scenarios.csv hybrid_transformed_ar_scenarios.csv
