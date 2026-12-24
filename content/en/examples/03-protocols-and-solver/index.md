---
title: Load Protocols, SolverOptions & Custom Events
linkTitle: 03 · Protocols & SolverOptions
description: Configure ConstantCurrent and PiecewiseProfile load ramps, tune SUNDIALS
  IDAS tolerances via SolverOptions, attach a non-terminal EventSpec monitor, and
  audit conservation budgets.
weight: 30
math: true
params:
  level: L1
  level_label: L1 · Quickstart
  extra: pemfrost[macro,viz]
  runtime: ~3 s
  thumbnail: fig_protocols_solver.webp
  mode: execute
---

{{< nb-meta case="03-protocols-and-solver" >}}

## Overview

Cold-start operating strategies often ramp current gradually to build self-heating before freezing blocks catalyst-layer pores. Here we compare a step `ConstantCurrent` load against a `PiecewiseProfile` ramp, tune `SolverOptions`, attach a custom non-terminal `EventSpec`, and verify conservation budgets with `format_budget_table`.

## 1. Configure Solver, Events, and Operating Protocols

{{< nb-cell case="03-protocols-and-solver" cell="c1" >}}

## 2. Plot Current Profile vs Voltage and Temperature Response

{{< nb-cell case="03-protocols-and-solver" cell="c2" >}}
