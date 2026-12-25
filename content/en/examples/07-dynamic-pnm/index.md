---
title: Transient Dynamic Pore-Network Cold Start
linkTitle: 07 · Dynamic PNM Evolution
description: Simulate pore-resolved transient water production, supercooled capillary
  transport, Gibbs–Thomson freezing, and coupled O₂ reaction–diffusion using run_dynamic_pnm.
weight: 70
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/07-dynamic-pnm/notebook.ipynb
params:
  level: L3
  level_label: L3 · Microscale PNM
  extra: pemfrost[viz]
  runtime: ~4 s
  thumbnail: fig04_dynamic_evolution.webp
  mode: cached_artifact
---

{{< nb-meta case="07-dynamic-pnm" >}}

## Overview & Physical Motivation

Quasi-static PNM sweeps (Case 06) prescribe water saturation externally without tracking time. During an actual cold start, however, water is **generated locally inside active CL pores by ORR** proportional to the local $\mathrm{O_2}$ concentration, absorbed into the ionomer film ($\lambda$), condensed into supercooled liquid ($s_l$), and frozen once a **nucleation threshold** triggers—while $8.7\%$ ice expansion continuously reshapes the $\mathrm{O_2}$ pathways for subsequent time steps.

`run_dynamic_pnm` closes this full pore-level transient feedback loop with audited global water mass conservation.

### Key API & Configuration Parameters

| Parameter (`DynamicPNMConfig`) | Role | Typical Setting |
|---|---|---|
| `temperature_k` | Isothermal or time-varying $T(t)$ [K] | `263.15` ($-10\ ^\circ\mathrm{C}$) or callable `lambda t: ...` |
| `t_end_s` / `dt_s` | Integration horizon and outer time step [s] | `80.0` / `0.5` |
| `nucleation_mode` | Freezing trigger law | `"smooth_gate"`, `"supercooling_trigger"`, or `"cnt_*"` (classical nucleation theory) |
| `psat_mode` | Sub-zero vapor saturation pressure correlation | `"murphy_koop"` (dual liquid/ice $p_{\mathrm{sat}}$) or `"huo2019"` |
| `reaction_mode` | Local electrochemical boundary condition | `"kinetics"` (fixed overpotential) or `"galvanostatic"` (fixed current density) |

## 1. Run Dynamic CL+MPL Pore-Network Cold Start

We initialize the 3,000-pore CL+MPL network at $-10\ ^\circ\mathrm{C}$ with `nucleation_mode="supercooling_trigger"` and `psat_mode="murphy_koop"`, integrate over $80\ \mathrm{s}$, and render synchronized 3D evolution snapshots (Figure 04) alongside transient inventory and conservation trajectories (Figure 05).

{{< nb-cell case="07-dynamic-pnm" cell="c1" >}}

### Reading the Figures & Key Takeaways

1. **Three-Stage Transient Evolution (Figures 04–05)**:
   - *Stage 1 (Ionomer absorption & vapor buildup)*: Early ORR product water hydrates the initially dry ionomer ($\lambda$ rises from `4.0`), delaying free-pore condensation.
   - *Stage 2 (Supercooled accumulation & nucleation trigger)*: Once local supercooling activates freezing, supercooled liquid converts rapidly into solid ice inside active CL pores near the GDL/MPL oxygen supply front.
   - *Stage 3 (Self-limiting transport starvation)*: Freezing blocks front-row pores, choking $\mathrm{O_2}$ supply deeper into the CL and driving effective diffusivity $D_{\mathrm{eff}}/D_0$ and local reaction rate toward zero.
2. **Spatial Heterogeneity vs Quasi-Static Assumptions**: Unlike uniform capillary invasion, dynamic ORR concentrates ice where $\mathrm{O_2}$ is most abundant—explaining why dynamic freezing paths can diverge from equilibrium capillary curves (revisited in Case 10).
3. **Closed Mass Budget**: `dyn_res.budget` tracks initial water, ORR production, GDL vapor exchange, vented liquid, and final pore inventories simultaneously so every mole of product water is accounted for.

### Try Modifying

- Switch `nucleation_mode="cnt_stochastic"` to explore stochastic heterogeneous ice nucleation across individual pores.
- Pass a linear self-heating ramp `temperature_k=lambda t: 263.15 + 0.12 * t` to test whether thermal recovery melts early ice before shutdown.
