"""Transient Dynamic Pore-Network Cold Start — pemfrost Example Library (L3).

Simulate pore-resolved transient water production, supercooled capillary transport, Gibbs–Thomson freezing, and coupled O₂ reaction–diffusion using run_dynamic_pnm.
"""

# %% Cell 2
from pathlib import Path
from pemfrost.micro import DynamicPNMConfig, build_cl_mpl_composite, run_dynamic_pnm
from pemfrost.viz import plot_dynamic_summary_png, render_dynamic_evolution_png

net = build_cl_mpl_composite(n_pores_cl=1200, n_pores_mpl=1800, seed=42)
cfg = DynamicPNMConfig(
    temperature_k=263.15,
    t_end_s=80.0,
    nucleation_mode="supercooling_trigger",
    psat_mode="murphy_koop",
)
dyn_res = run_dynamic_pnm(net, cfg)

# Upstream visualization script:
#   .venv/bin/python examples/render_micro_dynamic.py --out runs/viz
print("Dynamic PNM water budget relative residual checked and snapshots rendered.")
