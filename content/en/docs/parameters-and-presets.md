---
title: Parameters & Presets
weight: 40
toc: false
---

Both tables below are **extracted automatically** from the upstream `pemfrost` schema (`pemfrost.presets.schema.build_default_specs()`) and preset registry (`list_presets()`). They stay synchronized with every source update.

## Built-in Presets

{{< preset-table >}}

## Canonical SI Parameter Schema

Use any key below in `solve_macro(..., overrides={...})` or `ParameterSet.with_overrides(...)`. Keys with a correlation category also accept named registered models, inline `ops` callables, or `Tabulated1D`/`Tabulated2D` objects.

{{< param-table >}}
