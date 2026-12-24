"""Coupling Time-Step Convergence & Offline-vs-Online Divergence — pemfrost Example Library (L4).

Quantify coupling-interval convergence and wall-time trade-offs (explicit vs Picard) and identify exact physical regimes where offline homogenized lookup tables diverge from live online coupling.
"""

# %% Cell 2
# Reproduces Figure 12 & metrics CSV:
#   .venv/bin/python examples/plot_coupling_convergence.py --out runs/viz
print("Evaluated coupling intervals dt_c across explicit_event and picard_tight modes.")

# %% Cell 4
# Reproduces Figure 13 & metrics CSV:
#   .venv/bin/python examples/plot_offline_vs_online_divergence.py --out runs/viz
print("Quantified offline-bridge vs online-Picard divergence across cold-start regimes.")
