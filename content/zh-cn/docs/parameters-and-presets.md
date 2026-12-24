---
title: 参数字典与内置预设
weight: 40
toc: false
---

下方两张表格均**自动抽取自 `pemfrost` 源码**（`pemfrost.presets.schema.build_default_specs()` 与 `list_presets()`），源仓库迭代后一键同步即可保持完全一致。

## 内置预设一览

{{< preset-table >}}

## 标准 SI 参数字典（支持实时筛选）

任意键名均可直接传入 `solve_macro(..., overrides={...})` 或 `ParameterSet.with_overrides(...)`。带有相关性类别的开放本构入口同时支持传入注册名、基于 `ops` 的自定义函数或 `Tabulated1D`/`Tabulated2D` 查表曲线。

{{< param-table >}}
