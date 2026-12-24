---
title: 快速开始
weight: 20
---

通过下面 3 段最短代码，快速上手 **三维孔隙网络扫描**（基础安装）、**1D MEA 宏观冷启动**（`macro` 扩展）以及 **在线双向跨尺度耦合**（`all` 扩展）。

## 1. 3D 孔隙网络准静态扫描（基础安装，约 1 s）

```python
from pemfrost.diagnostics import audit_network
from pemfrost.micro import build_cl_mpl_composite, run_mode_a_sweep

net = build_cl_mpl_composite(n_pores_cl=1200, n_pores_mpl=1800, seed=42)
print("network audit ok:", audit_network(net).ok)

# -10 °C 准静态链路：毛细侵入 -> 结冰膨胀 -> O2 传质 -> Pt 活性位点失活
sweep = run_mode_a_sweep(net, sat_levels=(0.0, 0.1, 0.2, 0.3), temperature_k=263.15)
for p in sweep.points:
    print(
        f"ice={p.ice_saturation_cl:.3f}  D_eff/D0={p.relative_diffusivity_z:.4f}"
        f"  Pt_active={p.active_pt_ratio:.3f}"
    )
```

## 2. 1D MEA 冷启动仿真（`macro` 扩展，约 2 s）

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
**关于 IDAS 标准错误输出**：SUNDIALS IDAS 在自适应变步长时可能向 stderr 打印 `Newton/Linesearch algorithm failed to converge` 等数值步控诊断信息。请始终以 `res.termination.classification`（`physical`、`domain_guard` 或 `numerical`）作为权威终止判定。
{{< /callout >}}

## 3. 在线双向跨尺度耦合

```bash
.venv/bin/python examples/online_coupled_cold_start.py
```

如需循序渐进的 Jupyter Notebook 风格案例（含自定义扩散系数方程、求解器调参、结果绘图与全部 13 张科研主图），请前往 [案例库]({{< relref "/examples" >}})。
