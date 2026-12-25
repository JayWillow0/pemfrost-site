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

## 概述与物理动机

使用在线跨尺度耦合时，工程与科研用户最常遇到两个核心问题：
1. **耦合步长 $\Delta t_c$ 要取多小**，才能在不浪费大量三维 PNM 计算的前提下，把算子分裂误差压到毫伏级以下？
2. **哪些工况下快速离线查表会失效**，从而必须启用在线双向耦合？

本案例通过耦合步长收敛扫描与多工况离线/在线偏离图谱，给出定量的工程选型边界。

### 关键概念

- **耦合步长（$\Delta t_c$）**：宏观与微观同步数据的时间间隔 [s]。步长越小，相对参考解的电压分裂误差（`rmse_mv`）越低，但微观调用次数（`pnm_calls`）增加。
- **停机模式翻转（`mode_flip = True`）**：离线均质化最危险的失真情形——离线模型预测出与在线 Picard 完全不同的停机机理（例如误判为孔隙堵塞，而真实耦合已触发电压截止）。

## 1. 耦合步长收敛与精度-耗时 Pareto 前沿

在 $\Delta t_c \in \{0.5, 1.0, 2.0\}\ \mathrm{s}$ 范围内对比 `explicit_event` 与 `picard_tight` 的电压 RMSE、微观调用次数与墙钟耗时（图 12 与收敛表）。

{{< nb-cell case="10-coupling-convergence" cell="c1" >}}

## 2. 离线均质化 vs 在线紧耦合偏离边界图谱

跨恒流、阶跃变载（`step_010_030`、`step_005_025`）、低配位数（`Z = 4` vs `Z = 6`）与温和冷启动（`-8 °C`）等多类工况，系统刻画无路径依赖查表与路径依赖在线耦合的偏离程度（图 13 与偏离表）。

{{< nb-cell case="10-coupling-convergence" cell="c2" >}}

### 读表读图要点与关键结论

1. **Picard 紧耦合将分裂误差降低约一个数量级（表 1 与图 12）**：在 $\Delta t_c = 1.0\ \mathrm{s}$ 下，`picard_tight` 的电压 RMSE 仅 **`0.285 mV`**（耗时 `5.68 s`，`203` 次微观调用），远优于同步长的 `explicit_event`（`2.73 mV`，耗时 `2.94 s`）；步长加密至 `0.5 s` 时，Picard 误差进一步收敛到 **`0.112 mV`**。
2. **$\Delta t_c$ 工程推荐**：正式论文/高精度预测优先选用 `picard_tight` + $\Delta t_c = 1.0\ \mathrm{s}$（位于 Pareto 最优拐点）；大批量快速初筛可用 `explicit_event` + $\Delta t_c = 1\text{–}2\ \mathrm{s}$（2–3 秒内将误差控制在 $3\ \mathrm{mV}$ 以内）。
3. **离线查表失效的三大判据（表 2 与图 13）**：
   - **低配位数 + 变载阶跃（`step_005_025_z4`）**：离线高估运行寿命 **`+9.62 s`**（`63.36 s` vs `53.75 s`），最大电压偏差 `112.4 mV`，且触发 **`mode_flip = True`**；
   - **强穿平面冰梯度（`thermal_m8c_z6`，`max_ccl_ice_gradient = 0.5825`）**：最大电压偏离高达 **`268.4 mV`**（`RMSE = 30.77 mV`），同样发生停机模式翻转；
   - **选型原则**：当穿平面冰饱和度梯度 $> 0.3$、存在中途变载或孔隙网络低配位（$Z \le 4$）时，必须使用在线双向耦合。

### 延伸学习

- 继续阅读 **案例 11（网格收敛、孔数缩放与守恒验证）**，评估空间网格独立性与三维孔隙网络代表性体元（REV）尺度要求。
