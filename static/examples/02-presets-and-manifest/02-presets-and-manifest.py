"""Presets, Overrides & RunManifest Provenance — pemfrost Example Library (L1).

Inspect direct-prediction vs calibrated presets, override operating parameters cleanly without mutating presets, compare trajectories, and audit SHA-256 RunManifest provenance.
"""

# %% Cell 2
import pemfrost.micro  # noqa: F401  # registers micro presets
from pemfrost.presets import list_presets, load_preset
from pemfrost.macro import solve_macro

print("Registered presets:", list_presets())

overrides = {"macro.t_init": 253.15, "macro.t_ambient": 253.15, "macro.lambda_init": 6.0}
names = ["standard", "huo2019", "tajiri2007_supercooled"]
runs = {}

for name in names:
    preset = load_preset(name)
    res = solve_macro(name, t_end_s=25.0, overrides=overrides)
    runs[name] = res
    print(
        f"{name:24s} | protocol={res.manifest.model_protocol:12s} | "
        f"status={preset.calibration_status:17s} | "
        f"stop={res.termination.status} ({res.termination.time_s:.2f} s) | "
        f"config_hash={res.manifest.config_hash[:12]}"
    )

# %% Cell 4
import matplotlib.pyplot as plt

colors = {
    "standard": "#475569",
    "huo2019": "#0F766E",
    "tajiri2007_supercooled": "#0B5CAB",
}

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.4), dpi=160)
for name, res in runs.items():
    label = f"{name} [{res.manifest.model_protocol}]"
    ax1.plot(res.times_s, res.scalars["voltage_v"], lw=2.0, color=colors[name], label=label)
    ax2.plot(res.times_s, res.scalars["max_ccl_ice"], lw=2.0, color=colors[name], label=label)

ax1.set_xlabel("Time [s]")
ax1.set_ylabel("Cell voltage [V]")
ax1.set_title("a  Voltage Comparison (-20 °C)", loc="left", fontweight="bold")
ax1.legend(frameon=False, fontsize=8)

ax2.set_xlabel("Time [s]")
ax2.set_ylabel("Peak CCL ice saturation [-]")
ax2.set_title("b  Cathode CL Ice Accumulation", loc="left", fontweight="bold")

for ax in (ax1, ax2):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(alpha=0.25, lw=0.6)

fig.tight_layout()
plt.show()

m = runs["tajiri2007_supercooled"].manifest
print("Manifest summary:")
print(f"  pemfrost_version   : {m.pemfrost_version}")
print(f"  model_protocol     : {m.model_protocol}")
print(f"  calibration_status : {m.calibration_status}")
print(f"  config_hash        : {m.config_hash[:24]}...")
