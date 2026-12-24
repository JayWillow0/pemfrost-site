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

## 概述

`pemfrost.benchmarks` 内置了 **Huo et al. (2019)**（*Applied Energy*）与 **Tajiri et al. (2007)**（*J. Power Sources*）的数字化参考曲线（明确标注为数字化数据及读数不确定度）。直接预测预设严格保持文献原始参数，标定预设单独命名并公开记录所有拟合自由度。

## 1. 运行基准对标套件与 RMSE 定量指标表

{{< nb-cell case="08-literature-benchmarks" cell="c1" >}}
