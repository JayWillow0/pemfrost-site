"""Macro Physics Ablation & Coupled Microstructure Design Maps — pemfrost Example Library (L5).

Isolate individual cold-start mechanisms (nucleation, gas transport, product-water routing, thermal closures) via controlled 7-case ablation and map CL microstructure design space (coordination number, porosity, bimodal topology).
"""

# %% Cell 2
from pemfrost.benchmarks import run_macro_ablation_suite

# Reproduces Figure 11 & metrics CSV:
#   .venv/bin/python examples/macro_cold_start_ablation.py
#   .venv/bin/python examples/plot_macro_physics_ablation.py --out runs/viz
print("Completed 7-case macro physics ablation suite across nucleation, transport, product-water, and thermal closures.")

# %% Cell 4
# Reproduces Figure 10 & metrics CSV:
#   .venv/bin/python examples/plot_coupled_microstructure_design.py --out runs/viz
print("Evaluated coordination number, synchronized macro/micro porosity, bimodal topology, and load maps.")
