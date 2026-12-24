"""First 1D MEA Cold-Start Simulation — pemfrost Example Library (L1).

Run a sub-zero (-20 °C) galvanostatic cold start with solve_macro, inspect termination classification and scalars, and plot cell voltage, temperature, and cathode CL ice evolution.
"""

# %% Cell 2
import numpy as np
from pemfrost.macro import solve_macro

res = solve_macro(
    "tajiri2007_supercooled",
    t_end_s=30.0,
    overrides={
        "macro.t_init": 253.15,
        "macro.t_ambient": 253.15,
        "macro.lambda_init": 6.0,
    },
)

term = res.termination
v = res.scalars["voltage_v"]
print(f"Protocol       : {res.manifest.model_protocol}")
print(f"Termination    : {term.status} ({term.classification}) at t = {term.time_s:.2f} s")
print(f"Saved steps    : {len(res.times_s)}  (wall time: {res.wall_time_s:.2f} s)")
print(f"Cell voltage   : {v[0]:.4f} V -> {v[-1]:.4f} V")
print(f"Peak CCL ice   : {float(np.max(res.scalars['max_ccl_ice'])):.4f}")
print(f"Mean temp rise : {res.scalars['mean_temp_k'][-1] - res.scalars['mean_temp_k'][0]:+.2f} K")

# %% Cell 4
import matplotlib.pyplot as plt

t = res.times_s
fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.2), dpi=160)

axes[0].plot(t, res.scalars["voltage_v"], color="#0B5CAB", lw=2.0)
axes[0].axhline(0.30, color="#94A3B8", ls="--", lw=1.0, label="Cutoff 0.30 V")
axes[0].set_xlabel("Time [s]")
axes[0].set_ylabel("Cell voltage [V]")
axes[0].set_title("a  Cell Voltage", loc="left", fontweight="bold")
axes[0].legend(frameon=False, fontsize=8)

axes[1].plot(t, res.scalars["mean_temp_k"] - 273.15, color="#D97706", lw=2.0, label="Mean MEA")
axes[1].plot(t, res.scalars["min_cl_temp_k"] - 273.15, color="#0F766E", lw=1.6, ls="--", label="Min CL")
axes[1].set_xlabel("Time [s]")
axes[1].set_ylabel("Temperature [°C]")
axes[1].set_title("b  Thermal Response", loc="left", fontweight="bold")
axes[1].legend(frameon=False, fontsize=8)

axes[2].plot(t, res.scalars["max_ccl_ice"], color="#2563EB", lw=2.0, label="Ice $s_i$")
axes[2].plot(t, res.scalars["max_ccl_liquid"], color="#06B6D4", lw=1.8, ls="--", label="Supercooled $s_l$")
axes[2].set_xlabel("Time [s]")
axes[2].set_ylabel("Peak CCL saturation [-]")
axes[2].set_title("c  Cathode CL Water Phases", loc="left", fontweight="bold")
axes[2].legend(frameon=False, fontsize=8)

for ax in axes:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(alpha=0.25, lw=0.6)

fig.tight_layout()
plt.show()
