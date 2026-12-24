---
title: 'Literature Benchmarks: Huo (2019) & Tajiri (2007) Validation'
linkTitle: 08 · Literature Benchmarks
description: Compare direct-prediction and transparently calibrated macro presets
  against digitized Huo (2019) and Tajiri (2007) sub-zero cold-start curves with automated
  RMSE tables.
weight: 80
math: true
params:
  level: L4
  level_label: L4 · Coupling & Benchmarks
  extra: pemfrost[macro,viz]
  runtime: ~21 s
  thumbnail: fig06_huo_tajiri.webp
  mode: cached_artifact
---

{{< nb-meta case="08-literature-benchmarks" >}}

## Overview

`pemfrost.benchmarks` bundles digitized reference curves from **Huo et al. (2019)** (*Applied Energy* 233–234, 776–788) and **Tajiri et al. (2007)** (*J. Power Sources* 165, 279–286) with explicit reading-uncertainty metadata. Direct-prediction presets preserve published physical parameters without hidden fitting, whereas calibrated presets are named separately and document their exact degrees of freedom.

## 1. Run Multi-Case Benchmark Suite & Inspect RMSE Table

{{< nb-cell case="08-literature-benchmarks" cell="c1" >}}
