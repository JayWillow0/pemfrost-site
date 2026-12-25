---
title: Custom Pore-Size Distributions & Gibbs–Thomson Freezing Suppression
linkTitle: 13 · Custom PSD & Freezing Suppression
description: Construct 3D catalyst-layer pore networks across all four PoreSizeDistribution
  kinds (bimodal, truncated Gaussian, log-normal, empirical MIP/FIB-SEM) and quantify
  how pore-size heterogeneity and Gibbs–Thomson freezing-point depression govern quasi-static
  freezing, O₂ transport, and Pt deactivation.
weight: 75
math: true
editURL: https://github.com/JayWillow0/pemfrost-site/blob/main/notebooks/13-custom-psd-pnm/notebook.ipynb
params:
  level: L3
  level_label: L3 · Microscale PNM
  extra: pemfrost[viz]
  runtime: ~6 s
  thumbnail: fig_psd_freezing_comparison.webp
  mode: execute
---

{{< nb-meta case="13-custom-psd-pnm" >}}

## Overview & Physical Motivation

The **pore-size distribution (PSD)** of a PEMFC cathode catalyst layer (CL) governs three coupled cold-start mechanisms: capillary water invasion order, Knudsen-limited $\mathrm{O_2}$ transport, and **Gibbs–Thomson freezing-point depression** in nanometric pores:

$$\Delta T_f(r_p, \theta) = \frac{2\,T_m\,\sigma_{il}\,|\cos\theta|}{\rho_i\,L_{\mathrm{fus}}\,r_p}, \qquad T_f = T_m - \Delta T_f$$

Because $\Delta T_f \propto 1/r_p$, pores smaller than the critical radius $r_{\mathrm{crit}}(T, \theta)$ remain unfrozen (supercooled liquid) at sub-zero temperatures, avoiding both the $8.7\%$ ice volume expansion and solid-ice Pt active-site blockage. At $T = 271.65\ \mathrm{K}$ ($-1.5\ ^\circ\mathrm{C}$) and hydrophobic CL contact angle $\theta \approx 125^\circ$, $r_{\mathrm{crit}} \approx 21.7\ \mathrm{nm}$—straddling the transition between intra-agglomerate micropores and inter-agglomerate mesopores.

This live-executed case performs a strict single-variable comparison at **identical porosity ($\varepsilon = 0.35$), thickness ($10\ \mu\mathrm{m}$), pore count ($N_p = 900$), coordination number ($Z = 6$), wettability ($\theta \sim \mathcal{N}(125^\circ, 8^\circ)$), and seed**, covering all four native `PoreSizeDistribution` kinds both **without** (`Off`) and **with** (`GT On`) Gibbs–Thomson suppression:

| Distribution (`kind`) | Physical Prototype | Radius Specification |
|---|---|---|
| `bimodal` | Commercial Pt/C agglomerate CL | $45\%$ primary micropores ($6\ \mathrm{nm}$) + $55\%$ secondary mesopores ($38\ \mathrm{nm}$), with `agglomerate_backbone` topology |
| `truncated_gaussian` | Uniform fine-mesoporous CL | Narrow single mode ($18 \pm 4.5\ \mathrm{nm}$, straddling $r_{\mathrm{crit}}$) |
| `lognormal` | Heterogeneous wide-spectrum CL | Right-skewed distribution ($22 \pm 10\ \mathrm{nm}$) with fine left tail and large transport trunks |
| `empirical` | Experimental MIP / FIB-SEM import | Direct resampling from discrete measured radii (`empirical_samples_m`: $6.5\ \mathrm{nm}$ / $18\ \mathrm{nm}$ / $38\ \mathrm{nm}$) |

### Key API & Parameters

| Symbol | Role | Key Arguments (SI) |
|---|---|---|
| `PoreSizeDistribution` | Pore-radius generator | `kind`, `mean_m`, `std_m`, `primary_fraction`, `primary_mean_m`, `secondary_mean_m`, `empirical_samples_m` |
| `MicroLayerSpec` | Single-layer geometric & CL property spec | `thickness_m`, `target_porosity`, `n_pores`, `pore_dist`, `wettability`, `mean_coordination`, `bimodal_topology` |
| `generate_network` | Builds a 3D T2 cylindrical-throat `PorousNetwork` | `layers`, `lx_m`, `ly_m`, `seed` |
| `run_mode_a_sweep` | Quasi-static invasion + freezing + O₂ transport sweep | `sat_levels`, `temperature_k`, `use_gibbs_thomson` (`False` vs `True`) |
| `freeze_temperature_gibbs_thomson` | Evaluates local pore freezing point $T_f(r_p, \theta)$ | `r_pore_m`, `theta_rad` |

## 1. Construct Four Custom-PSD Networks & Predict Unfrozen Fractions

We build four 900-pore 3D CL networks sharing identical macroscopic porosity (`0.35`), audit their topological validity via `audit_network`, and compute both the **pore-number** and **pore-volume** fractions protected by Gibbs–Thomson freezing suppression at $-1.5\ ^\circ\mathrm{C}$.

