---
title: 耦合步长收敛性与离线/在线偏离边界
linkTitle: 10 · 耦合收敛与偏离机制
description: 定量分析显式与 Picard 耦合的时间步长收敛性与耗时-精度权衡，揭示离线查表模型相对在线双向耦合发生显著偏离的物理边界。
weight: 100
math: true
params:
  level: L4
  level_label: L4 · 耦合与基准验证
  extra: pemfrost[all]
  runtime: sweep
  thumbnail: fig13_offline_online_divergence.webp
  mode: cached_artifact
---

{{< nb-meta case="10-coupling-convergence" >}}

## 概述

离线均质化查表速度快，但隐含假设有效传质仅是单一饱和度的函数 $D_{\mathrm{eff}}(s_i)$，忽略了冻结路径依赖与穿平面空间非均匀性。本案例定量回答两个核心问题：

1. 在线双向耦合随耦合时间步长 $\Delta t_c$ 的收敛精度与耗时权衡（`examples/plot_coupling_convergence.py`）；
2. 在强瞬态与空间梯度下，离线查表在哪些工况会显著偏离在线 Picard 紧耦合（`examples/plot_offline_vs_online_divergence.py`）。

## 1. 耦合步长收敛性与计算开销权衡

{{< nb-cell case="10-coupling-convergence" cell="c1" >}}

## 2. 离线查表与在线耦合的偏离机制

{{< nb-cell case="10-coupling-convergence" cell="c2" >}}
