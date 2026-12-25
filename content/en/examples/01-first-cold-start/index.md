---
title: First 1D MEA Cold-Start Simulation
linkTitle: 01 · First 1D Cold Start
description: Run a sub-zero (-20 °C) galvanostatic cold start with solve_macro, inspect
  termination classification and scalars, and plot cell voltage, temperature, and
  cathode CL ice evolution.
weight: 10
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/01-first-cold-start/notebook.ipynb
params:
  level: L1
  level_label: L1 · Quickstart
  extra: pemfrost[macro,viz]
  runtime: ~2 s
  thumbnail: fig_first_cold_start.webp
  mode: execute
---

{{< nb-meta case="01-first-cold-start" >}}

## Overview & Physical Motivation

During sub-zero PEMFC cold start, electrochemical oxygen reduction (ORR) generates both **waste heat** (raising MEA temperature toward $0\ ^\circ\mathrm{C}$) and **product water** inside the cathode catalyst layer (CCL). Cold start succeeds if self-heating warms the stack above freezing before ice clogs the CCL pores; otherwise, ice saturation $s_i$ blocks $\mathrm{O_2}$ access and active Pt sites, causing cell voltage to collapse.

This introductory case runs a 1D through-plane MEA cold-start simulation at $T_0 = 253.15\ \mathrm{K}$ ($-20\ ^\circ\mathrm{C}$) and constant current density $j = 1000\ \mathrm{A/m^2}$ using the `tajiri2007_supercooled` preset.

### Key Concepts & API Quick Reference

- **Pure SI Convention**: Every input and output uses strict SI units (`K`, `Pa`, `m`, `s`, `A/m^2`, `V`)—e.g. $-20\ ^\circ\mathrm{C}$ is passed as `253.15`.
- **Core State Variables**:
  - `lambda_init` ($\lambda$): Initial ionomer/membrane water content ($\mathrm{mol\ H_2O / mol\ SO_3^-}$). Lower $\lambda$ leaves more water-storage headroom in the membrane before free pore water forms.
  - `s_i` / `s_l`: Pore volume fraction occupied by solid ice / supercooled liquid water ($0$ = dry, $1$ = completely filled).
- **`solve_macro(preset, t_end_s, overrides)`**: Returns a `SimulationResult` bundle containing `times_s`, `scalars` (cell-level curves), `fields` (2D space-time arrays), `termination` (why the run stopped), `budget` (conservation residuals), and `manifest` (reproducibility hash).

## 1. Run `solve_macro` and Inspect Termination

We override initial temperature, ambient temperature, and initial membrane water content (`lambda_init = 6.0`) and print the high-level run summary, including the explicit `termination.classification` (`physical` vs `domain` vs `numerical`).

{{< nb-cell case="01-first-cold-start" cell="c1" >}}

## 2. Visualize Voltage, Thermal Response & Water-Phase Evolution

Next, we extract time-series trajectories from `res.scalars` and plot the three coupled physical signatures of a cold-start failure: cell voltage collapse, modest Joule/reaction self-heating, and rapid supercooled-to-ice conversion in the cathode CL.

{{< nb-cell case="01-first-cold-start" cell="c2" >}}

### Reading the Output & Key Takeaways

1. **Physical Cutoff at $t = 27.38\ \mathrm{s}$**: The solver reports `event:voltage_cutoff (physical)`—meaning the run stopped cleanly when cell voltage crossed the $0.30\ \mathrm{V}$ physical shutdown threshold, **not** because of numerical failure.
2. **Ice-Dominated Failure Mechanism**: Peak CCL ice saturation climbs to $s_i = 0.9309$, choking $\mathrm{O_2}$ transport and active Pt sites while mean MEA temperature rises by only $+2.28\ \mathrm{K}$ (remaining near $-17.7\ ^\circ\mathrm{C}$).
3. **Supercooled Liquid Transient (Panel c)**: Under the `macro-v1-sc` protocol, product water first accumulates briefly as supercooled liquid ($s_l$) before freezing rapidly into ice ($s_i$).

### Try Modifying

- **Dry purge before cold start**: Change `"macro.lambda_init": 3.0` to observe how drier membrane storage delays ice formation and extends operating time.
- **Milder ambient temperature**: Set `"macro.t_init": 263.15` and `"macro.t_ambient": 263.15` ($-10\ ^\circ\mathrm{C}$) to compare self-heating margin.
