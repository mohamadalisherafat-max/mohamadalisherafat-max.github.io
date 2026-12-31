# Continuous battery trading with SAC and TD3

## Quick start with synthetic prices

From this folder with Python 3.12, use a fresh virtual environment. The example creates an artificial hourly price series with a fixed seed. It exercises the code without distributing the original PJM workbook. Results below refer to the historical study, so the example will give different numbers.

```sh
python -m pip install -r requirements.txt
python -m unittest
python sample.py
python experiment.py example.xlsx --steps 9600 --output example_run
```

Mohammad Ali Sherafat · Milestone 3

Can a learned controller outperform a price threshold rule on previously unseen PJM prices? This pilot evaluates Soft Actor-Critic, Twin Delayed Deep Deterministic Policy Gradient and TD3 with training penalties for large and rapidly changing trades.

## Run
Use Python 3.12 and the original PJM workbook (provided separately). The pilot ran on CPU.

    python -m pip install -r requirements.txt
    python -m unittest -v
    python experiment.py "Parameters(7).xlsx" --steps 9600 --output replication

Use a fresh output directory. The default 96,000 steps is a longer experiment. The pilot uses 9,600 steps per agent and seed 42. Training generates Stable-Baselines3 checkpoints. This repository distributes the training code only. Monitor files log episode training rewards, including penalties for shaped TD3. episodes.csv records separate unpenalized evaluations. Limited steps count requests constrained by physical limits.

## Pilot results
Mean cash flow in USD over 39 hourly intervals, with one observed path and 30 paths per simulated set. Controllers receive the same paths and act deterministically during evaluation.

| Controller | Observed | Empirical | AR |
|---|---:|---:|---:|
| Threshold | 12.88 | 16.26 | 51.38 |
| SAC | 12.09 | 20.39 | 25.68 |
| TD3 | −0.75 | 18.41 | 36.44 |
| TD3 with shaping | −0.69 | 19.15 | 35.02 |

SAC achieved the highest mean on empirical scenarios. The threshold rule led on AR paths and the one observed path. On the observed path SAC ended with 0.2 MWh and the others with 0.8 MWh. Cash flow excludes remaining inventory, fees and degradation. Longer rolling evaluations with matched terminal inventory and multiple training seeds are needed to compare economic value.

## Design
The workbook provides 199 consecutive dated prices. The first 160 calibrate the 30th and 70th percentiles and price generators. Training uses 256 empirical and 256 autoregressive paths of 192 hours starting from the final training price. Evaluation starts at the first test price with independent simulation seeds. Both generators accumulate price changes and can drift over long horizons. The AR order is selected using AIC on common training rows.

A 1 MWh battery starts half full and operates between 20% and 80% charge with a 1 MW grid limit. Import adds 90% of purchased energy. Export removes delivered energy divided by 0.9. Only feasible trades settle. Observations contain stored energy, scaled price and price change, elapsed fraction and previous executed power. The shaped variant subtracts 0.02 times squared power and 0.05 times squared power change during training only.

## Historical comparison
The final Colab output is the historical reference. Earlier PDF scores differ. The historical implementation multiplied signed power by efficiency in both directions and ended before settling the final observation. Its test series included an undated value. The pilot uses corrected physics, valid hourly prices, independent training initialization, revised features, smaller networks and new weights. It is a separate experiment. No original checkpoint is required.
