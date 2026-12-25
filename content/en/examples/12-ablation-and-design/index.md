---
title: Macro Physics Ablation & Coupled Microstructure Design Maps
linkTitle: 12 · Ablation & Microstructure Design
description: Isolate individual cold-start mechanisms (nucleation, gas transport,
  product-water routing, thermal closures) via controlled 7-case ablation and map
  CL microstructure design space (coordination number, porosity, bimodal topology).
weight: 120
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/12-ablation-and-design/notebook.ipynb
params:
  level: L5
  level_label: L5 · Verification & Design
  extra: pemfrost[all]
  runtime: sweep
  thumbnail: fig10_microstructure_design.webp
  mode: cached_artifact
---

{{< nb-meta case="12-ablation-and-design" >}}

## Overview & Physical Motivation

Once a multiscale cold-start framework is validated, two high-value engineering questions remain:
1. **Which physical sub-models actually drive cold-start predictions?** A controlled **physics ablation study** toggles one mechanism at a time (Darcy gas venting, Robin vapor boundary, percolation ECSA, dual supercooled $p_{\mathrm{sat}}$, etc.) from a single baseline so you know which physics cannot be simplified away.
2. **How should we engineer the cathode catalyst layer microstructure to extend cold-start survival?** Using online two-way coupling, we sweep **coordination number ($Z$)**, **synchronized macro/micro porosity ($\varepsilon_{\mathrm{CL}}$)**, **bimodal topology**, and **operating current density** to generate quantitative microstructure design maps.

## 1. Controlled 7-Case Macro Physics Ablation

Each row toggles a single physical closure relative to `0_baseline_standard`, reporting stop time, shutdown mode, terminal voltage, peak ice/liquid saturations, and water/energy conservation residuals (Figure 11 and ablation table).

{{< nb-cell case="12-ablation-and-design" cell="c1" >}}

## 2. Online-Coupled Cathode CL Microstructure Design Maps

Using full online micro–macro coupling, we evaluate how topological connectivity ($Z = 4, 6, 8$), catalyst-layer porosity ($\varepsilon_{\mathrm{CL}} = 0.30$ vs $0.40$), bimodal backbone architecture, and load density reshape cold-start survival time (Figure 10 and design metrics table).

{{< nb-cell case="12-ablation-and-design" cell="c2" >}}

### Reading the Output & Key Takeaways

1. **Top Sensitivity Drivers in Macro Physics Ablation (Cell 1 Table & Figure 11)**:
   - **Percolation ECSA (`c_ecsa_percolation`)** produces the largest shift in both mechanism and lifetime: shutdown transitions from `event:pore_blockage` (`28.14 s`, `0.706 V`) to **`event:voltage_cutoff` (`32.90 s`, `0.300 V`)** at lower peak ice (`0.927` vs `0.978`).
   - **Robin vapor boundary (`b_robin_vapor_bc`)** and **dual supercooled $p_{\mathrm{sat}}$ (`d_dual_psat_supercooled`)** shift shutdown timing by `-4.24 s` and `-2.04 s`, respectively, whereas **Darcy pressure venting (`a_darcy_pressure`)** changes timing by only `+0.01 s` under this baseline regime.
   - All 7 ablation variants maintain water and energy residuals at **`10⁻¹⁴ – 10⁻¹²`**, confirming every difference is purely physical.
2. **Quantitative Microstructure Design Levers (Cell 2 Table & Figure 10)**:
   - **Higher Pore Coordination Number ($Z$)**: Increasing $Z$ from `4.0` $\to$ `6.0` $\to$ `8.0` extends mean cold-start survival from **`28.25 ± 2.08 s`** $\to$ **`34.09 ± 0.95 s`** $\to$ **`37.55 ± 0.81 s`** (**$+33\%$ gain**) while cutting realization-to-realization scatter by more than half—because redundant pore connections delay dead-cluster percolation collapse.
   - **Higher Synchronized CL Porosity ($\varepsilon_{\mathrm{CL}}$)**: Increasing CL porosity from `0.30` (dense CL) to `0.40` (baseline backbone) extends voltage-cutoff survival from **`39.24 s`** to **`43.77 s`** (`+11.5%`) by expanding ice storage capacity and secondary gas pathways.
3. **Engineering Synthesis**: Designing freeze-tolerant electrodes requires optimizing **both** total pore storage ($\varepsilon_{\mathrm{CL}}$) and **3D throat connectivity** (high $Z$, continuous agglomerate backbone, and tailored PSD—see **Case 13**).
