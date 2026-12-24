"""Load Protocols, SolverOptions & Custom Events — pemfrost Example Library (L1).

Configure ConstantCurrent and PiecewiseProfile load ramps, tune SUNDIALS IDAS tolerances via SolverOptions, attach a non-terminal EventSpec monitor, and audit conservation budgets.
"""

# %% Cell 2
from pemfrost.diagnostics import format_budget_table
from pemfrost.macro import (
    ConstantCurrent,
    EventSpec,
    PiecewiseProfile,
    SolverOptions,
    default_events,
    solve_macro,
)

overrides = {"macro.t_init": 253.15, "macro.t_ambient": 253.15, "macro.lambda_init": 6.0}
solver_opts = SolverOptions(reltol=1.0e-8, abstol=1.0e-10, dt_initial_s=0.5, dt_max_s=1.0)

events = [
    *default_events(voltage_cutoff_v=0.30, pore_blockage_sat=0.98),
    EventSpec(
        name="voltage_drop_watch",
        classification="physical",
        description="Non-terminal monitor triggered if cell voltage drops below 0.65 V.",
        indicator=lambda d: float(d["voltage_v"] - 0.65),
        terminal=False,
    ),
]

res_const = solve_macro(
    "tajiri2007_supercooled",
    protocol=ConstantCurrent(current_density_a_per_m2=1000.0),
    t_end_s=15.0,
    overrides=overrides,
    solver_options=solver_opts,
    events=events,
)

res_ramp = solve_macro(
    "tajiri2007_supercooled",
    protocol=PiecewiseProfile(times_s=(0.0, 4.0, 15.0), values=(400.0, 1200.0, 1200.0), mode="current"),
    t_end_s=15.0,
    overrides=overrides,
    solver_options=solver_opts,
    events=events,
)

for name, r in (("ConstantCurrent (1000 A/m^2)", res_const), ("PiecewiseProfile (400->1200)", res_ramp)):
    print(f"=== {name} ===")
    print(f"  Stop: {r.termination.status} ({r.termination.classification}) at t = {r.termination.time_s:.2f} s")
    print(format_budget_table(r.budget))

# %% Cell 4
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.2), dpi=160)

for label, r, col, ls in (
    ("Constant 1000 A/m²", res_const, "#0B5CAB", "-"),
    ("Ramp 400→1200 A/m²", res_ramp, "#0F766E", "--"),
):
    axes[0].plot(r.times_s, r.scalars["current_a_per_m2"], color=col, ls=ls, lw=2.0, label=label)
    axes[1].plot(r.times_s, r.scalars["voltage_v"], color=col, ls=ls, lw=2.0, label=label)
    axes[2].plot(r.times_s, r.scalars["mean_temp_k"] - 273.15, color=col, ls=ls, lw=2.0, label=label)

axes[0].set_ylabel("Current density [A/m²]")
axes[0].set_title("a  Applied Load Protocol", loc="left", fontweight="bold")
axes[0].legend(frameon=False, fontsize=8)

axes[1].set_ylabel("Cell voltage [V]")
axes[1].set_title("b  Cell Voltage", loc="left", fontweight="bold")

axes[2].set_ylabel("Mean MEA temperature [°C]")
axes[2].set_title("c  Self-Heating Trajectory", loc="left", fontweight="bold")

for ax in axes:
    ax.set_xlabel("Time [s]")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(alpha=0.25, lw=0.6)

fig.tight_layout()
plt.show()
