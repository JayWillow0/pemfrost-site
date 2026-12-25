---
title: Quasi-Static 3D CL+MPL Invasion, Freezing & O₂ Transport
linkTitle: 06 · Quasi-Static CL+MPL PNM
description: Generate a 3D T2 CL+MPL composite pore network, run quasi-static capillary
  invasion, 8.7% freezing volume expansion, dead-cluster percolation pruning, and
  pure-tube PyVista 3D rendering.
weight: 60
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/06-quasistatic-cl-mpl/notebook.ipynb
params:
  level: L3
  level_label: L3 · Microscale PNM
  extra: pemfrost[viz]
  runtime: ~5 s
  thumbnail: fig01_cl_mpl_cross_section.webp
  mode: cached_artifact
---

{{< nb-meta case="06-quasistatic-cl-mpl" >}}

## Overview & Physical Motivation

Macroscopic continuum models treat porous electrodes via lumped porosity $\varepsilon$ and empirical Bruggeman exponents ($D_{\mathrm{eff}}/D_0 = \varepsilon^{1.5}$). In reality, cold-start failure is governed by **3D pore-scale connectivity**: once ice plugs a few critical throats, entire clusters of otherwise unfilled pores become **isolated dead clusters** inaccessible to $\mathrm{O_2}$, causing effective transport to collapse well before nominal ice saturation reaches $1.0$.

`pemfrost.micro` models the catalyst layer (CL) and microporous layer (MPL) as a **pure-SI 3D T2 cylindrical-throat pore network** (strictly enforcing $r_{\mathrm{throat}} \le \min(r_i, r_j)$). The quasi-static chain (`run_mode_a_sweep`) couples four sequential mechanisms:

1. **Capillary invasion percolation**: Liquid invades pores in order of lowest Washburn / Purcell entry pressure.
2. **Mass-conserving $8.7\%$ freezing volume expansion**: Ice expansion ($\rho_l/\rho_i \approx 1.087$) displaces excess liquid into lowest-entry-pressure neighbors (or vents to the open GDL boundary) with machine-precision mass conservation.
3. **Dead-cluster percolation pruning**: Classifies every pore into three states—`ACCESSIBLE` (connected to the GDL $\mathrm{O_2}$ supply), `PLUGGED` (blocked locally by ice), or `INACCESSIBLE` (dry/partially open pore trapped behind ice walls).
4. **Bosanquet + restricted $\mathrm{O_2}$ conductance & 3-mechanism Pt loss**: Resolves molecular + Knudsen gas diffusion and decomposes Pt active-site loss into ice-film coverage, throat plugging, and dead-cluster isolation (following Ye et al. 2019).

### Key API & Parameters

| Symbol | Role | Key Arguments |
|---|---|---|
| `build_cl_mpl_composite` | Builds a stacked 3D CL + MPL pore network | `n_pores_cl`, `n_pores_mpl`, `cl_porosity`, `mpl_porosity`, `seed` |
| `audit_network` | Verifies geometry, radius hierarchy, and boundary connectivity | `net` |
| `run_mode_a_sweep` | Executes quasi-static invasion $\to$ freezing $\to$ transport sweep | `sat_levels`, `temperature_k`, `ice_growth_rule`, `conductance_model` |
| `export_vtp` / `render_3d_tube_network_png` | Exports ParaView `.vtp` meshes and PyVista 3D tube renders | `net`, `path`, `freezing`, `transport` |

## 1. Build Composite CL+MPL Network & Render 3D Morphology

We generate a 3,000-pore composite CL+MPL network (`1200` CL + `1800` MPL), audit its topology, and sweep across increasing nominal water saturations at $-10\ ^\circ\mathrm{C}$ (`263.15 K`). The benchmark renders both cross-sectional pore-state slices (Figure 01) and pure cylindrical-tube 3D PyVista views (Figure 02).

{{< nb-cell case="06-quasistatic-cl-mpl" cell="c1" >}}

## 2. Mechanistic Transport & Three-Mechanism Pt Deactivation Curves

Beyond 3D morphology, `plot_mode_a_summary_png` distills the pore-network physics into effective transport curves ($D_{\mathrm{eff},z}/D_0$, tortuosity, accessibility breakdown, and three-mechanism Pt deactivation)—which directly serve as the microscopic input to offline multiscale homogenization (Case 09).

{{< nb-cell case="06-quasistatic-cl-mpl" cell="c2" >}}

### Reading the Figures & Key Takeaways

1. **Percolation Collapse Ahead of Complete Filling**: From the printed sweep and Figure 03, dry $D_{\mathrm{eff}}/D_0$ starts at `0.0245`, halves to `0.0127` at $s_i = 0.388$, and collapses by **over $60\times$** to `0.0004` at $s_i = 0.777$—even though $22\%$ of pore space is still nominally open! Standard Bruggeman power laws miss this sharp percolation cutoff.
2. **Three-State Pore Accessibility (Figure 01)**: Cross-section slices reveal that `INACCESSIBLE` (isolated dead-cluster) pores grow rapidly once freezing cuts through-plane backbone throats, starving internal Pt sites of $\mathrm{O_2}$ even where local ice is low.
3. **Why MPL Protects Against Flooding**: Because the MPL is much more hydrophobic ($\theta = 150^\circ$) than the CL ($\theta = 100^\circ$), liquid accumulates predominantly inside the CL before breaking through into the MPL—visualized cleanly in the 3D cylindrical-tube render (Figure 02).

### Next Steps

- Want to **customize pore-size distributions** and inspect **Gibbs–Thomson freezing suppression** live in ~6 s? Continue to **Case 13 (Custom PSD & Freezing Suppression)**.
- Want to replace prescribed saturation steps with **time-resolved ORR water production and phase change**? Continue to **Case 07 (Dynamic PNM)**.
