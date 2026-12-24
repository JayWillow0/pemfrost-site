---
title: Quasi-Static 3D CL+MPL Invasion, Freezing & O₂ Transport
linkTitle: 06 · Quasi-Static CL+MPL PNM
description: Generate a 3D T2 CL+MPL composite pore network, run quasi-static capillary
  invasion, 8.7% freezing volume expansion, dead-cluster percolation pruning, and
  pure-tube PyVista 3D rendering.
weight: 60
math: true
params:
  level: L3
  level_label: L3 · Microscale PNM
  extra: pemfrost[viz]
  runtime: ~5 s
  thumbnail: fig01_cl_mpl_cross_section.webp
  mode: cached_artifact
---

{{< nb-meta case="06-quasistatic-cl-mpl" >}}

## Overview

`pemfrost.micro` models the catalyst layer (CL) and microporous layer (MPL) as a **pure-SI 3D T2 cylindrical-throat pore network**. The quasi-static chain (`run_mode_a_sweep`) couples:

1. **Capillary invasion percolation** (Washburn / Purcell entry pressures);
2. **Exact mass-conserving 8.7% freezing volume expansion** and molecular-cutoff throat plugging;
3. **Dead-cluster percolation pruning** classifying every pore into `ACCESSIBLE`, `PLUGGED`, or `INACCESSIBLE`;
4. **Bosanquet & restricted configurational O₂ transport** plus three-mechanism Pt active-site deactivation (adapted from Ye et al. 2019).

## 1. Build Composite Network and Run Quasi-Static Sweep

{{< nb-cell case="06-quasistatic-cl-mpl" cell="c1" >}}

## 2. Mechanistic Transport & Pt Deactivation Curves

Beyond visual morphology, `plot_mode_a_summary_png` quantifies how isolated dead clusters accelerate O₂ transport collapse and Pt active-site deactivation well before nominal pore saturation reaches unity.

{{< nb-cell case="06-quasistatic-cl-mpl" cell="c2" >}}
