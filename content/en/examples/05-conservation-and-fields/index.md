---
title: Conservation Auditing & Spatiotemporal MEA Field Visualization
linkTitle: 05 · Conservation & Fields
description: Audit discrete water, energy, charge, and gas-species conservation residuals
  and plot 2D through-plane spatiotemporal maps of temperature, ice saturation, and
  membrane water content.
weight: 50
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/05-conservation-and-fields/notebook.ipynb
params:
  level: L2
  level_label: L2 · Custom Physics
  extra: pemfrost[macro,viz]
  runtime: ~2 s
  thumbnail: fig_spatiotemporal_fields.webp
  mode: execute
---

{{< nb-meta case="05-conservation-and-fields" >}}

## Overview & Physical Motivation

A converged voltage curve alone does **not** guarantee a physically valid simulation—poorly discretized phase-change or boundary fluxes can silently leak water mass or energy. In `pemfrost`, every macro run automatically computes a **post-hoc conservation budget** (`res.budget`) across all five water phases (vapor, membrane/ionomer water, supercooled liquid, ice, and boundary fluxes), total enthalpy, anode-vs-cathode charge balance, and individual gas species ($\mathrm{H_2}$, $\mathrm{N_2}$, $\mathrm{O_2}$).

Beyond cell-averaged scalars, understanding *where* freezing initiates requires inspecting the full **through-plane spatiotemporal fields** (`res.fields`) across the graded 11-layer MEA mesh (from anode GDL/MPL/CL through the membrane to cathode CL/MPL/GDL).

### Key Result Attributes

| Attribute | Shape / Type | Physical Meaning |
|---|---|---|
| `res.budget` | `ConservationBudget` | Relative global conservation errors (target $< 10^{-8}$) |
| `res.fields["T_all"]` | `(Nt, Nx)` [K] | Through-plane temperature distribution across MEA cells |
| `res.fields["s_i_all"]` | `(Nt, Nx)` [-] | Ice saturation $s_i(x,t)$—pinpoints the freezing front |
| `res.fields["lam_all"]` | `(Nt, Nx)` [-] | Ionomer water content $\lambda(x,t)$ across membrane & CLs |

## 1. Run Simulation & Audit Conservation Budget

We run the $-20\ ^\circ\mathrm{C}$ cold start until physical voltage cutoff ($27.38\ \mathrm{s}$) and print the formatted conservation table via `format_budget_table(res.budget)`.

{{< nb-cell case="05-conservation-and-fields" cell="c1" >}}

## 2. Plot Through-Plane Spatiotemporal Maps

We visualize `T_all`, `s_i_all`, and `lam_all` as 2D space-time heatmaps (`x` = time [s], `y` = finite-volume cell index ordered from **Anode** at bottom to **Cathode** at top).

{{< nb-cell case="05-conservation-and-fields" cell="c2" >}}

### Reading the Output & Key Takeaways

1. **Audited Machine-Tight Conservation**: Total 5-phase water residual is `2.464e-12`, total enthalpy residual is `4.511e-12`, charge balance is `5.122e-12`, and all gas species ($\mathrm{H_2}, \mathrm{N_2}, \mathrm{O_2}$) are below `3e-9`—providing an objective numerical quality certificate.
2. **Spatial Localization of Freezing (Panel b)**: Ice saturation $s_i(x,t)$ builds exclusively in the cathode CL cells (upper-middle band) and peaks near the CCL/MPL interface before shutting down the cell, while the anode side stays ice-free.
3. **Asymmetric Membrane Hydration (Panel c)**: Electro-osmotic drag pulls water from anode to cathode while ORR generates additional water on the cathode side, creating a clear through-plane $\lambda$ gradient across the membrane and CLs.
4. **Nearly Uniform Through-Plane Temperature (Panel a)**: Because the MEA is thermally thin ($\sim 0.5\ \mathrm{mm}$ total thickness), through-plane temperature gradients are small compared to the overall $+2.3\ \mathrm{K}$ temporal self-heating rise.

### Try Modifying

- Plot `res.fields["c_o2_all"]` (oxygen concentration) or `res.fields["s_l_all"]` (supercooled liquid) using the same `pcolormesh` pattern to observe $\mathrm{O_2}$ depletion right where $s_i$ approaches $0.93$.
- Loosen `SolverOptions(reltol=1e-4)` and compare how `res.budget` residuals respond—demonstrating why conservation auditing catches under-resolved solves.
