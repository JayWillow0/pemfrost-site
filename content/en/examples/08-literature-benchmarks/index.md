---
title: 'Literature Benchmarks: Huo (2019) & Tajiri (2007) Validation'
linkTitle: 08 · Literature Benchmarks
description: Compare direct-prediction and transparently calibrated macro presets
  against digitized Huo (2019) and Tajiri (2007) sub-zero cold-start curves with automated
  RMSE tables.
weight: 80
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/08-literature-benchmarks/notebook.ipynb
params:
  level: L4
  level_label: L4 · Coupling & Benchmarks
  extra: pemfrost[macro,viz]
  runtime: ~21 s
  thumbnail: fig06_huo_tajiri.webp
  mode: cached_artifact
---

{{< nb-meta case="08-literature-benchmarks" >}}

## Overview & Physical Motivation

Validating a cold-start solver against published experimental benchmarks requires separating **model-physics errors** from **boundary-condition and calibration assumptions**. Two classic isothermal cold-start benchmarks are widely used in PEMFC literature:
- **Tajiri et al. (2007)** (Fig. 9): Experimental galvanostatic cold start at $-20\ ^\circ\mathrm{C}$ under controlled initial membrane hydration ($\lambda_0 = 3.4$ and dry-purge variants).
- **Huo et al. (2019)** (Fig. 4a / 5a): Reference numerical and experimental cold-start trajectories across $-10\ ^\circ\mathrm{C}$ and $-20\ ^\circ\mathrm{C}$.

This benchmark suite compares **uncalibrated direct predictions** (`huo2019`) against **transparently calibrated presets** (`tajiri2007_minus20c_calibrated`) across different cathode vapor boundary conditions (`dead-end`, `Robin`, `Dirichlet RH=0%`) and percolation-based ECSA cutoffs.

### How to Interpret the Metrics Table Columns

| Column | Physical Meaning |
|---|---|
| `status` & `stop_time_s` | Shutdown mechanism (`event:pore_blockage`, `event:voltage_cutoff`, or `completed`) and survival duration [s] |
| `bias_vs_huo_mv` / `rmse_vs_huo_mv` | Mean signed voltage bias and root-mean-square error [mV] vs digitized Huo (2019) points |
| `bias_vs_tajiri_mv` / `rmse_vs_tajiri_mv` | Mean voltage bias and RMSE [mV] vs digitized Tajiri (2007) experimental curve |
| `water_rel_residual` / `energy_rel_residual` | Global conservation audit across the entire run (all $\sim 10^{-13}\text{–}10^{-11}$) |

## 1. Benchmark Suite & Quantitative RMSE Table

We inspect the four benchmark cases configured by `default_huo_tajiri_cases()` alongside the full quantitative metrics table and voltage comparison plot (Figure 06).

{{< nb-cell case="08-literature-benchmarks" cell="c1" >}}

### Reading the Output & Key Takeaways

1. **Direct Prediction vs Transparent Calibration**: The uncalibrated `huo2019` direct prediction reproduces the shutdown timing closely (`82.46 s` vs `82.99 s`), while showing a `+75.95 mV` voltage offset (`RMSE = 78.99 mV` vs Huo) attributable to baseline ORR exchange-current parameters. With transparent ORR/resistance calibration (`calibrated_percolation_ecsa`), RMSE vs Huo drops to **`16.06 mV`** (`bias = +8.86 mV`) with realistic voltage cutoff at `78.72 s`.
2. **Sensitivity to Cathode Vapor Boundary Conditions**: Switching the GDL outer boundary from `dead-end` (zero vapor escape, stops at `82.99 s`) to `Robin` mass transfer (`99.66 s`) or `Dirichlet RH = 0%` (continuous dry-gas purge, survives past `120 s` with `max_ccl_ice = 0.897`) dramatically alters cold-start survival—highlighting why experimental gas-purge conditions must be matched precisely when benchmarking.
3. **Why Percolation ECSA Matters**: Adding percolation-aware ECSA loss (`calibrated_percolation_ecsa`) reproduces the sharp terminal voltage cliff (`v_end = 0.30 V` at `s_i = 0.8744`) seen in experiments, whereas pure geometric blockage (`calibrated_dead_end`) holds voltage near `0.60 V` until hitting the `0.974` pore-blockage stop.

### Next Steps

- To see how **3D pore-network microscale closures** replace empirical Bruggeman and ECSA formulas inside the macro solver, proceed to **Case 09 (Offline vs Online Bridge)**.
