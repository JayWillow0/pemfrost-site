---
title: Coupling Time-Step Convergence & Offline-vs-Online Divergence
linkTitle: 10 · Convergence & Divergence
description: Quantify coupling-interval convergence and wall-time trade-offs (explicit
  vs Picard) and identify exact physical regimes where offline homogenized lookup
  tables diverge from live online coupling.
weight: 100
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/10-coupling-convergence/notebook.ipynb
params:
  level: L4
  level_label: L4 · Coupling & Benchmarks
  extra: pemfrost[all]
  runtime: sweep
  thumbnail: fig13_offline_online_divergence.webp
  mode: cached_artifact
---

{{< nb-meta case="10-coupling-convergence" >}}

## Overview & Physical Motivation

When running online micro–macro coupling, two practical numerical questions immediately arise for users:
1. **How small must the coupling interval $\Delta t_c$ be** so that operator-splitting error stays negligible without wasting compute on excessive 3D PNM calls?
2. **In which operating regimes does a fast offline lookup table fail**—forcing you to pay for online two-way coupling?

This verification case answers both questions quantitatively via a coupling time-step convergence study (`dt_c` sweep) and a multi-regime offline-vs-online divergence map.

### Key Concepts

- **Coupling Interval ($\Delta t_c$)**: Macro-to-micro synchronization period [s]. Smaller $\Delta t_c$ reduces splitting error (`rmse_mv` vs tight reference) at higher PNM call count (`pnm_calls`).
- **Mode Flip (`mode_flip = True`)**: The most consequential failure mode of offline homogenization—where offline predicts a completely different shutdown mechanism (e.g. `pore_blockage` vs `voltage_cutoff`) than online Picard coupling.

## 1. Coupling Time-Step Convergence & Cost–Accuracy Pareto Frontier

Comparing `explicit_event` against `picard_tight` across $\Delta t_c \in \{0.5, 1.0, 2.0\}\ \mathrm{s}$ establishes the accuracy–cost Pareto frontier (Figure 12 and convergence table).

{{< nb-cell case="10-coupling-convergence" cell="c1" >}}

## 2. Offline vs Online Divergence Regime Map

Next, we sweep across constant-current, current-step (`step_010_030`, `step_005_025`), low-coordination (`Z = 4` vs `Z = 6`), and milder thermal (`-8 °C`) regimes to map where path-independent offline closures depart from path-dependent online Picard solutions (Figure 13 and divergence table).

{{< nb-cell case="10-coupling-convergence" cell="c2" >}}

### Reading the Output & Key Takeaways

1. **Picard Tight Delivers $\sim 10\times$ Lower Splitting Error (Cell 1 Table & Figure 12)**: At $\Delta t_c = 1.0\ \mathrm{s}$, `picard_tight` achieves **`0.285 mV` RMSE** (`5.68 s` wall time, `203` PNM calls), nearly an order of magnitude more accurate than `explicit_event` (`2.73 mV` at `2.94 s`). At $\Delta t_c = 0.5\ \mathrm{s}$, Picard error shrinks further to **`0.112 mV`**, proving clean temporal convergence.
2. **Practical Rule of Thumb for $\Delta t_c$**: For production research runs requiring sub-millivolt coupling accuracy, `picard_tight` with $\Delta t_c = 1.0\ \mathrm{s}$ hits the sweet spot on the Pareto frontier; for rapid screening sweeps, `explicit_event` at $\Delta t_c = 1\text{–}2\ \mathrm{s}$ keeps voltage error under $3\ \mathrm{mV}$ in ~2–3 s.
3. **When Offline Homogenization Breaks Down (Cell 2 Table & Figure 13)**:
   - Under **low coordination + current step (`step_005_025_z4`)**, offline overpredicts survival time by **`+9.62 s`** (`63.36 s` vs `53.75 s`), incurs `112.4 mV` peak voltage error, and causes a **`mode_flip = True`** (predicting `pore_blockage` when online hits `voltage_cutoff`).
   - Under **steep through-plane ice gradients (`thermal_m8c_z6`, `max_ccl_ice_gradient = 0.5825`)**, peak voltage divergence reaches **`268.4 mV`** (`RMSE = 30.77 mV`) with another `mode_flip = True`.
   - Rule of thumb: use **online coupling** whenever through-plane CCL ice gradients exceed $\sim 0.3$, current steps occur mid-start, or pore coordination is sparse ($Z \le 4$).

### Next Steps

- Proceed to **Case 11 (Grid Convergence & Scaling)** to audit spatial mesh independence and 3D PNM computational scaling.
