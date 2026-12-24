"""Custom Constitutive Equations: 4-Form Diffusivity & Linting — pemfrost Example Library (L2).

Replace gas and ionomer diffusivity laws using all four ParameterSet input forms (scalar, @register_correlation, inline ops callable, Tabulated1D/2D), run lint_model smoothness checks, and inject a custom equation into solve_macro.
"""

# %% Cell 2
import numpy as np
import pemfrost.physics  # noqa: F401
from pemfrost.core import ParameterSet, Tabulated1D, Tabulated2D, ops, register_correlation
from pemfrost.diagnostics import lint_model
from pemfrost.presets import build_default_specs, load_preset


@register_correlation("gas.diffusivity.o2", "custom_chapman_enskog")
def o2_diffusivity_custom(temperature_k, pressure_pa, params=None):
    """Custom O2 binary diffusivity [m^2/s] written with pemfrost.core.ops."""
    return 2.652e-5 * ops.power(temperature_k / 353.15, 1.75) * (101325.0 / pressure_pa)


base = ParameterSet(build_default_specs())
t_k, p_pa = 263.15, 101325.0

# 1) Scalar constant
p_const = base.with_overrides({"gas.diffusivity.o2": 2.0e-5})

# 2) Registered models (built-in power_law, fuller, and user custom_chapman_enskog)
p_fuller = base.with_overrides({"gas.diffusivity.o2": "fuller"})
p_reg = base.with_overrides({"gas.diffusivity.o2": "custom_chapman_enskog"})

# 3) Inline ops-based callable
def inline_o2(temperature_k, pressure_pa, params=None):
    return 2.50e-5 * ops.power(temperature_k / 353.15, 1.60) * (101325.0 / pressure_pa)

p_call = base.with_overrides({"gas.diffusivity.o2": inline_o2})

# 4) Tabulated2D (bicubic) & Tabulated1D (PCHIP)
t_grid = np.linspace(243.15, 353.15, 8)
p_grid = np.linspace(1.0e5, 3.0e5, 4)
tt, pp = np.meshgrid(t_grid, p_grid, indexing="ij")
d_surf = 2.652e-5 * np.power(tt / 353.15, 1.50) * (101325.0 / pp)
tab2d = Tabulated2D(t_grid, p_grid, d_surf, interp="bicubic", name="d_o2_custom_table")
p_tab = base.with_overrides({"gas.diffusivity.o2": tab2d})

print(f"O2 diffusivity at T = {t_k} K, P = {p_pa:.0f} Pa:")
print(f"  1. Constant scalar        : {float(p_const.evaluate('gas.diffusivity.o2', t_k, p_pa)):.6e} m^2/s")
print(f"  2a. Built-in 'power_law'  : {float(base.evaluate('gas.diffusivity.o2', t_k, p_pa)):.6e} m^2/s")
print(f"  2b. Built-in 'fuller'     : {float(p_fuller.evaluate('gas.diffusivity.o2', t_k, p_pa)):.6e} m^2/s")
print(f"  2c. @register_correlation : {float(p_reg.evaluate('gas.diffusivity.o2', t_k, p_pa)):.6e} m^2/s")
print(f"  3. Inline ops callable    : {float(p_call.evaluate('gas.diffusivity.o2', t_k, p_pa)):.6e} m^2/s")
print(f"  4. Tabulated2D (bicubic)  : {float(p_tab.evaluate('gas.diffusivity.o2', t_k, p_pa)):.6e} m^2/s")

# %% Cell 4
import matplotlib.pyplot as plt
from pemfrost.macro import solve_macro

for label, target in (
    ("custom_registered", p_reg),
    ("huo2019 (C2 smooth)", load_preset("huo2019")),
    ("huo2019_literal", load_preset("huo2019_literal")),
):
    rep = lint_model(target)
    print(f"lint({label:20s}) -> ok={rep.ok}, is_smooth={rep.is_smooth}, warnings={len(rep.warnings)}")

# Inject our custom registered O2 diffusivity directly into a live 1D cold-start solve
res_base = solve_macro("tajiri2007_supercooled", t_end_s=15.0, overrides={"macro.t_init": 253.15, "macro.t_ambient": 253.15})
res_custom = solve_macro(
    "tajiri2007_supercooled",
    t_end_s=15.0,
    overrides={
        "macro.t_init": 253.15,
        "macro.t_ambient": 253.15,
        "gas.diffusivity.o2": "custom_chapman_enskog",
    },
)
print(f"Final voltage (default power_law)       : {res_base.scalars['voltage_v'][-1]:.4f} V")
print(f"Final voltage (custom_chapman_enskog)   : {res_custom.scalars['voltage_v'][-1]:.4f} V")

# Plot constitutive law comparison & ionomer smoothness contrast
T_arr = np.linspace(243.15, 353.15, 100)
lam_arr = np.linspace(0.5, 10.0, 200)
huo_sm = load_preset("huo2019").params
huo_lit = load_preset("huo2019_literal").params

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 3.4), dpi=160)
ax1.plot(T_arr - 273.15, base.evaluate("gas.diffusivity.o2", T_arr, 101325.0) * 1e5, lw=2.0, color="#0B5CAB", label="power_law (n=1.5)")
ax1.plot(T_arr - 273.15, p_fuller.evaluate("gas.diffusivity.o2", T_arr, 101325.0) * 1e5, lw=2.0, color="#0F766E", ls="--", label="fuller")
ax1.plot(T_arr - 273.15, p_reg.evaluate("gas.diffusivity.o2", T_arr, 101325.0) * 1e5, lw=2.0, color="#D97706", ls="-.", label="custom_chapman_enskog (n=1.75)")
ax1.set_xlabel("Temperature [°C]")
ax1.set_ylabel("$D_{\mathrm{O_2}}$ [$10^{-5}\ \mathrm{m^2/s}$]")
ax1.set_title("a  Custom vs Built-in $D_{\mathrm{O_2}}(T)$", loc="left", fontweight="bold")
ax1.legend(frameon=False, fontsize=8)

d_sm = np.array([float(huo_sm.evaluate("ionomer.diffusivity", lv, 263.15, huo_sm)) for lv in lam_arr])
d_lit = np.array([float(huo_lit.evaluate("ionomer.diffusivity", lv, 263.15, huo_lit)) for lv in lam_arr])
ax2.semilogy(lam_arr, d_sm, lw=2.0, color="#0B5CAB", label="huo2019 (C² smooth)")
ax2.semilogy(lam_arr, d_lit, lw=1.6, color="#DC2626", ls="--", label="huo2019_literal (discontinuous)")
ax2.set_xlabel("Membrane water content $\lambda$ [-]")
ax2.set_ylabel("$D_m(\lambda, 263.15\ \mathrm{K})$ [$\mathrm{m^2/s}$]")
ax2.set_title("b  Smooth vs Literal Ionomer Diffusivity", loc="left", fontweight="bold")
ax2.legend(frameon=False, fontsize=8)

for ax in (ax1, ax2):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(alpha=0.25, lw=0.6)

fig.tight_layout()
plt.show()
