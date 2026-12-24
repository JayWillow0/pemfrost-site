---
title: Architecture & Physics
weight: 30
math: true
---

`pemfrost` is engineered for **academic transparency, numerical rigor, and extensibility** across scales. Every constitutive law is inspectable, citable, and replaceable without modifying solver internals.

## Package Boundary Graph

```text
core  <-  physics  <-  presets
  ^          ^
  |          +-------------------+
  |                              |
macro (core, physics)      micro (core, physics)
  ^                              ^
  +--------- bridge -------------+     diagnostics / benchmarks / viz
```

- `pemfrost.core` depends only on the Python standard library, NumPy, and SciPy.
- `pemfrost.physics` closures are **pointwise and topology-free**—they know nothing about meshes, networks, cells, or pores.
- `pemfrost.macro` and `pemfrost.micro` **never import each other**; only `pemfrost.bridge` imports both.

## Core Design Principles

1. **Pure SI Internally**: All calculations use `m`, `s`, `kg`, `mol`, `K`, `Pa`, `A`, `V`, `J`, `W`. Unit conversion happens strictly and explicitly at I/O or plotting boundaries.
2. **Write Physics Once (`pemfrost.core.ops`)**: Every constitutive law uses `ops.exp`, `ops.power`, `ops.where`, `ops.smooth_step`, and `ops.smooth_donor` so the exact same function evaluates on NumPy arrays and differentiates symbolically through CasADi AD.
3. **Four-Form Extensible `ParameterSet`**: Any open constitutive key accepts (1) a scalar constant, (2) a registered correlation name (`@register_correlation`), (3) an inline `ops`-based Python callable, or (4) a monotone `Tabulated1D` (PCHIP) / `Tabulated2D` (bicubic) lookup curve.
4. **Conservation Audited by Default**: Every macro simulation audits five-phase water mass, gas species ($\mathrm{H_2}$, $\mathrm{O_2}$, $\mathrm{N_2}$), charge, and total enthalpy residuals; micro dynamic runs audit global water and $\mathrm{O_2}$ mass balance.
5. **No Silent Clipping or Fallbacks**: Inventories and saturations are never clipped after a step. Failures raise typed exceptions (`PemfrostError` hierarchy), and every termination is classified explicitly as `physical`, `domain_guard`, or `numerical`.
6. **$C^1$/$C^2$ Smoothness in the DAE**: Default closures are smoothly regularized for Newton/IDAS convergence; literal discontinuous paper formulas are preserved as opt-in presets and flagged by `lint_model`.
7. **Reproducible Provenance (`RunManifest`)**: Every result records package version, `model_protocol`, resolved parameter sources, configuration and source SHA-256 hashes, and dependency versions.

## Scope & Known Limits

- The macro model is **1D through-plane** (no 2D/3D channel CFD or full-stack thermal manifolds).
- Direct-prediction presets keep published literature parameters intact and do not artificially fit reference curves; calibrated presets are separately named with documented degrees of freedom.
- A single run does not prove spatial convergence (`res.convergence == "not_established_by_single_run"`). Use `run_grid_convergence_study()` for mesh-independence verification.
