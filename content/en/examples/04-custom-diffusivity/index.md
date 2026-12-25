---
title: 'Custom Constitutive Equations: 4-Form Diffusivity & Linting'
linkTitle: 04 · Custom Diffusivity
description: Replace gas and ionomer diffusivity laws using all four ParameterSet
  input forms (scalar, @register_correlation, inline ops callable, Tabulated1D/2D),
  run lint_model smoothness checks, and inject a custom equation into solve_macro.
weight: 40
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/04-custom-diffusivity/notebook.ipynb
params:
  level: L2
  level_label: L2 · Custom Physics
  extra: pemfrost[macro,viz]
  runtime: ~3 s
  thumbnail: fig_custom_diffusivity.webp
  mode: execute
---

{{< nb-meta case="04-custom-diffusivity" >}}

## Overview & Physical Motivation

A core strength of `pemfrost` is that **any physical correlation** (gas diffusivity, ionomer conductivity, water uptake, freezing kinetics) can be replaced without editing solver source code. Because the 1D macro solver uses **CasADi automatic differentiation (AD)** to build exact analytical Jacobians for SUNDIALS IDAS, custom equations must be both **backend-agnostic** (working on NumPy floats/arrays and CasADi symbolic expressions alike) and **smooth** ($C^1/C^2$) to prevent Newton solver stalls.

### Four Supported Override Forms

| Form | Example Input | Best Use Case |
|---|---|---|
| **1. Scalar constant** | `2.0e-5` | Quick sensitivity checks or fixed literature constants |
| **2. Registered string key** | `"fuller"` or `"custom_chapman_enskog"` | Reusable named models registered via `@register_correlation` |
| **3. Inline `ops` callable** | `lambda T, P, params=None: ...` | One-off analytical expressions written with `pemfrost.core.ops` |
| **4. `Tabulated1D` / `Tabulated2D`** | `Tabulated2D(t_grid, p_grid, d_surf, interp="bicubic")` | Experimental datasets or microscale lookup tables with $C^1/C^2$ spline interpolation |

## 1. Define and Evaluate All Four Diffusivity Forms

Using `pemfrost.core.ops` (which dispatches cleanly to NumPy or CasADi), we register a custom Chapman–Enskog-style $\mathrm{O_2}$ diffusivity law (`n = 1.75`) and compare all four override forms at $T = 263.15\ \mathrm{K}$, $P = 101325\ \mathrm{Pa}$.

{{< nb-cell case="04-custom-diffusivity" cell="c1" >}}

## 2. Smoothness Linting (`lint_model`) & Live Macro Injection

Before running a stiff DAE solve, `lint_model` audits every parameter and constitutive closure for smoothness, bounds, and AD compatibility. Here we contrast our smooth custom correlation and `huo2019` ($C^2$ regularized) against `huo2019_literal` (which retains a piecewise discontinuity in ionomer diffusivity $D_m(\lambda)$), and inject `custom_chapman_enskog` directly into `solve_macro`.

{{< nb-cell case="04-custom-diffusivity" cell="c2" >}}

### Reading the Output & Key Takeaways

1. **Zero-Friction Solver Injection**: Passing `"gas.diffusivity.o2": "custom_chapman_enskog"` inside `overrides` immediately replaces the $\mathrm{O_2}$ diffusivity inside the symbolic CasADi DAE graph and passes `lint_model` with `ok=True, is_smooth=True, warnings=0`.
2. **Why `lint_model` Flags `huo2019_literal` (Panel b)**: The literal literature piecewise formula for ionomer water diffusivity $D_m(\lambda)$ has a sharp jump discontinuity near $\lambda \approx 2\text{–}4$ (red dashed curve), which can degrade stiff Newton convergence; `huo2019` applies $C^2$ smooth blending (blue curve) while preserving the underlying physical trend.
3. **Why Both Voltages Are `0.7233 V` at $t = 15\ \mathrm{s}$**: At $t = 15\ \mathrm{s}$ under $-20\ ^\circ\mathrm{C}$, CCL ice saturation is still moderate and $\mathrm{O_2}$ transport is not yet diffusion-limited; the custom diffusivity difference manifests strongly near late-stage pore blockage.

### Try Modifying

- Extend `t_end_s=30.0` in Cell 2 to observe how the lower sub-zero diffusivity of `custom_chapman_enskog` shifts the voltage-cutoff time when $\mathrm{O_2}$ starvation sets in.
- Swap `p_reg` for `tab2d` in `solve_macro(..., overrides={"gas.diffusivity.o2": tab2d})` to test live bicubic spline lookup inside the DAE solver.
