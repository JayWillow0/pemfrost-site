"""Custom Pore-Size Distributions & Gibbs–Thomson Freezing Suppression — pemfrost Example Library (L3).

Construct 3D catalyst-layer pore networks across all four PoreSizeDistribution kinds (bimodal, truncated Gaussian, log-normal, empirical MIP/FIB-SEM) and quantify how pore-size heterogeneity and Gibbs–Thomson freezing-point depression govern quasi-static freezing, O₂ transport, and Pt deactivation.
"""

# %% Cell 2
import numpy as np
import matplotlib.pyplot as plt
from pemfrost.diagnostics import audit_network
from pemfrost.micro import (
    MicroLayerSpec,
    PoreSizeDistribution,
    WettabilitySpec,
    generate_network,
)
from pemfrost.physics.phase_change import freeze_temperature_gibbs_thomson

T_SIM_K = 271.65  # -1.5 °C: Gibbs-Thomson critical radius r_crit ~ 21.7 nm at theta = 125 deg

# Synthetic experimental MIP / FIB-SEM radius dataset [m] for kind='empirical'
rng_exp = np.random.default_rng(7)
mip_samples_m = np.clip(
    np.concatenate([
        rng_exp.normal(6.5e-9, 1.5e-9, size=120),   # 30% intra-agglomerate micropores
        rng_exp.normal(18.0e-9, 3.5e-9, size=200),  # 50% intermediate mesopores
        rng_exp.normal(38.0e-9, 7.0e-9, size=80),   # 20% secondary macropores
    ]),
    2.5e-9,
    70.0e-9,
)

psd_specs = {
    "bimodal": (
        "Bimodal (Agglomerate)",
        "#0B5CAB",
        PoreSizeDistribution(
            kind="bimodal",
            primary_fraction=0.45,
            primary_mean_m=6.0e-9,
            primary_std_m=1.8e-9,
            secondary_mean_m=38.0e-9,
            secondary_std_m=10.0e-9,
            r_min_m=2.5e-9,
            r_max_m=90.0e-9,
        ),
    ),
    "truncated_gaussian": (
        "Truncated Gaussian (Fine)",
        "#0F766E",
        PoreSizeDistribution(
            kind="truncated_gaussian",
            mean_m=18.0e-9,
            std_m=4.5e-9,
            r_min_m=5.0e-9,
            r_max_m=50.0e-9,
        ),
    ),
    "lognormal": (
        "Log-Normal (Skewed)",
        "#D97706",
        PoreSizeDistribution(
            kind="lognormal",
            mean_m=22.0e-9,
            std_m=10.0e-9,
            r_min_m=3.0e-9,
            r_max_m=80.0e-9,
        ),
    ),
    "empirical": (
        "Empirical (MIP / FIB-SEM)",
        "#7C3AED",
        PoreSizeDistribution(
            kind="empirical",
            empirical_samples_m=tuple(float(v) for v in mip_samples_m),
        ),
    ),
}

wettability = WettabilitySpec(kind="normal", mean_deg=125.0, std_deg=8.0, min_deg=95.0, max_deg=150.0)
networks = {}

print(f"{'Distribution':26s} | {'Audit':5s} | {'Porosity':8s} | {'r10/r50/r90 [nm]':18s} | {'GT Unfrozen (N% / V%)':22s}")
print("-" * 90)
for key, (label, _, psd) in psd_specs.items():
    layer = MicroLayerSpec(
        name="CL",
        thickness_m=1.0e-5,
        target_porosity=0.35,
        n_pores=900,
        pore_dist=psd,
        wettability=wettability,
        mean_coordination=6.0,
        is_catalyst_layer=True,
    )
    net = generate_network([layer], lx_m=1.5e-5, ly_m=1.5e-5, seed=42)
    audit = audit_network(net)
    networks[key] = net

    r_nm = net.pore_radius * 1e9
    r10, r50, r90 = np.percentile(r_nm, [10, 50, 90])
    tf_k = np.asarray(freeze_temperature_gibbs_thomson(net.pore_radius, net.pore_props["contact_angle_rad"]))
    unfrozen_mask = T_SIM_K >= tf_k
    unfrozen_n_pct = 100.0 * float(np.mean(unfrozen_mask))
    unfrozen_v_pct = 100.0 * float(np.sum(net.pore_volume[unfrozen_mask]) / np.sum(net.pore_volume))
    print(
        f"{label:26s} | {str(audit.ok):5s} | {net.porosity:8.4f} | "
        f"{r10:5.1f}/{r50:5.1f}/{r90:5.1f} | {unfrozen_n_pct:6.1f}% / {unfrozen_v_pct:5.1f}%"
    )

