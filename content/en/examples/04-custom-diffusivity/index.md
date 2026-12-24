---
title: 'Custom Constitutive Equations: 4-Form Diffusivity & Linting'
linkTitle: 04 · Custom Diffusivity
description: Replace gas and ionomer diffusivity laws using all four ParameterSet
  input forms (scalar, @register_correlation, inline ops callable, Tabulated1D/2D),
  run lint_model smoothness checks, and inject a custom equation into solve_macro.
weight: 40
math: true
params:
  level: L2
  level_label: L2 · Custom Physics
  extra: pemfrost[macro,viz]
  runtime: ~3 s
  thumbnail: fig_custom_diffusivity.webp
  mode: execute
---

{{< nb-meta case="04-custom-diffusivity" >}}

## Overview

Every open constitutive entry in `pemfrost` accepts **four uniform input forms** via `ParameterSet`:

1. **Constant scalar** (`float`), validated against canonical SI bounds.
2. **Named registered correlation** (`str`), including user functions registered via `@register_correlation`.
3. **Inline Python callable** written with `pemfrost.core.ops` so it runs transparently on both **NumPy** arrays and **CasADi** symbolic graphs (automatic differentiation).
4. **Tabulated curve** (`Tabulated1D` PCHIP / `Tabulated2D` bicubic).

## 1. Define & Evaluate All Four Forms of O₂ Diffusivity (T, P)

{{< nb-cell case="04-custom-diffusivity" cell="c1" >}}

## 2. Pre-Integration Smoothness Linting & Live DAE Injection

Before passing custom closures to SUNDIALS IDAS, run `lint_model(...)` to catch $C^0$ jumps (such as the literal piecewise ionomer diffusivity at $\lambda = 2$), non-monotonic capillary curves, or conservation violations. Then pass the custom diffusivity directly into `solve_macro`.

{{< nb-cell case="04-custom-diffusivity" cell="c2" >}}
