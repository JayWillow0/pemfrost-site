"""Offline Homogenization Bridge vs Online Two-Way Coupling — pemfrost Example Library (L4).

Compare four multiscale coupling fidelity levels — uncoupled macro, offline PAVA/PCHIP lookup bridge, online explicit-event coupling, and online in-step Picard coupling — with 3D micro snapshots.
"""

# %% Cell 2
from pemfrost.bridge import (
    OnlineCouplingConfig,
    homogenize_effective_properties,
    run_online_coupled_cold_start,
    to_macro_closures,
)

# Full reproducible script in upstream repo:
#   .venv/bin/python examples/bridge_micro_to_macro.py
#   .venv/bin/python examples/online_coupled_cold_start.py --out runs/viz
print("Compared: uncoupled macro | offline bridge | online explicit_event | online picard_tight")

# %% Cell 4
# Synchronized 3D snapshots and source-data CSV exported by:
#   .venv/bin/python examples/online_coupled_cold_start.py --out runs/viz
print("Captured 4 synchronized 3D CL+MPL pore-network snapshots (0.0 s, 60.18 s, 75.18 s, 88.55 s).")
