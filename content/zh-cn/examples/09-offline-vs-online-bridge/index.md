---
title: 离线均质化桥接与在线双向耦合对比
linkTitle: 09 · 离线与在线双向耦合
description: 在同一冷启动算例下系统对比四级耦合精度：纯宏观、离线均质化查表桥接、在线显式事件耦合与在线步内 Picard 紧耦合，并展示 3D 微观演化云图。
weight: 90
math: true
params:
  level: L4
  level_label: L4 · 耦合与基准验证
  extra: pemfrost[all]
  runtime: ~20 s
  thumbnail: fig07_online_comparison.webp
  mode: cached_artifact
---

{{< nb-meta case="09-offline-vs-online-bridge" >}}

## 概述

`pemfrost.bridge` 是架构中唯一同时导入 `pemfrost.macro` 与 `pemfrost.micro` 的桥接层，提供两种互补的跨尺度策略：

- **离线均质化桥接（`homogenize_effective_properties` → `to_macro_closures`）**：对多随机实现孔隙网络扫描做 PAVA 保序投影，导出带 SHA-256 校验与 REV 守卫的 $C^1$/$C^2$ PCHIP 闭合（兼容 CasADi 自动微分）。
- **在线双向耦合（`OnlineMacroMicroCoupler` / `run_online_coupled_cold_start`）**：支持显式事件触发（`explicit_event`）与步内 Picard 紧耦合（`picard_tight`），在求解步内实时交换产水/温度驱动与精确 Dirichlet 能量分层有效扩散系数。

## 1. 四级耦合方案电压与结冰轨迹对比

{{< nb-cell case="09-offline-vs-online-bridge" cell="c1" >}}

## 2. 在线耦合三维微观快照与渗流定量指标

在在线 Picard 紧耦合冷启动过程中，系统于 `0.0 s`、`60.18 s`、`75.18 s` 及终止时刻（`88.55 s`）同步采样三维 CL+MPL 孔隙网络，完整记录可达/堵塞/孤立孔隙体积分数、Pt 活性衰减及膜侧与界面侧的空间非均匀失活特征。

{{< nb-cell case="09-offline-vs-online-bridge" cell="c2" >}}
