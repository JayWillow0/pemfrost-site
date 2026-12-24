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

## 概述

在 `pemfrost` 中，守恒校验是每次宏观仿真的默认内建步骤而非事后补充。本案例展示如何检查 `res.budget` 各类相对守恒残差，并将 11 层 MEA（21 个有限体积单元）上的温度、冰饱和度与膜含水量绘制成二维时空演化云图。

## 1. 运行仿真并打印守恒残差表

{{< nb-cell case="05-conservation-and-fields" cell="c1" >}}

## 2. 绘制穿平面时空演化云图（x–t）

{{< nb-cell case="05-conservation-and-fields" cell="c2" >}}
