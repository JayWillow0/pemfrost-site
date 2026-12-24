---
title: Grid Convergence, Pore-Count Scaling & Conservation Verification
linkTitle: 11 · Verification & Scaling
description: Establish spatial discretization convergence across refined 1D MEA meshes,
  audit machine-precision conservation residuals, and benchmark 3D pore-network scaling
  up to 10 000+ pores.
weight: 110
math: true
params:
  level: L5
  level_label: L5 · Verification & Design
  extra: pemfrost[all]
  runtime: sweep
  thumbnail: fig09_verification_scaling.webp
  mode: cached_artifact
---

{{< nb-meta case="11-verification-and-scaling" >}}

## Overview

In `pemfrost`, a single run explicitly reports `convergence: not_established_by_single_run`. Spatial convergence and computational scaling are established through dedicated verification benchmarks (`run_grid_convergence_study` and `examples/plot_verification_and_scaling.py`).

## 1. Spatial Grid Refinement & Pore-Count Scaling Results

{{< nb-cell case="11-verification-and-scaling" cell="c1" >}}
