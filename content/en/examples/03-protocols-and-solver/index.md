---
title: Load Protocols, SolverOptions & Custom Events
linkTitle: 03 · Protocols & SolverOptions
description: Configure ConstantCurrent and PiecewiseProfile load ramps, tune SUNDIALS
  IDAS tolerances via SolverOptions, attach a non-terminal EventSpec monitor, and
  audit conservation budgets.
weight: 30
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/03-protocols-and-solver/notebook.ipynb
params:
  level: L1
  level_label: L1 · Quickstart
  extra: pemfrost[macro,viz]
  runtime: ~3 s
  thumbnail: fig_protocols_solver.webp
  mode: execute
---

{{< nb-meta case="03-protocols-and-solver" >}}

## Overview & Physical Motivation

Real PEMFC cold-start strategies rarely hold a single fixed current from $t = 0$: automotive stacks frequently use **stepped or ramped current loading** to avoid early voltage sag at low temperature while progressively boosting Joule self-heating. Evaluating such control protocols requires flexible load scheduling, tight DAE error tolerances, and custom monitoring events.

### Core API & Parameters

| Symbol | Role | Key Arguments |
|---|---|---|
| `ConstantCurrent` | Galvanostatic (fixed current density) load | `current_density_a_per_m2` [$\mathrm{A/m^2}$] |
| `PiecewiseProfile` | Arbitrary piecewise-linear current or voltage schedule | `times_s`, `values`, `mode="current"` |
| `SolverOptions` | Controls SUNDIALS IDAS DAE tolerances and step caps | `reltol`, `abstol`, `dt_initial_s`, `dt_max_s` |
| `default_events` | Built-in physical/domain/numerical stop conditions | `voltage_cutoff_v`, `pore_blockage_sat` |
| `EventSpec` | User-defined root/threshold trigger | `name`, `classification`, `indicator(diag)`, `terminal` (`True` stops run; `False` logs only) |

## 1. Configure `SolverOptions`, Custom `EventSpec` & Two Load Protocols

We compare a constant $1000\ \mathrm{A/m^2}$ load against a $400 \to 1200\ \mathrm{A/m^2}$ linear ramp over $0\text{–}4\ \mathrm{s}$ (held at $1200\ \mathrm{A/m^2}$ to $15\ \mathrm{s}$). Both runs share tight tolerances (`reltol=1e-8`, `abstol=1e-10`) and attach a non-terminal `voltage_drop_watch` event at $0.65\ \mathrm{V}$, then print the audited conservation budget tables.

{{< nb-cell case="03-protocols-and-solver" cell="c1" >}}

## 2. Compare Load Schedules, Voltage Response & Self-Heating

We plot the applied current schedule, cell voltage trajectory, and mean MEA temperature rise side by side to quantify the trade-off between early voltage margin and heating rate.

{{< nb-cell case="03-protocols-and-solver" cell="c2" >}}

### Reading the Output & Key Takeaways

1. **Early Voltage Margin vs Heating Rate (Panels a–c)**: Starting at $400\ \mathrm{A/m^2}$ keeps initial voltage significantly higher than the $1000\ \mathrm{A/m^2}$ constant load during $0\text{–}3\ \mathrm{s}$; once ramped to $1200\ \mathrm{A/m^2}$, voltage drops below the constant-load curve while self-heating accelerates and overtakes the baseline near $t \approx 10\ \mathrm{s}$.
2. **Tight Conservation Under Non-Smooth Ramp Corners**: Despite the slope discontinuity at $t = 4\ \mathrm{s}$, both runs maintain machine-reliable conservation residuals: total water and enthalpy at $10^{-11}\text{–}10^{-10}$, charge at $10^{-10}$, and gas species at $10^{-8}$.
3. **Non-Terminal vs Terminal Events**: Setting `terminal=False` in `EventSpec` lets you track operational warning thresholds (like $0.65\ \mathrm{V}$) without interrupting integration, while `default_events` still guards physical shutdown limits.

### Try Modifying

- Extend `t_end_s=35.0` to observe which protocol survives longer before hitting the $0.30\ \mathrm{V}$ cutoff.
- Flip `terminal=True` on `voltage_drop_watch` to verify that integration stops cleanly right at $0.65\ \mathrm{V}$.
