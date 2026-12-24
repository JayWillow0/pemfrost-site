---
title: 网格收敛、孔数缩放与守恒残差验证
linkTitle: 11 · 数值验证与性能缩放
description: 开展 1D MEA 空间网格加密收敛研究、全相守恒残差验证以及高达万级孔隙的三维孔隙网络计算缩放基准测试。
weight: 110
math: true
params:
  level: L5
  level_label: L5 · 验证与微结构设计
  extra: pemfrost[all]
  runtime: sweep
  thumbnail: fig09_verification_scaling.webp
  mode: cached_artifact
---

{{< nb-meta case="11-verification-and-scaling" >}}

## 概述

`pemfrost` 遵循严格的数值纪律：单次计算默认标记 `convergence: not_established_by_single_run`，必须通过系统的网格加密研究（`run_grid_convergence_study`）与孔数缩放实验验证离散误差与计算复杂度。

## 1. 空间网格收敛、守恒残差与孔数缩放结果

{{< nb-cell case="11-verification-and-scaling" cell="c1" >}}
