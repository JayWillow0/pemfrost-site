---
title: First 1D MEA Cold-Start Simulation
linkTitle: 01 · First 1D Cold Start
description: Run a sub-zero (-20 °C) galvanostatic cold start with solve_macro, inspect
  termination classification and scalars, and plot cell voltage, temperature, and
  cathode CL ice evolution.
weight: 10
math: true
params:
  level: L1
  level_label: L1 · Quickstart
  extra: pemfrost[macro,viz]
  runtime: ~2 s
  thumbnail: fig_first_cold_start.webp
  mode: execute
---

{{< nb-meta case="01-first-cold-start" >}}

## Overview

In this introductory tutorial, we run a 1D through-plane PEMFC cold-start simulation at $T_0 = 253.15\ \mathrm{K}$ ($-20\ ^\circ\mathrm{C}$) and constant current density $j = 1000\ \mathrm{A/m^2}$ using the `tajiri2007_supercooled` preset.

Every quantity inside `pemfrost` is computed in **pure SI units** (`m`, `s`, `kg`, `mol`, `K`, `Pa`, `A`, `V`, `J`, `W`), and every run returns a structured `SimulationResult` containing `times_s`, `scalars`, `fields`, `termination`, `budget`, and `manifest`.

## 1. Run `solve_macro`

{{< nb-cell case="01-first-cold-start" cell="c1" >}}

## 2. Inspect Results and Plot Trajectories

`res.scalars` provides cell-level trajectories (`voltage_v`, `mean_temp_k`, `max_ccl_ice`, `max_ccl_liquid`, `max_pressure_pa`), while `res.fields` stores full spatial-temporal arrays across the 11-layer graded MEA (`T_all`, `s_i_all`, `s_l_all`, `lam_all`, `c_o2_all`, `eta_all`).

{{< nb-cell case="01-first-cold-start" cell="c2" >}}
