"""Conservation Auditing & Spatiotemporal MEA Field Visualization — pemfrost Example Library (L2).

Audit discrete water, energy, charge, and gas-species conservation residuals and plot 2D through-plane spatiotemporal maps of temperature, ice saturation, and membrane water content.
"""

# %% Cell 2
import numpy as np
from pemfrost.diagnostics import format_budget_table
from pemfrost.macro import LayerStack, solve_macro

res = solve_macro(
    "tajiri2007_supercooled",
    t_end_s=28.0,
    overrides={"macro.t_init": 253.15, "macro.t_ambient": 253.15, "macro.lambda_init": 6.0},
)

print(f"Termination : {res.termination.status} ({res.termination.classification}) at t = {res.termination.time_s:.2f} s")
print(f"Water rel. residual  : {res.budget.water_rel_residual:.3e}")
print(f"Energy rel. residual : {res.budget.energy_rel_residual:.3e}")
print(format_budget_table(res.budget))

# %% Cell 4
import matplotlib.pyplot as plt

t = res.times_s
n_cells = res.fields["T_all"].shape[1]
cell_idx = np.arange(n_cells)

fig, axes = plt.subplots(1, 3, figsize=(11.0, 3.3), dpi=160)

im0 = axes[0].pcolormesh(t, cell_idx, (res.fields["T_all"] - 273.15).T, shading="auto", cmap="cividis")
fig.colorbar(im0, ax=axes[0], label="T [°C]")
axes[0].set_title("a  Through-Plane Temperature", loc="left", fontweight="bold")

im1 = axes[1].pcolormesh(t, cell_idx, res.fields["s_i_all"].T, shading="auto", cmap="Blues")
fig.colorbar(im1, ax=axes[1], label="$s_i$ [-]")
axes[1].set_title("b  Ice Saturation $s_i(x,t)$", loc="left", fontweight="bold")

im2 = axes[2].pcolormesh(t, cell_idx, res.fields["lam_all"].T, shading="auto", cmap="viridis")
fig.colorbar(im2, ax=axes[2], label="$\lambda$ [-]")
axes[2].set_title("c  Ionomer Water $\lambda(x,t)$", loc="left", fontweight="bold")

for ax in axes:
    ax.set_xlabel("Time [s]")
    ax.set_ylabel("MEA cell index (Anode → Cathode)")

fig.tight_layout()
plt.show()
