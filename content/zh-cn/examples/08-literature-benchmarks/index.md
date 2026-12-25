---
title: 文献实验基准对比：Huo (2019) 与 Tajiri (2007)
linkTitle: 08 · 文献基准对比
description: 将直接预测预设与显式记录自由度的标定预设同数字化 Huo (2019) 及 Tajiri (2007) 冷启动曲线进行定量对标并输出 RMSE
  指标表。
weight: 80
math: true
params:
  level: L4
  level_label: L4 · 耦合与基准验证
  extra: pemfrost[macro,viz]
  runtime: ~21 s
  thumbnail: fig06_huo_tajiri.webp
  mode: cached_artifact
---

{{< nb-meta case="08-literature-benchmarks" >}}

## 概述与物理动机

对冷启动仿真器进行文献对标，必须清晰拆解**物理本构误差**、**边界条件假设**与**电化学参数标定**三类影响。PEMFC 冷启动领域最经典的两组基准实验/模型数据为：
- **Tajiri et al. (2007)**（Fig. 9）：$-20\ ^\circ\mathrm{C}$ 下严格控制初始膜含水量（如 $\lambda_0 = 3.4$）的恒流等温冷启动实验；
- **Huo et al. (2019)**（Fig. 4a / 5a）：覆盖 $-10\ ^\circ\mathrm{C}$ 与 $-20\ ^\circ\mathrm{C}$ 的代表性冷启动基准曲线。

本算例在统一框架下并排对比**未标定直接预测（`huo2019`）**与**透明标定预设（`tajiri2007_minus20c_calibrated`）**，并定量考察阴极水蒸气边界条件（封闭端 `dead-end`、对流 `Robin`、干气吹扫 `Dirichlet RH=0%`）及渗流 ECSA 衰减模型对电压误差与停机时间的影响。

### 指标表核心列释义

| 列名 | 物理含义 |
|---|---|
| `status` / `stop_time_s` | 停机触发机制（孔隙堵塞 `pore_blockage`、电压截止 `voltage_cutoff` 或完跑）及运行时间 [s] |
| `bias_vs_huo_mv` / `rmse_vs_huo_mv` | 相对 Huo (2019) 数字化曲线的平均电压偏差与均方根误差 [mV] |
| `bias_vs_tajiri_mv` / `rmse_vs_tajiri_mv` | 相对 Tajiri (2007) 实验曲线的平均电压偏差与均方根误差 [mV] |
| `water_rel_residual` / `energy_rel_residual` | 全程水与能量全局守恒相对残差（全部达到 $10^{-13}\text{–}10^{-11}$ 量级） |

## 1. 基准算例组、定量 RMSE 表与电压对比主图

展示 `default_huo_tajiri_cases()` 生成的基准对比表与文献曲线叠加图（图 06）。

{{< nb-cell case="08-literature-benchmarks" cell="c1" >}}

### 读表读图要点与关键结论

1. **直接预测 vs 透明标定**：未标定的 `huo2019` 直接预测已能准确捕捉停机时间（`82.46 s` 对比 `82.99 s`），电压整体偏高约 `+75.95 mV`（源于默认 ORR 交换电流密度差异）；采用透明标定并启用渗流 ECSA 衰减（`calibrated_percolation_ecsa`）后，相对 Huo 曲线的 RMSE 降至 **`16.06 mV`**（偏差 `+8.86 mV`），并在 `78.72 s` 复现真实电压骤降。
2. **水蒸气边界条件决定冷启动寿命**：在相同标定参数下，将 GDL 外边界从零逸出 `dead-end`（`82.99 s` 堵塞）改为对流 `Robin`（`99.66 s`）或干气 `Dirichlet RH=0%`（超过 `120 s` 仍未停机，最大冰饱和度 `0.897`），寿命差异超过 45%——因此做实验对标时务必核实实验台吹扫与流道湿度边界。
3. **渗流型 ECSA 衰减捕捉末期电压悬崖**：启用渗流 ECSA 后电压在 $s_i = 0.8744$ 即陡降至 `0.30 V`，更贴合真实实验的末期断崖特征；而仅依赖几何孔隙堵塞时，电压在 `0.60 V` 附近平直运行直至 $s_i = 0.974$ 才停机。

### 延伸学习

- 想了解如何用 **三维微观孔隙网络** 取代经验 Bruggeman 与 ECSA 关联式并接入宏观求解器？请继续阅读 **案例 09（离线与在线跨尺度桥接）**。
