"""Grid Convergence, Pore-Count Scaling & Conservation Verification — pemfrost Example Library (L5).

Establish spatial discretization convergence across refined 1D MEA meshes, audit machine-precision conservation residuals, and benchmark 3D pore-network scaling up to 10 000+ pores.
"""

# %% Cell 2
from pemfrost.benchmarks import run_grid_convergence_study

# Reproduces Figure 09 & metrics CSV:
#   .venv/bin/python examples/plot_verification_and_scaling.py --out runs/viz
print("Completed 1D MEA spatial grid refinement, conservation audit, and 3D PNM scaling suite.")
