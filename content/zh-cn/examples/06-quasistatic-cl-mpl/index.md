---
title: 准静态三维 CL+MPL 孔隙网络侵入、结冰与传质
linkTitle: 06 · 准静态 CL+MPL 孔隙网络
description: 构建三维 T2 CL+MPL 复合孔隙网络，执行准静态毛细侵入、8.7% 结冰膨胀、死团簇渗流剪枝与氧气传质，并输出纯圆柱管三维 PyVista
  渲染图与机理曲线。
weight: 60
math: true
params:
  level: L3
  level_label: L3 · 微观孔隙网络
  extra: pemfrost[viz]
  runtime: ~5 s
  thumbnail: fig01_cl_mpl_cross_section.webp
  mode: cached_artifact
---

{{< nb-meta case="06-quasistatic-cl-mpl" >}}

## 概述

`pemfrost.micro` 将催化层（CL）与微孔层（MPL）建模为**纯 SI 三维 T2 圆柱喉道孔隙网络**。准静态模拟链路（`run_mode_a_sweep`）顺序耦合：

1. **毛细侵入渗流**（Washburn / Purcell 入口压力准则）；
2. **严格质量守恒的 8.7% 结冰体积膨胀** 与分子截断喉道堵塞规则；
3. **死团簇渗流剪枝**，将每个孔隙分类为 `ACCESSIBLE`（可达）、`PLUGGED`（堵塞）与 `INACCESSIBLE`（孤立不可达）；
4. **Bosanquet 与受限构型 O₂ 输运**及三机理 Pt 活性位点失活分解（借鉴 Ye et al. 2019 分类框架）。

## 1. 构建复合孔隙网络并输出三维管网演化图

{{< nb-cell case="06-quasistatic-cl-mpl" cell="c1" >}}

## 2. 准静态有效传质与 Pt 失活机理曲线

借助 `plot_mode_a_summary_png` 可以定量看到：孤立死团簇会在名义冰饱和度远未达到 1.0 时就导致 O₂ 有效扩散与 Pt 活性骤降。

{{< nb-cell case="06-quasistatic-cl-mpl" cell="c2" >}}
