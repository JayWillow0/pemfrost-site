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

## 概述

`pemfrost` 严格区分 **直接预测预设（direct prediction）**（保留文献原始物理参数）与 **标定预设（calibrated）**（显式记录拟合自由度与来源）。所有预设均为不可变对象，传入 `overrides` 仅会生成经过边界校验的新配置，并把完整配置哈希写入 `RunManifest`。

## 1. 查看已注册预设并运行同条件对比

{{< nb-cell case="02-presets-and-manifest" cell="c1" >}}

## 2. 轨迹对比与 `RunManifest` 可复现信息

可以看到 `res.manifest.model_protocol` 自动区分了不同物理协议（例如 `macro-v1` 与带过冷触发和 Robin 边界的 `macro-v1-sc`），避免跨协议结果被无标注地混画在同一张图中。

{{< nb-cell case="02-presets-and-manifest" cell="c2" >}}