{{< nb-cell case="13-custom-psd-pnm" cell="c1" >}}

## 2. Quasi-Static Freezing Sweep: Baseline vs Gibbs–Thomson Suppression

Next, we run `run_mode_a_sweep` twice on each network at $T = 271.65\ \mathrm{K}$ ($-1.5\ ^\circ\mathrm{C}$):
- **`use_gibbs_thomson=False` (Off)**: All invaded liquid freezes once $T < 273.15\ \mathrm{K}$, experiencing exact mass-conserving $8.7\%$ volume expansion.
- **`use_gibbs_thomson=True` (GT On)**: Only pores with $T < T_f(r_p, \theta)$ freeze; smaller pores retain supercooled liquid ($s_l > 0$), eliminating their expansion displacement and solid-ice Pt coverage penalty.

Here `sat_levels` ($s_0$) represents nominal pre-freeze water saturation, whereas `ice_saturation_cl` ($s_i$) and `liquid_saturation_global` ($s_l$) report the actual post-freeze ice and unfrozen liquid fractions.

{{< nb-cell case="13-custom-psd-pnm" cell="c2" >}}

## 3. Multidimensional Mechanistic Comparison

We plot all four PSDs across both freezing regimes (`Off` = solid, `GT On` = dashed) to contrast transport resistance, phase partitioning, and active-site survival:
- **Panel a**: Through-plane effective $\mathrm{O_2}$ diffusivity $D_{\mathrm{eff},z}/D_0$ (reflecting Knudsen + molecular Bosanquet conductance and percolation backbone topology).
- **Panel b**: Actual post-freeze CL ice saturation $s_i$ versus nominal saturation $s_0$—curves above the dotted $1:1$ diagonal reflect $8.7\%$ expansion; curves well below reflect Gibbs–Thomson unfrozen retention.
- **Panel c**: Active Pt site ratio $a_{\mathrm{Pt}}$ decay under wall-film freezing and dead-cluster percolation pruning.
- **Panel d**: Phase partition (frozen ice $s_i$ vs unfrozen supercooled liquid $s_l$) at $s_0 = 0.70$ comparing `Off` and `GT On` across all four PSDs.

{{< nb-cell case="13-custom-psd-pnm" cell="c3" >}}

### Reading the Results & Key Physical Takeaways

1. **Number fraction vs volume fraction under Gibbs–Thomson ($r^3$ scaling)**: In the `bimodal` agglomerate CL, nearly half of all pores ($48.8\%$) are $6\ \mathrm{nm}$ primary micropores lying below $r_{\mathrm{crit}} \approx 21.7\ \mathrm{nm}$, yet they represent only **$1.3\%$ of total pore volume** ($V \propto r_p^3$). Consequently, Gibbs–Thomson depression changes bulk ice saturation marginally in `bimodal`, whereas in the uniform fine-mesoporous `truncated_gaussian` CL ($18 \pm 4.5\ \mathrm{nm}$) **53.5% of pore volume** is protected—cutting actual ice saturation at $s_0 = 0.70$ nearly in half ($0.726 \to 0.377$, with $s_l = 0.337$ remaining supercooled liquid).
2. **Topology matters as much as porosity**: All four networks share identical porosity ($\varepsilon = 0.35$), yet dry $D_{\mathrm{eff},z}/D_0$ spans more than $6\times$ (`0.0288` for `bimodal` vs `0.0045` for `empirical`). `bimodal` exploits `agglomerate_backbone` spatial clustering to wire $38\ \mathrm{nm}$ secondary pores into continuous through-plane trunks, whereas randomly mixed fine/large pores suffer serial narrow-throat bottlenecks.
3. **Why $D_{\mathrm{eff},z}$ changes modestly under GT while $s_i$ drops sharply**: Under `wall_film`, both frozen ice and unfrozen liquid displace gas volume from pore throats; Gibbs–Thomson suppression primarily prevents the extra $8.7\%$ freezing expansion and relieves solid-ice Pt coverage (`tpb_beta_ice=1.5` vs `tpb_beta_liquid=0.0`), improving active Pt survival (`0.214 -> 0.226` in `truncated_gaussian`).
4. **Conservation verification**: Every network and freezing step enforces exact mass conservation (`Max Mass Res ~ 1e-16`), confirming zero water loss during expansion redistribution.

### Try Modifying

- **Lower the temperature** to `T_SIM_K = 263.15` ($-10\ ^\circ\mathrm{C}$): $r_{\mathrm{crit}}$ shrinks to $\sim 3.3\ \mathrm{nm}$, switching off Gibbs–Thomson protection in the $18\ \mathrm{nm}$ Gaussian network while keeping sub-$3\ \mathrm{nm}$ micropores unfrozen.
- **Swap `bimodal_topology="random_knn"`** on `bimodal` to isolate how much of its $D_{\mathrm{eff},z}$ advantage comes from agglomerate backbone connectivity versus pore size alone.
