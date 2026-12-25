---
title: 守恒残差审计与 MEA 时空场可视化
linkTitle: 05 · 守恒审计与空间场
description: 审计水、能量、电荷与气体组分五相守恒残差，并提取 11 层 MEA 穿平面温度、冰饱和度与膜含水量的二维时空演化云图。
weight: 50
math: true
params:
  level: L2
  level_label: L2 · 自定义本构
  extra: pemfrost[macro,viz]
  runtime: ~2 s
  thumbnail: fig_spatiotemporal_fields.webp
  mode: execute
---

{{< nb-meta case="05-conservation-and-fields" >}}

## 概述与物理动机

仅仅看到一条平滑的电压曲线并**不足以证明仿真物理可信**——若相变源项或边界通量离散存在漏洞，质量或能量可能在不知情的情况下悄然泄露。`pemfrost` 会在每次宏观求解后自动执行**全局守恒审计（`res.budget`）**，覆盖五相水总量（水蒸气、膜结合水、过冷液态水、固体冰及边界进出通量）、总焓能量、阴阳极电荷以及各气体组分（$\mathrm{H_2}, \mathrm{N_2}, \mathrm{O_2}$）。

同时，要定位“冰到底先结在 MEA 哪一层”，必须查看贯穿 11 层非均匀有限体积网格（从阳极 GDL/MPL/CL 经质子膜到阴极 CL/MPL/GDL）的**穿平面时空场（`res.fields`）**。

### 核心输出字段速查

| 字段 | 维度与单位 | 物理含义 |
|---|---|---|
| `res.budget` | `ConservationBudget` | 全局相对守恒残差（工程合格标准通常 $< 10^{-8}$） |
| `res.fields["T_all"]` | `(Nt, Nx)` [K] | 穿平面温度场 $T(x,t)$ |
| `res.fields["s_i_all"]` | `(Nt, Nx)` [-] | 冰饱和度时空场 $s_i(x,t)$，直接定位结冰前沿 |
| `res.fields["lam_all"]` | `(Nt, Nx)` [-] | 膜与催化层离聚物含水量场 $\lambda(x,t)$ |

## 1. 运行仿真并输出守恒审计表

运行 $-20\ ^\circ\mathrm{C}$ 冷启动直至电压截止（$27.38\ \mathrm{s}$），并用 `format_budget_table(res.budget)` 打印完整守恒残差。

{{< nb-cell case="05-conservation-and-fields" cell="c1" >}}

## 2. 绘制穿平面时空云图

以时间为横轴、有限体积单元编号（下为阳极、上为阴极）为纵轴，绘制温度、冰饱和度与膜含水量的二维时空演化图。

{{< nb-cell case="05-conservation-and-fields" cell="c2" >}}

### 读图要点与关键结论

1. **严格的数值守恒背书**：五相水相对残差 `2.464e-12`、总能量残差 `4.511e-12`、电荷守恒 `5.122e-12`，气体组分均低于 `3e-9`，确保结果无数值质量/能量漂移。
2. **结冰高度局域化（图 b）**：固体冰几乎完全集中在阴极催化层（CCL）单元并在靠近 CCL/MPL 界面处率先逼近堵塞，阳极侧全程无冰。
3. **跨膜含水量梯度（图 c）**：受电渗拖拽（阳极 $\to$ 阴极）与阴极产水共同作用，阳极侧离聚物逐渐失水、阴极侧富水，形成清晰的穿平面 $\lambda$ 梯度。
4. **穿平面温差极小（图 a）**：MEA 厚度仅数百微米，导热极快，因此同一时刻穿平面温差远小于整体约 $+2.3\ \mathrm{K}$ 的随时间自升温。

### 动手尝试

- 用同样的 `pcolormesh` 绘制 `res.fields["c_o2_all"]`（氧气浓度）或 `res.fields["s_l_all"]`（过冷液态水），观察氧气如何在 $s_i \to 0.93$ 处迅速耗尽；
- 尝试放宽 `SolverOptions(reltol=1e-4)`，对比 `res.budget` 残差放大倍数，体会守恒审计对数值误差的敏感度。
