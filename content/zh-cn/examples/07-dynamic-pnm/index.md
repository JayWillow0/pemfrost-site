---
title: 瞬态动态孔隙网络冷启动演化
linkTitle: 07 · 瞬态动态孔隙网络
description: 使用 run_dynamic_pnm 模拟孔隙尺度瞬态生成水、过冷毛细流动、Gibbs–Thomson 结冰成核与耦合 O₂ 反应-扩散演化。
weight: 70
math: true
params:
  level: L3
  level_label: L3 · 微观孔隙网络
  extra: pemfrost[viz]
  runtime: ~4 s
  thumbnail: fig04_dynamic_evolution.webp
  mode: cached_artifact
---

{{< nb-meta case="07-dynamic-pnm" >}}

## 概述与物理动机

案例 06 的准静态扫描按预设饱和度步进，不包含真实时间演化。而在实际冷启动中，水是在**有氧气到达的活性催化层孔隙内由 ORR 局部生成**，先被离聚物膜吸收（$\lambda$ 升高），随后凝结为过冷液态水（$s_l$），并在达到**形核阈值**后触发结冰——同时 $8.7\%$ 结冰膨胀又会实时改写后续时间步的 $\mathrm{O_2}$ 输运通路。

`run_dynamic_pnm` 闭合了这一完整的孔隙尺度瞬态双向反馈，并对全过程执行严格的水质量守恒审计。

### 核心 API 与配置参数速查

| 参数（`DynamicPNMConfig`） | 作用 | 常用取值 |
|---|---|---|
| `temperature_k` | 恒温或随时间变化的温度曲线 $T(t)$ [K] | `263.15`（$-10\ ^\circ\mathrm{C}$）或函数 `lambda t: ...` |
| `t_end_s` / `dt_s` | 仿真总时长与外层时间步长 [s] | `80.0` / `0.5` |
| `nucleation_mode` | 结冰形核触发机制 | `"smooth_gate"`、`"supercooling_trigger"` 或经典形核论 `"cnt_*"` |
| `psat_mode` | 零下饱和蒸气压本构 | `"murphy_koop"`（液/冰双相饱和蒸气压）或 `"huo2019"` |
| `reaction_mode` | 局部电化学反应模式 | `"kinetics"`（恒过电位）或 `"galvanostatic"`（恒电流密度） |

## 1. 运行瞬态动态 CL+MPL 孔隙网络冷启动

在 $-10\ ^\circ\mathrm{C}$ 下对 3,000 孔 CL+MPL 复合网络配置 `supercooling_trigger` 形核与 `murphy_koop` 饱和蒸气压，积分 $80\ \mathrm{s}$，输出多时刻三维纯圆柱管演化云图（图 04）与瞬态水相库存/有效传质/守恒曲线（图 05）。

{{< nb-cell case="07-dynamic-pnm" cell="c1" >}}

### 读图要点与关键结论

1. **三阶段瞬态演化特征（图 04–05）**：
   - *阶段一（离聚物吸水缓冲）*：初期产水优先被较干的离聚物膜吸收（$\lambda$ 从 `4.0` 上升），推迟孔隙游离水析出；
   - *阶段二（过冷累积与形核骤冻）*：达到过冷触发条件后，靠近供氧前沿的活性孔隙率先由过冷液态水快速转化为固体冰；
   - *阶段三（自限性缺氧衰减）*：前沿孔隙结冰堵塞阻断深层 $\mathrm{O_2}$ 供应，导致有效扩散系数 $D_{\mathrm{eff}}/D_0$ 与局部反应速率迅速衰减。
2. **与准静态侵入的本质差异**：动态产水受局部 $\mathrm{O_2}$ 浓度驱动，结冰优先聚集在反应前沿而非纯毛细压力最低处——这也是案例 10 中离线静态查表与在线双向耦合出现偏离的微观根源。
3. **全链路水守恒闭环**：`dyn_res.budget` 同步核对初始含水量、电化学产水量、GDL 汽/液排放量与终态库存，确保每一摩尔产水去向可审计。

### 动手尝试

- 切换 `nucleation_mode="cnt_stochastic"`，对比经典随机异相形核带来的局部结冰空间涨落；
- 传入线性升温函数 `temperature_k=lambda t: 263.15 + 0.12 * t`，测试自升温是否能在孔隙完全堵塞前逆转结冰。
