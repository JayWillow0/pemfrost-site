---
title: Coupling Time-Step Convergence & Offline-vs-Online Divergence
linkTitle: 10 · Convergence & Divergence
description: Quantify coupling-interval convergence and wall-time trade-offs (explicit
  vs Picard) and identify exact physical regimes where offline homogenized lookup
  tables diverge from live online coupling.
weight: 100
math: true
params:
  level: L4
  level_label: L4 · Coupling & Benchmarks
  extra: pemfrost[all]
  runtime: sweep
  thumbnail: fig13_offline_online_divergence.webp
  mode: cached_artifact
---

{{< nb-meta case="10-coupling-convergence" >}}

## Overview

Offline lookup tables are fast, but assume a unique mapping $D_{\mathrm{eff}}(s_i)$ independent of local freezing history and through-plane heterogeneity. These two studies quantify:

1. **Numerical convergence** of online coupling with respect to coupling interval $\Delta t_c$ (`examples/plot_coupling_convergence.py`).
2. **Physical divergence** between offline homogenized closures and online Picard coupling under strong spatial/transient gradients (`examples/plot_offline_vs_online_divergence.py`).

## 1. Coupling Time-Step Convergence & Cost-Accuracy Trade-Off

{{< nb-cell case="10-coupling-convergence" cell="c1" >}}

## 2. Where Does an Offline Lookup Table Depart from Online Coupling?

{{< nb-cell case="10-coupling-convergence" cell="c2" >}}
