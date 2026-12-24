---
title: Quick Start
weight: 20
---

Get productive in three short workflows: **microscale pore-network sweep** (base install), **1D MEA cold start** (`macro` extra), and **online two-way multiscale coupling** (`all` extra).

## 1. 3D Pore-Network Sweep (Base Install, ~1 s)

```python
from pemfrost.diagnostics import audit_network
from pemfrost.micro import build_cl_mpl_composite, run_mode_a_sweep

net = build_cl_mpl_composite(n_pores_cl=1200, n_pores_mpl=1800, seed=42)
print("network audit ok:", audit_network(net).ok)

# Quasi-static chain at -10 °C: invasion -> freezing -> O2 transport -> Pt activity
sweep = run_mode_a_sweep(net, sat_levels=(0.0, 0.1, 0.2, 0.3), temperature_k=263.15)
for p in sweep.points:
    print(
        f"ice={p.ice_saturation_cl:.3f}  D_eff/D0={p.relative_diffusivity_z:.4f}"
        f"  Pt_active={p.active_pt_ratio:.3f}"
    )
```

## 2. 1D MEA Cold Start (`macro` Extra, ~2 s)

```python
from pemfrost.diagnostics import format_budget_table
from pemfrost.macro import solve_macro

res = solve_macro(
    "tajiri2007_supercooled",
    t_end_s=30.0,
    overrides={"macro.t_init": 253.15, "macro.t_ambient": 253.15, "macro.lambda_init": 6.0},
)
term = res.termination
print(f"{term.status} ({term.classification}) at t = {term.time_s:.2f} s")
print(format_budget_table(res.budget))
```

{{< callout type="info" >}}
**Reading IDAS stderr messages**: SUNDIALS IDAS may print internal step-control diagnostics such as `Newton/Linesearch algorithm failed to converge` to stderr while adapting step sizes. Always read the authoritative stop outcome from `res.termination.classification` (`physical`, `domain_guard`, or `numerical`).
{{< /callout >}}

## 3. Online Two-Way Multiscale Coupling

```bash
.venv/bin/python examples/online_coupled_cold_start.py
```

For full Jupyter-style walkthroughs with real printed tables and generated plots, proceed to the [Example Library]({{< relref "/examples" >}}).
