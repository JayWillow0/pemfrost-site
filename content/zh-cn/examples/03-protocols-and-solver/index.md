---
title: 工况协议、求解器参数与自定义事件
linkTitle: 03 · 工况与求解器设置
description: 配置恒流与分段斜坡加载协议，使用 SolverOptions 调整 IDAS 求解器容差与步长，挂载自定义非终止监测事件并输出五相守恒残差表。
weight: 30
math: true
params:
  level: L1
  level_label: L1 · 入门基础
  extra: pemfrost[macro,viz]
  runtime: ~3 s
  thumbnail: fig_protocols_solver.webp
  mode: execute
---

{{< nb-meta case="03-protocols-and-solver" >}}

## 概述

实际冷启动策略常采用阶梯或斜坡加载电流，在结冰堵塞孔隙前先积累焦耳热与反应热。本案例演示 `ConstantCurrent` 与 `PiecewiseProfile` 工况协议、`SolverOptions` 求解器容差与最大步长配置、自定义非终止 `EventSpec` 监测事件，以及 `format_budget_table` 守恒审计。

## 1. 配置求解器、事件与加载协议

{{< nb-cell case="03-protocols-and-solver" cell="c1" >}}

## 2. 对比加载电流、电压与自加热响应

{{< nb-cell case="03-protocols-and-solver" cell="c2" >}}
