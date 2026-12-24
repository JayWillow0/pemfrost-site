---
title: Conservation Auditing & Spatiotemporal MEA Field Visualization
linkTitle: 05 · Conservation & Fields
description: Audit discrete water, energy, charge, and gas-species conservation residuals
  and plot 2D through-plane spatiotemporal maps of temperature, ice saturation, and
  membrane water content.
weight: 50
math: true
params:
  level: L2
  level_label: L2 · Custom Physics
  extra: pemfrost[macro,viz]
  runtime: ~2 s
  thumbnail: fig_spatiotemporal_fields.webp
  mode: execute
---

{{< nb-meta case="05-conservation-and-fields" >}}

## Overview

In `pemfrost`, conservation is verified on every macro run rather than assumed. This example demonstrates how to inspect `res.budget` residuals quantitatively and visualize 2D through-plane space-time fields (`T_all`, `s_i_all`, `lam_all`) across all 21 finite-volume cells of the 11-layer MEA stack.

## 1. Run Simulation & Audit Conservation Budgets

{{< nb-cell case="05-conservation-and-fields" cell="c1" >}}

## 2. Plot Through-Plane Spatiotemporal Profiles (x vs t)

{{< nb-cell case="05-conservation-and-fields" cell="c2" >}}
