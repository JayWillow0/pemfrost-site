---
title: 瞬态动态孔隙网络冷启动演化
linkTitle: 07 · 瞬态动态孔隙网络
description: 使用 run_dynamic_pnm 模拟孔隙尺度瞬态生成水、过冷毛细流动、Gibbs–Thomson 结冰成核与耦合 O₂ 反应-扩散演化。
weight: 70
math: true
params:
  level: L3
  level_label: L3 · 微观孔隙网络
  extra: pemfrost[viz]
  runtime: ~4 s
  thumbnail: fig04_dynamic_evolution.webp
  mode: cached_artifact
---

{{< nb-meta case="07-dynamic-pnm" >}}

## 概述

区别于准静态扫描，`run_dynamic_pnm` 在每个孔隙上沿时间积分**离聚物水、水蒸气、过冷液态水与冰四相存量**，并直接复用与宏观模型共享的 `pemfrost.physics` 本构库（Gibbs–Thomson 冰点降低、双 Murphy–Koop 饱和蒸气压、VFT 过冷黏度、Hagen–Poiseuille 毛细流动以及隐式 Bosanquet 蒸汽扩散）。

## 1. 运行瞬态动态孔隙网络并输出演化图与机理曲线

{{< nb-cell case="07-dynamic-pnm" cell="c1" >}}
