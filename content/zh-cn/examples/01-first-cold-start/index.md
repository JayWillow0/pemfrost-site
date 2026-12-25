---
title: 第一次 1D MEA 冷启动仿真
linkTitle: 01 · 首次 1D 冷启动
description: 使用 solve_macro 运行 -20 °C 恒流冷启动仿真，读取终止事件分类、电压/温度标量与阴极催化层结冰演化曲线。
weight: 10
math: true
params:
  level: L1
  level_label: L1 · 入门基础
  extra: pemfrost[macro,viz]
  runtime: ~2 s
  thumbnail: fig_first_cold_start.webp
  mode: execute
---

{{< nb-meta case="01-first-cold-start" >}}

## 概述与物理动机

PEMFC 零下冷启动的成败取决于**产热自升温**与**阴极催化层（CCL）结冰堵塞**之间的竞争：电化学反应一方面释放焦耳热与过电位废热促使电堆升温至 $0\ ^\circ\mathrm{C}$ 以上，另一方面在阴极催化层持续生成产水；若自升温慢于结冰速率，孔隙冰饱和度 $s_i$ 迅速攀升并阻断 $\mathrm{O_2}$ 传输与 Pt 活性位点，最终导致电池电压骤降熄火。

本入门案例使用 `tajiri2007_supercooled` 预设，在 $T_0 = 253.15\ \mathrm{K}$（$-20\ ^\circ\mathrm{C}$）、恒流密度 $j = 1000\ \mathrm{A/m^2}$ 下运行一次 1D 穿平面 MEA 冷启动仿真。

### 核心概念与 API 速查

- **纯 SI 单位制**：框架内部所有输入与输出均采用严格 SI 单位（`K`, `Pa`, `m`, `s`, `A/m^2`, `V`），例如 $-20\ ^\circ\mathrm{C}$ 需写作 `253.15`。
- **关键物理量**：
  - `lambda_init`（$\lambda$）：初始膜/离聚物含水量（$\mathrm{mol\ H_2O / mol\ SO_3^-}$）。初始膜越干燥，可缓冲吸收的产水越多，延迟结冰。
  - `s_i` / `s_l`：催化层孔隙中固体冰与过冷液态水占总孔隙体积的比例（$0$ 为全干，$1$ 为完全填满）。
- **`solve_macro(preset, t_end_s, overrides)`**：返回结构化 `SimulationResult`，包含 `times_s`（时间点）、`scalars`（单体级曲线）、`fields`（时空二维场）、`termination`（终止分类）、`budget`（守恒残差）与 `manifest`（配置指纹）。

## 1. 运行 `solve_macro` 并检查终止分类

下面通过 `overrides` 覆写初始温度、环境温度与初始膜含水量（`lambda_init = 6.0`），并打印关键标量及显式终止状态。

{{< nb-cell case="01-first-cold-start" cell="c1" >}}

## 2. 绘制电压、温升与阴极催化层水相演化

从 `res.scalars` 提取时间序列，并排绘制冷启动熄火的三大耦合特征：电压跌落、自升温幅度以及阴极催化层的冰/过冷液态水相变过程。

{{< nb-cell case="01-first-cold-start" cell="c2" >}}

### 读图要点与关键结论

1. **物理截止而非数值崩溃**：输出 `event:voltage_cutoff (physical)`（$t = 27.38\ \mathrm{s}$）表明求解器精确捕捉到了 $0.30\ \mathrm{V}$ 物理电压截止事件，属于正常物理停机。
2. **结冰主导的熄火机理**：停机时峰值 CCL 冰饱和度已达 $s_i = 0.9309$，而 MEA 平均温升仅 $+2.28\ \mathrm{K}$（仍处于 $-17.7\ ^\circ\mathrm{C}$ 深冷区），热量不足以融冰。
3. **过冷液态水瞬态（图 c）**：在 `macro-v1-sc` 协议下，产水先短暂以过冷液态（$s_l$）累积，再快速相变转化为固体冰（$s_i$）。

### 动手尝试

- **模拟冷启动前吹扫干燥**：将 `"macro.lambda_init"` 从 `6.0` 降至 `3.0`，观察膜储水裕量如何显著延长运行时间；
- **提高启动环境温度**：将 `"macro.t_init"` 与 `"macro.t_ambient"` 调整为 `263.15`（$-10\ ^\circ\mathrm{C}$），对比自升温裕度变化。
