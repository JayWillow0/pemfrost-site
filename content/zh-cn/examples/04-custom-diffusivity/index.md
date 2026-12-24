---
title: 自定义物理方程：四形态扩散系数与光滑性审查
linkTitle: 04 · 自定义扩散系数
description: 使用 ParameterSet 四种统一形态（常数、@register_correlation 注册模型、ops 匿名函数、Tabulated1D/2D
  查表）替换气体与离聚物扩散系数，执行 lint_model 光滑性检查并接入 DAE 求解。
weight: 40
math: true
params:
  level: L2
  level_label: L2 · 自定义本构
  extra: pemfrost[macro,viz]
  runtime: ~3 s
  thumbnail: fig_custom_diffusivity.webp
  mode: execute
---

{{< nb-meta case="04-custom-diffusivity" >}}

## 概述

`pemfrost` 最核心的可扩展设计在于：所有开放物理本构入口都通过 `ParameterSet` 统一接受 **四种输入形态**：

1. **标量常数**（`float`，自动受 SI 物理边界约束）；
2. **注册模型名称**（`str`，支持内置名称与通过 `@register_correlation` 注册的用户函数）；
3. **基于 `pemfrost.core.ops` 的内联 Python 函数**（写一次即可同时支持 NumPy 数值数组与 CasADi 自动微分符号图）；
4. **查表插值曲线**（`Tabulated1D` 单调 PCHIP 与 `Tabulated2D` 双三次插值）。

## 1. 四形态定义与评估氧气扩散系数 D_O₂(T, P)

{{< nb-cell case="04-custom-diffusivity" cell="c1" >}}

## 2. 积分前光滑性审查 `lint_model` 与接入 DAE 求解

在把自定义方程送入 SUNDIALS IDAS 之前，应先运行 `lint_model` 检测 $C^0$ 跳跃（如文献原始分段离聚物扩散系数在 $\lambda = 2$ 处的跳变）、毛细曲线单调性与相变守恒性；随后直接将自定义扩散系数注入 `solve_macro` 参与耦合求解。

{{< nb-cell case="04-custom-diffusivity" cell="c2" >}}
