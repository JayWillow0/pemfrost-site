---
title: Offline Homogenization Bridge vs Online Two-Way Coupling
linkTitle: 09 · Offline vs Online Coupling
description: Compare four multiscale coupling fidelity levels — uncoupled macro, offline
  PAVA/PCHIP lookup bridge, online explicit-event coupling, and online in-step Picard
  coupling — with 3D micro snapshots.
weight: 90
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/09-offline-vs-online-bridge/notebook.ipynb
params:
  level: L4
  level_label: L4 · Coupling & Benchmarks
  extra: pemfrost[all]
  runtime: ~20 s
  thumbnail: fig07_online_comparison.webp
  mode: cached_artifact
---

{{< nb-meta case="09-offline-vs-online-bridge" >}}

## Overview & Physical Motivation

Connecting 3D pore-network physics (`pemfrost.micro`) to a 1D MEA cold-start DAE (`pemfrost.macro`) is the central architectural capability of `pemfrost.bridge`. Because `macro` and `micro` never import each other directly, `bridge` provides **two distinct multiscale strategies** so users can trade computational speed against path-dependent fidelity:

| Strategy | How Micro Feeds Macro | Strengths & Limitations |
|---|---|---|
| **Uncoupled Macro** | Empirical Bruggeman exponent ($D_{\mathrm{eff}}/D_0 = \varepsilon^{1.5}$) | Fastest (`~1.7 s`), ignores 3D pore connectivity & dead clusters |
| **Offline 1-Way Bridge** | Pre-runs multi-realization PNM sweeps $\to$ PAVA isotonic projection $\to$ $C^1/C^2$ PCHIP CasADi lookup closures $D_{\mathrm{eff}}(s_i), a_{\mathrm{Pt}}(s_i)$ | Fast (`~2.1 s`), smooth AD Jacobians, assumes path-independent quasi-static state |
| **Online Explicit Event** | Invokes live 3D PNM whenever macro ice saturation shifts beyond a trigger threshold (`80` micro updates) | Captures local spatial ice gradients (`~3.3 s`) |
| **Online In-Step Picard Tight** | Iterates macro DAE and 3D PNM to self-consistency inside each coupling interval (`217` micro updates, `216` Picard iters) using exact Dirichlet-energy slice diffusivity decomposition | Highest two-way path-dependent accuracy (`~7.3 s`) |

### Key API Quick Reference

- `homogenize_effective_properties` + `to_macro_closures`: Converts PNM sweeps into monotonic $C^1/C^2$ CasADi closures for offline bridging.
- `run_online_coupled_cold_start(config=OnlineCouplingConfig(...))`: Runs full two-way coupled cold start with synchronized 3D microscale snapshots.

## 1. Four-Level Multiscale Comparison (Accuracy, Cost & Conservation)

We compare all four strategies on the same cold-start benchmark, inspecting stop time, peak/end voltage, microscale update counts, wall-clock cost, and audited conservation residuals (Figure 07 and summary table).

{{< nb-cell case="09-offline-vs-online-bridge" cell="c1" >}}

## 2. Synchronized 3D Pore-Network Cloud-Map Snapshots

During the online two-way coupled run, `pemfrost.bridge` extracts synchronized 3D CL+MPL snapshots directly tied to the macroscopic time clock (`0.0 s`, `60.18 s`, `75.18 s`, and shutdown at `88.55 s`), enabling direct visual and quantitative correlation between cell voltage drop and 3D pore-level blockage (Figure 08).

{{< nb-cell case="09-offline-vs-online-bridge" cell="c2" >}}

### Reading the Output & Key Takeaways

1. **Cost-vs-Fidelity Ladder (Cell 1 Table & Figure 07)**: Moving from uncoupled Bruggeman (`1.67 s`) to offline PCHIP (`2.08 s`), online explicit event (`3.32 s`), and online Picard tight (`7.28 s`) takes less than $4.4\times$ wall time while maintaining audited water/energy conservation at $10^{-14}\text{–}10^{-11}$. Notice that online Picard predicts a noticeably steeper terminal voltage drop (`v_end = 0.5795 V` vs `0.6106 V` offline) as localized through-plane ice gradients choke $\mathrm{O_2}$ access.
2. **Spatial Asymmetry Inside the Catalyst Layer (Cell 2 Table & Figure 08)**: At $t = 88.55\ \mathrm{s}$ (`cl_ice_saturation = 0.8459`), Pt activity on the **interface side** (`0.0739`) is over $4\times$ lower than on the **membrane side** (`0.3223`), mean CL $\mathrm{O_2}$ plunges to **`5.97%`** of GDL concentration, and normalized effective diffusivity falls to **`0.36%`** of dry (`network_relative_diffusivity_to_dry = 0.003589`).
3. **When Is Offline Enough vs Online Necessary?**: Under steady moderate load with small through-plane ice gradients, offline PCHIP tracks online Picard closely; under load steps, low coordination numbers, or steep thermal/ice gradients, path-dependent divergence grows sharply—quantified systematically in **Case 10**.

### Next Steps

- Continue to **Case 10 (Coupling Convergence & Divergence)** to see how to choose coupling step size $\Delta t_c$ and identify exactly when online two-way coupling becomes mandatory.
