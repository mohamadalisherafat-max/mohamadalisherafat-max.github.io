# Mohammad Ali Sherafat · Engineering portfolio

[Open portfolio](https://mohamadalisherafat-max.github.io/) · [Academic research](https://mohamadalisherafat-max.github.io/research.html) · [Interactive dispatch](https://mohamadalisherafat-max.github.io/#dispatch)

My projects examine how batteries respond to price uncertainty and degradation, alongside work on electronics, RF systems and maintenance.

## Reproducible projects

| Project | Implementation |
|---|---|
| [Battery dispatch](code/PJM_Battery_Benchmark) | Threshold search, DP and regression ADP |
| [Continuous control](code/PJM_Continuous_Battery_Env) | Gymnasium environment with feasible trade settlement |
| [Price scenarios](code/PJM_Price_Scenarios) | Empirical and autoregressive price changes |
| [Trading agents](code/PJM_DRL_Pilot) | SAC, TD3 and action penalties |
| [Calabria](code/Calabria) | Scenario data checks and dispersion statistics |
| [Environmental monitor](code/Arduino_Environmental_Monitor) | Arduino firmware and C++ decision tests |
| [Digital design](code/DISA_Digital_Architectures) | SPICE circuits, VHDL counter and testbench |

Each folder includes a README. Run the PJM projects in separate virtual environments. Each contains a sample workbook generator for trying the software independently of the original market files. The simulator on the website uses the 48 test prices from the historical dispatch benchmark.

## Website

The static site runs directly from index.html. Use Python to preview locally with `python -m http.server 8000`. The project pages credit research collaborators and distinguish lab measurements, model outputs and proposed work.

## Industrial automation

[Automation projects](https://mohamadalisherafat-max.github.io/#automation) include Siemens S7 programming and commissioning, Siemens LOGO! relay logic, and WinCC HMI/SCADA diagnostics. [Try the simulated command and feedback panel](https://mohamadalisherafat-max.github.io/#scada).
