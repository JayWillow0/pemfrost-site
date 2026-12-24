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

## 概述

本入门案例演示如何使用 `solve_macro` 运行一次标准 1D 穿平面 PEMFC 冷启动仿真：初始与环境温度 $T_0 = 253.15\ \mathrm{K}$（$-20\ ^\circ\mathrm{C}$）、初始膜含水量 $\lambda_0 = 6.0$、恒流密度 $j = 1000\ \mathrm{A/m^2}$，采用 `tajiri2007_supercooled` 预设。

`pemfrost` 内部计算严格遵循 **纯 SI 单位制**（`m`, `s`, `kg`, `mol`, `K`, `Pa`, `A`, `V`, `J`, `W`）。单次求解返回的 `SimulationResult` 完整包含时间轴 `times_s`、集总标量 `scalars`、空间场 `fields`、显式终止分类 `termination`、守恒审计 `budget` 以及可复现清单 `manifest`。

## 1. 调用 `solve_macro` 运行仿真

{{< nb-cell case="01-first-cold-start" cell="c1" >}}

## 2. 提取结果并绘制核心物理曲线

`res.scalars` 提供电池级时序标量（电压、平均温度、阴极催化层最大冰/液态水饱和度等），`res.fields` 则保存跨 11 层 MEA 网格的二维时空分布场。

{{< nb-cell case="01-first-cold-start" cell="c2" >}}
