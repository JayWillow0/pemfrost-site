---
title: Presets, Overrides & RunManifest Provenance
linkTitle: 02 · Presets & RunManifest
description: Inspect direct-prediction vs calibrated presets, override operating parameters
  cleanly without mutating presets, compare trajectories, and audit SHA-256 RunManifest
  provenance.
weight: 20
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/02-presets-and-manifest/notebook.ipynb
params:
  level: L1
  level_label: L1 · Quickstart
  extra: pemfrost[macro,viz]
  runtime: ~4 s
  thumbnail: fig_preset_comparison.webp
  mode: execute
---

{{< nb-meta case="02-presets-and-manifest" >}}

## Overview & Physical Motivation

Cold-start literature models differ significantly in how they treat phase change (instantaneous freezing vs supercooled liquid), vapor boundary conditions, and empirical fitting. Mixing uncalibrated physics baselines with calibrated fits silently undermines scientific comparisons.

`pemfrost` enforces **provenance transparency** through two mechanisms:
1. **Explicit `calibration_status`**: Every preset is explicitly tagged as either `direct_prediction` (literature parameters without post-hoc tuning) or `calibrated` (transparently listing every tuned degree of freedom).
2. **Immutable `RunManifest`**: Every `SimulationResult` records `pemfrost_version`, `model_protocol`, `calibration_status`, and a deterministic SHA-256 `config_hash` covering all effective parameters and closures.

### Presets Compared in This Case

| Preset | `model_protocol` | `calibration_status` | Core Physical Treatment |
|---|---|---|---|
| `standard` | `macro-v1` | `direct_prediction` | Baseline 1D MEA DAE with direct ice formation |
| `huo2019` | `macro-v1-huo2019` | `direct_prediction` | Huo et al. (2019) $C^2$-regularized cold-start closure set |
| `tajiri2007_supercooled` | `macro-v1-sc` | `direct_prediction` | Includes supercooled liquid water intermediate phase and smooth nucleation gate |

## 1. Enumerate Presets and Run Direct-Prediction Comparison

First, we inspect all registered macro/micro presets via `list_presets()`, then run the three `direct_prediction` presets under identical $-20\ ^\circ\mathrm{C}$ initial conditions (`lambda_init = 6.0`, $t_{\mathrm{end}} = 25\ \mathrm{s}$) and print their protocol IDs and `config_hash` digests.

{{< nb-cell case="02-presets-and-manifest" cell="c1" >}}

## 2. Compare Voltage & Ice Trajectories and Inspect `RunManifest`

We plot the resulting voltage and peak CCL ice curves labeled with their `model_protocol` identifiers, and print the structured `RunManifest` provenance fields for `tajiri2007_supercooled`.

{{< nb-cell case="02-presets-and-manifest" cell="c2" >}}

### Reading the Output & Key Takeaways

1. **Same Operating Condition, Distinct Physical Closures**: Even under identical temperature ($-20\ ^\circ\mathrm{C}$) and membrane hydration ($\lambda_0 = 6.0$), `standard`, `huo2019`, and `tajiri2007_supercooled` produce distinct voltage levels and ice-growth rates because they implement different phase-change kinetics and transport correlations—highlighting why `model_protocol` must always be reported alongside curves.
2. **Reproducibility via `config_hash`**: Each preset produces a unique deterministic hash (`327a42691583`, `2b84b8a1d321`, `f92363f41fd6...`). Any single override change alters the hash, allowing automated audit of simulation archives.
3. **Clear Boundary Between Direct & Calibrated Sets**: Notice in `list_presets()` that calibrated sets carry explicit `_calibrated` suffixes (`huo2019_calibrated`, `tajiri2007_minus20c_calibrated`) so they are never confused with uncalibrated baselines.

### Try Modifying

- Add `"tajiri2007_minus20c_calibrated"` to `names` and inspect `preset.calibration_status` and `preset.calibrated_dofs` to see which parameters were tuned.
- Change one override (e.g., `macro.lambda_init` to `5.9`) and verify that `res.manifest.config_hash` updates immediately.
