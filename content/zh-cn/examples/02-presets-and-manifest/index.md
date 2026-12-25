---
title: 内置预设、参数覆写与 RunManifest 溯源
linkTitle: 02 · 预设与可复现清单
description: 对比直接预测预设与标定预设，演示不污染原始预设的参数覆写，比较不同预设的冷启动电压轨线并检查 SHA-256 可复现清单。
weight: 20
math: true
params:
  level: L1
  level_label: L1 · 入门基础
  extra: pemfrost[macro,viz]
  runtime: ~4 s
  thumbnail: fig_preset_comparison.webp
  mode: execute
---

{{< nb-meta case="02-presets-and-manifest" >}}

## 概述与物理动机

不同文献的 PEMFC 冷启动模型在相变路径（直接结冰 vs 过冷液态过渡）、水蒸气边界条件及经验参数标定上存在显著差异。如果把“未经拟合的物理基线”与“拟合过实验数据的标定版本”混为一谈，极易导致模型对比失真。

`pemfrost` 通过两项机制保障**模型溯源透明性**：
1. **显式标定状态（`calibration_status`）**：每套预设严格区分 `direct_prediction`（直接按文献参数预测）与 `calibrated`（公开记录所有标定自由度）；
2. **不可变运行清单（`RunManifest`）**：每次仿真自动附带 `pemfrost_version`、`model_protocol`、`calibration_status` 与覆盖全量参数/本构方程的 SHA-256 `config_hash` 指纹。

### 本案例对比的三套直接预测预设

| 预设名 | `model_protocol` | 标定状态 | 核心物理特征 |
|---|---|---|---|
| `standard` | `macro-v1` | `direct_prediction` | 标准 1D MEA 刚性 DAE 基线（直接结冰路径） |
| `huo2019` | `macro-v1-huo2019` | `direct_prediction` | Huo et al. (2019) 的 $C^2$ 光滑正则化冷启动本构组合 |
| `tajiri2007_supercooled` | `macro-v1-sc` | `direct_prediction` | 包含过冷液态水中间相与光滑形核门控 |

## 1. 列出已注册预设并执行同工况对比

调用 `list_presets()` 查看全部内置宏观与微观预设，随后在完全相同的 $-20\ ^\circ\mathrm{C}$、`lambda_init = 6.0` 条件下运行三套直接预测预设，打印各自的协议号与配置哈希。

{{< nb-cell case="02-presets-and-manifest" cell="c1" >}}

## 2. 对比电压/结冰曲线并读取 `RunManifest`

将三套预设的电池电压与阴极催化层峰值冰饱和度绘制在同一坐标系中（图例强制标注 `model_protocol`），并输出 `tajiri2007_supercooled` 的完整清单摘要。

{{< nb-cell case="02-presets-and-manifest" cell="c2" >}}

### 读图要点与关键结论

1. **相同工况、不同物理闭合**：即便温度与初始含水量完全相同，三套预设给出的电压平台与结冰斜率仍存在明显差异，这正是相变动力学与传输本构不同的直接体现——因此科研作图务必同时标明 `model_protocol`。
2. **可复现的配置指纹**：三套运行分别对应唯一哈希（`327a42691583`、`2b84b8a1d321`、`f92363f41fd6...`），任意单个参数改动都会触发哈希变化，便于大批量算例归档审计。
3. **直接预测与标定版本显式隔离**：从 `list_presets()` 可见，所有标定预设均带明确 `_calibrated` 后缀，避免误把拟合结果当作先验预测。

### 动手尝试

- 在 `names` 中加入 `"tajiri2007_minus20c_calibrated"`，打印 `preset.calibrated_dofs` 查看其透明记录的标定自由度；
- 将 `macro.lambda_init` 微调为 `5.9`，验证 `res.manifest.config_hash` 的敏感性变化。
