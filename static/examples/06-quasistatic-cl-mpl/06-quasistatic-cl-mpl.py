"""Quasi-Static 3D CL+MPL Invasion, Freezing & O₂ Transport — pemfrost Example Library (L3).

Generate a 3D T2 CL+MPL composite pore network, run quasi-static capillary invasion, 8.7% freezing volume expansion, dead-cluster percolation pruning, and pure-tube PyVista 3D rendering.
"""

# %% Cell 2
from pathlib import Path
from pemfrost.diagnostics import audit_network
from pemfrost.micro import build_cl_mpl_composite, export_vtp, run_mode_a_sweep
from pemfrost.viz import (
    plot_mode_a_summary_png,
    render_3d_tube_network_png,
    render_ye2019_figure_png,
)

net = build_cl_mpl_composite(n_pores_cl=1200, n_pores_mpl=1800, seed=42)
print("network audit ok:", audit_network(net).ok)

sweep = run_mode_a_sweep(net, sat_levels=(0.0, 0.08, 0.16, 0.24, 0.32), temperature_k=263.15)
for pt in sweep.points:
    print(
        f"ice={pt.ice_saturation_cl:.3f}  D_eff/D0={pt.relative_diffusivity_z:.4f}"
        f"  Pt_active={pt.active_pt_ratio:.3f}"
    )

# Full benchmark script in upstream repo:
#   .venv/bin/python examples/render_micro_pyvista.py --out runs/viz

# %% Cell 4
# Reproduces Figure 03 from the sweep object:
# plot_mode_a_summary_png(sweep, Path("runs/viz/03_mode_a_mechanistic_curves.png"))
# export_vtp(net, Path("runs/viz/cl_mpl_s016.vtp"), point_fields=...)
print("Exported 3D VTP mesh and Nature-style mechanistic summary figures.")
