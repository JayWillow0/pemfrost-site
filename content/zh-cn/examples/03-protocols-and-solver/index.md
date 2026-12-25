---
title: 工况协议、求解器参数与自定义事件
linkTitle: 03 · 工况与求解器设置
description: 配置恒流与分段斜坡加载协议，使用 SolverOptions 调整 IDAS 求解器容差与步长，挂载自定义非终止监测事件并输出五相守恒残差表。
weight: 30
math: true
params:
  level: L1
  level_label: L1 · 入门基础
  extra: pemfrost[macro,viz]
  runtime: ~3 s
  thumbnail: fig_protocols_solver.webp
  mode: execute
---

{{< nb-meta case="03-protocols-and-solver" >}}

## 概述与物理动机

工程中的燃料电池冷启动很少从 $t = 0$ 就施加单一恒定大电流，车用策略常采用**阶梯或斜坡加载**：启动初期以小电流避免低温活化/欧姆过电位导致电压瞬间跌破下限，随后抬升电流加速焦耳自升温。评估这类控制策略需要灵活的工况协议、可控的 DAE 数值容差以及自定义事件监测。

### 核心 API 与参数速查

| 符号 | 作用 | 关键参数 |
|---|---|---|
| `ConstantCurrent` | 恒流加载协议 | `current_density_a_per_m2` [$\mathrm{A/m^2}$] |
| `PiecewiseProfile` | 分段线性电流/电压加载协议 | `times_s`, `values`, `mode="current"` |
| `SolverOptions` | 配置 SUNDIALS IDAS 积分容差与步长上限 | `reltol`, `abstol`, `dt_initial_s`, `dt_max_s` |
| `default_events` | 内置物理/定义域/数值停机事件集合 | `voltage_cutoff_v`, `pore_blockage_sat` |
| `EventSpec` | 用户自定义阈值监测或停机事件 | `name`, `classification`, `indicator(diag)`, `terminal`（`True` 停机 / `False` 仅记录） |

## 1. 配置求解器容差、自定义事件与双加载协议

在相同 $-20\ ^\circ\mathrm{C}$ 初始条件与高精度容差（`reltol=1e-8`, `abstol=1e-10`）下，对比恒流 $1000\ \mathrm{A/m^2}$ 与 $0\text{–}4\ \mathrm{s}$ 从 $400$ 爬坡至 $1200\ \mathrm{A/m^2}$ 的斜坡加载，并挂载一个非停机 $0.65\ \mathrm{V}$ 预警事件，最后打印完整的守恒残差审计表。

{{< nb-cell case="03-protocols-and-solver" cell="c1" >}}

## 2. 对比加载电流、电压响应与自升温轨迹

将两种工况的加载曲线、电池电压和 MEA 平均温度并排绘图，直观权衡早期电压裕度与中后期自升温速率。

{{< nb-cell case="03-protocols-and-solver" cell="c2" >}}

### 读图要点与关键结论

1. **早期电压裕度 vs 中后期自升温（图 a–c）**：斜坡协议在 $0\text{–}3\ \mathrm{s}$ 低电流阶段保持了明显更高的工作电压；$4\ \mathrm{s}$ 升至 $1200\ \mathrm{A/m^2}$ 后，电压低于恒流基准，但产热加快，约在 $t \approx 10\ \mathrm{s}$ 时 MEA 温度反超恒流方案。
2. **斜坡拐点下的高精度守恒**：即使在 $t = 4\ \mathrm{s}$ 存在电流导数拐点，两套方案的五相水守恒与总能量守恒相对残差仍维持在 $10^{-11}\text{–}10^{-10}$，电荷守恒达 $10^{-10}$，气体组分达 $10^{-8}$。
3. **非停机事件与停机事件分工**：`terminal=False` 可用于记录预警阈值而不打断积分，同时由 `default_events` 兜底物理停机判据。

### 动手尝试

- 将 `t_end_s` 延长至 `35.0`，比较恒流加载与斜坡加载哪一种在 $0.30\ \mathrm{V}$ 截止前运行更久；
- 将 `voltage_drop_watch` 的 `terminal` 改为 `True`，验证求解器是否在电压触及 $0.65\ \mathrm{V}$ 时精确中止。
