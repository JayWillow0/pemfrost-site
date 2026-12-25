---
title: Grid Convergence, Pore-Count Scaling & Conservation Verification
linkTitle: 11 · Verification & Scaling
description: Establish spatial discretization convergence across refined 1D MEA meshes,
  audit machine-precision conservation residuals, and benchmark 3D pore-network scaling
  up to 10 000+ pores.
weight: 110
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/11-verification-and-scaling/notebook.ipynb
params:
  level: L5
  level_label: L5 · Verification & Design
  extra: pemfrost[all]
  runtime: sweep
  thumbnail: fig09_verification_scaling.webp
  mode: cached_artifact
---

{{< nb-meta case="11-verification-and-scaling" >}}

## Overview & Physical Motivation

Before trusting any scientific simulation for publication or engineering design, three numerical verification checks are mandatory:
1. **1D Spatial Grid Independence**: Ensuring the finite-volume MEA mesh resolves steep cathode CL ice and $\mathrm{O_2}$ gradients without discretization bias.
2. **Representative Elementary Volume (REV) & Pore-Count Scaling**: Determining how many pores ($N_p$) a 3D PNM needs before realization-to-realization scatter becomes small, and how solver runtime scales with $N_p$.
3. **Conservation Residual Stability**: Verifying that water, energy, charge, and gas conservation remain at $10^{-13}\text{–}10^{-9}$ across mesh refinements.

### How to Read the Verification Metrics Table

| Section (`section`) | Meaning of `param`, `val1`, `val2`, `val3` |
|---|---|
| `grid_convergence` | `param` = total 1D MEA cells; `val1` / `val2` = terminal voltage / key scalar metrics; `val3` = water relative conservation residual |
| `rev_agglomerate_backbone` | `param` = pore count $N_p$; `val1` = ensemble mean dry $D_{\mathrm{eff}}/D_0$; `val2` = standard deviation across realizations; `val3` = number of realizations $n$ |

## 1. Run Spatial Mesh Refinement, Conservation Audit & PNM Scaling

We present the complete numerical verification benchmark produced by `run_grid_convergence_study` and the upstream verification suite (Figure 09 and structured metrics table).

{{< nb-cell case="11-verification-and-scaling" cell="c1" >}}

### Reading the Output & Key Takeaways

1. **Graded Mesh Beats Uniform Refinement (Table `grid_convergence` & Figure 09)**:
   - A coarse uniform mesh with only 2 CL cells (`18` total cells) suffers severe discretization error (`val1 = 0.3909`).
   - Refining to 3 uniform CL cells (`21` cells) jumps to `0.7140`, while the **Medium graded mesh (`4 CL cells, grading ratio r=2.5`, `26` total cells)** already reaches **`0.7248`**—within **`0.11%`** of the Fine uniform mesh (`6 CL cells`, `34` total cells, `0.7256`) at significantly lower DAE size!
   - Water conservation residual stays tightly anchored at **`1.7e-13 – 9.1e-13`** across every grid level.
2. **REV Selection & Runtime Scaling (Figure 09)**: At very small pore counts (`N = 250`), dry diffusivity scatter is large (`mean = 0.0230`, `std = 0.00445`, $\sim 19\%$ CV); scaling up to `N = 1000–3000` suppresses stochastic variance while keeping sparse linear solves near-linear in $N_p$—which is why interactive cases use $N_p \approx 900\text{–}1200$ and publication benchmarks use $N_p \ge 3000$ or multi-realization ensembles.

### Next Steps

- With numerical verification established, proceed to **Case 12 (Macro Physics Ablation & Microstructure Design Maps)** to extract engineering design rules for freeze-tolerant electrodes.
