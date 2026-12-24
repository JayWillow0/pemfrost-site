---
title: Presets, Overrides & RunManifest Provenance
linkTitle: 02 · Presets & RunManifest
description: Inspect direct-prediction vs calibrated presets, override operating parameters
  cleanly without mutating presets, compare trajectories, and audit SHA-256 RunManifest
  provenance.
weight: 20
math: true
params:
  level: L1
  level_label: L1 · Quickstart
  extra: pemfrost[macro,viz]
  runtime: ~4 s
  thumbnail: fig_preset_comparison.webp
  mode: execute
---

{{< nb-meta case="02-presets-and-manifest" >}}

## Overview

`pemfrost` separates **direct-prediction literature presets** (preserving published physical parameters) from **calibrated presets** (explicitly recording fitted degrees of freedom). Presets are immutable; calling `solve_macro(..., overrides=...)` creates a validated copy and hashes the exact configuration into `res.manifest`.

## 1. Inspect Available Presets and Run a Comparison

{{< nb-cell case="02-presets-and-manifest" cell="c1" >}}

## 2. Visualize Preset Trajectories and Inspect Provenance

Notice how `res.manifest.model_protocol` explicitly distinguishes `macro-v1` (`standard`, `huo2019`) from `macro-v1-sc` (`tajiri2007_supercooled` with supercooling nucleation and Robin vapor boundaries), preventing unlabeled cross-protocol comparisons.

{{< nb-cell case="02-presets-and-manifest" cell="c2" >}}