# Plot pore-radius distributions and cumulative pore-volume fractions
from matplotlib.ticker import NullFormatter, ScalarFormatter

r_crit_nm = float(
    2.0 * 273.15 * 0.0317 * abs(np.cos(np.radians(125.0)))
    / (917.0 * 333500.0 * (273.15 - T_SIM_K)) * 1e9
)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 3.8), dpi=160)
bins = np.geomspace(2.5, 90.0, 32)

for key, (label, color, _) in psd_specs.items():
    net = networks[key]
    r_nm = net.pore_radius * 1e9
    ax1.hist(r_nm, bins=bins, density=True, histtype="step", lw=2.0, color=color, label=label)
    order = np.argsort(r_nm)
    cum_vol = np.cumsum(net.pore_volume[order]) / np.sum(net.pore_volume)
    ax2.plot(r_nm[order], cum_vol, lw=2.0, color=color, label=label)

for ax in (ax1, ax2):
    ax.axvline(r_crit_nm, color="#DC2626", ls="--", lw=1.3, label=f"GT cutoff $r_\\mathrm{{crit}} \\approx {r_crit_nm:.1f}$ nm (-1.5 °C)")
    ax.set_xscale("log")
    ax.set_xticks([3, 5, 10, 20, 30, 50, 80])
    ax.xaxis.set_major_formatter(ScalarFormatter())
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("Pore radius $r_p$ [nm] (log scale)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(alpha=0.25, lw=0.6)

ax1.set_ylim(0.0, 0.135)
ax1.set_ylabel("Number probability density [nm⁻¹]")
ax1.set_title("a  Pore-Radius Distributions (Count)", loc="left", fontweight="bold")

ax2.set_ylabel("Cumulative pore-volume fraction [-]")
ax2.set_title("b  Cumulative Pore-Volume CDF", loc="left", fontweight="bold")
ax2.legend(frameon=False, fontsize=7.6, loc="upper left")

fig.tight_layout()
plt.show()

# %% Cell 4
from pemfrost.micro import run_mode_a_sweep

SAT_LEVELS = (0.0, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.85)
sweeps_base = {}
sweeps_gt = {}

for key, net in networks.items():
    sweeps_base[key] = run_mode_a_sweep(
        net,
        sat_levels=SAT_LEVELS,
        temperature_k=T_SIM_K,
        use_gibbs_thomson=False,
        compute_in_plane=False,
        save_snapshots=False,
    )
    sweeps_gt[key] = run_mode_a_sweep(
        net,
        sat_levels=SAT_LEVELS,
        temperature_k=T_SIM_K,
        use_gibbs_thomson=True,
        compute_in_plane=False,
        save_snapshots=False,
    )

idx_ref = SAT_LEVELS.index(0.70)
print(
    f"{'Distribution':26s} | {'Dry D/D0':8s} | "
    f"{'s_i@0.7 (Off->GT)':17s} | {'s_l@0.7 (GT)':12s} | "
    f"{'Pt@0.7 (Off->GT)':16s} | {'Max Mass Res':12s}"
)
print("-" * 108)
for key, (label, _, _) in psd_specs.items():
    pb0 = sweeps_base[key].points[0]
    pb = sweeps_base[key].points[idx_ref]
    pg = sweeps_gt[key].points[idx_ref]
    max_res = max(
        max(pt.freeze_mass_rel_residual for pt in sweeps_base[key].points),
        max(pt.freeze_mass_rel_residual for pt in sweeps_gt[key].points),
    )
    print(
        f"{label:26s} | {pb0.relative_diffusivity_z:8.4f} | "
        f"{pb.ice_saturation_cl:6.3f} -> {pg.ice_saturation_cl:6.3f} | "
        f"{pg.liquid_saturation_global:12.3f} | "
        f"{pb.active_pt_ratio:6.3f} -> {pg.active_pt_ratio:6.3f} | "
        f"{max_res:12.2e}"
    )

# %% Cell 6
fig, axes = plt.subplots(2, 2, figsize=(11.2, 7.6), dpi=160)
ax_d, ax_ice, ax_pt, ax_bar = axes.ravel()

s0 = np.array(SAT_LEVELS)
for key, (label, color, _) in psd_specs.items():
    pts_b = sweeps_base[key].points
    pts_g = sweeps_gt[key].points

    d_b = [pt.relative_diffusivity_z for pt in pts_b]
    d_g = [pt.relative_diffusivity_z for pt in pts_g]
    si_b = [pt.ice_saturation_cl for pt in pts_b]
    si_g = [pt.ice_saturation_cl for pt in pts_g]
    pt_b = [pt.active_pt_ratio for pt in pts_b]
    pt_g = [pt.active_pt_ratio for pt in pts_g]

    ax_d.plot(s0, d_b, color=color, lw=2.0, marker="o", ms=3.5, label=f"{label}")
    ax_d.plot(s0, d_g, color=color, lw=1.6, ls="--", marker="^", ms=3.0)

    ax_ice.plot(s0, si_b, color=color, lw=2.0, marker="o", ms=3.5, label=label)
    ax_ice.plot(s0, si_g, color=color, lw=1.6, ls="--", marker="^", ms=3.0)

    ax_pt.plot(s0, pt_b, color=color, lw=2.0, marker="o", ms=3.5, label=label)
    ax_pt.plot(s0, pt_g, color=color, lw=1.6, ls="--", marker="^", ms=3.0)

ax_d.set_xlabel("Nominal pre-freeze saturation $s_0$ [-]")
ax_d.set_ylabel("Effective $\\mathrm{O_2}$ diffusivity $D_{\\mathrm{eff},z}/D_0$ [-]")
ax_d.set_title("a  $\\mathrm{O_2}$ Diffusivity (Solid: Off · Dashed: GT On)", loc="left", fontweight="bold")
ax_d.legend(frameon=False, fontsize=7.6, loc="upper right")

ax_ice.plot([0, 0.85], [0, 0.85], color="#94A3B8", ls=":", lw=1.2, label="$s_i = s_0$ (no expansion)")
ax_ice.set_xlabel("Nominal pre-freeze saturation $s_0$ [-]")
ax_ice.set_ylabel("Actual CL ice saturation $s_i$ [-]")
ax_ice.set_title("b  Actual Ice Fraction: 8.7% Expansion vs GT", loc="left", fontweight="bold")
ax_ice.legend(frameon=False, fontsize=7.5, loc="upper left")

ax_pt.set_xlabel("Nominal pre-freeze saturation $s_0$ [-]")
ax_pt.set_ylabel("Active Pt site ratio [-]")
ax_pt.set_title("c  Active Pt Ratio (Solid: Off · Dashed: GT On)", loc="left", fontweight="bold")

# Panel d: Frozen ice vs unfrozen supercooled liquid at s0 = 0.70 (Off vs GT On)
keys = list(psd_specs.keys())
short_names = ["Bimodal", "Gauss\n(Fine)", "Log-Normal", "Empirical\n(MIP)"]
x = np.arange(len(keys))
w = 0.34

for offset, sweeps_dict, tag, hatch in ((-w / 2, sweeps_base, "Off", ""), (w / 2, sweeps_gt, "GT", "//")):
    ice_vals = np.array([sweeps_dict[k].points[idx_ref].ice_saturation_cl for k in keys])
    liq_vals = np.array([sweeps_dict[k].points[idx_ref].liquid_saturation_global for k in keys])
    ax_bar.bar(
        x + offset, ice_vals, width=w, color="#2563EB", hatch=hatch, edgecolor="white",
        label="Frozen ice $s_i$" if tag == "Off" else None,
    )
    ax_bar.bar(
        x + offset, liq_vals, width=w, bottom=ice_vals, color="#06B6D4", hatch=hatch, edgecolor="white",
        label="Unfrozen supercooled $s_l$" if tag == "Off" else None,
    )

ax_bar.axhline(0.70, color="#64748B", ls=":", lw=1.1, label="Nominal $s_0 = 0.70$")
ax_bar.set_xticks(x)
ax_bar.set_xticklabels([f"{n}\n(Off | GT)" for n in short_names], fontsize=8.3)
ax_bar.set_ylabel("Pore-volume saturation at $s_0 = 0.70$ [-]")
ax_bar.set_ylim(0.0, 1.00)
ax_bar.set_title("d  Ice vs Unfrozen Liquid at $s_0 = 0.70$ (Hatched = GT)", loc="left", fontweight="bold")
ax_bar.legend(frameon=False, fontsize=7.5, loc="upper right")

for ax in axes.ravel():
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(alpha=0.25, lw=0.6)

fig.tight_layout()
plt.show()
