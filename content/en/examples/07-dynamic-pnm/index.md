---
title: Transient Dynamic Pore-Network Cold Start
linkTitle: 07 · Dynamic PNM Evolution
description: Simulate pore-resolved transient water production, supercooled capillary
  transport, Gibbs–Thomson freezing, and coupled O₂ reaction–diffusion using run_dynamic_pnm.
weight: 70
math: true
params:
  level: L3
  level_label: L3 · Microscale PNM
  extra: pemfrost[viz]
  runtime: ~4 s
  thumbnail: fig04_dynamic_evolution.webp
  mode: cached_artifact
---

{{< nb-meta case="07-dynamic-pnm" >}}

## Overview

Unlike quasi-static invasion, `run_dynamic_pnm` evolves **per-pore ionomer, vapor, supercooled-liquid, and ice inventories in time** using the exact same `pemfrost.physics` closures shared with the macro model (Gibbs–Thomson freezing-point depression, dual Murphy–Koop $p_{\mathrm{sat}}$, Vogel–Fulcher–Tammann supercooled viscosity, Hagen–Poiseuille capillary flow, and implicit Bosanquet vapor diffusion).

## 1. Run `run_dynamic_pnm` & Render 3D Evolution Snapshots

{{< nb-cell case="07-dynamic-pnm" cell="c1" >}}
