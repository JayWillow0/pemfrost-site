---
title: Offline Homogenization Bridge vs Online Two-Way Coupling
linkTitle: 09 · Offline vs Online Coupling
description: Compare four multiscale coupling fidelity levels — uncoupled macro, offline
  PAVA/PCHIP lookup bridge, online explicit-event coupling, and online in-step Picard
  coupling — with 3D micro snapshots.
weight: 90
math: true
params:
  level: L4
  level_label: L4 · Coupling & Benchmarks
  extra: pemfrost[all]
  runtime: ~20 s
  thumbnail: fig07_online_comparison.webp
  mode: cached_artifact
---

{{< nb-meta case="09-offline-vs-online-bridge" >}}

## Overview

`pemfrost.bridge` is the sole layer that imports both `pemfrost.macro` and `pemfrost.micro`, offering two complementary multiscale paradigms:

- **Offline homogenization (`homogenize_effective_properties` -> `to_macro_closures`)**: aggregates multi-realization PNM sweeps with PAVA isotonic projection and exports $C^1$/$C^2$ PCHIP CasADi-AD lookup closures with REV-aware capillary guards.
- **Online two-way coupling (`OnlineMacroMicroCoupler` / `run_online_coupled_cold_start`)**: exchanges local water/thermal forcing and Dirichlet-energy slice diffusivities between the 1D MEA DAE and live 3D pore network via `explicit_event` or `picard_tight` iterations.

## 1. Run Four-Level Coupling Comparison

{{< nb-cell case="09-offline-vs-online-bridge" cell="c1" >}}

## 2. Synchronized 3D Microscale Snapshots & Percolation Metrics

During the online Picard coupled cold start, the live 3D CL+MPL pore network is sampled at `t = 0.0 s`, `60.18 s`, `75.18 s`, and terminal shutdown (`88.55 s`), tracking accessible/plugged/isolated pore volume fractions, active Pt ratio, membrane-side vs interface-side deactivation asymmetry, and relative diffusivity.

{{< nb-cell case="09-offline-vs-online-bridge" cell="c2" >}}
