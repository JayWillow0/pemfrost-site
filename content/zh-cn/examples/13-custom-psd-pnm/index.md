---
title: 自定义孔径分布与 Gibbs–Thomson 冰点抑制静态仿真
linkTitle: 13 · 自定义孔径分布与冰点抑制
description: 基于全部四种原生 PoreSizeDistribution（双峰、截断高斯、对数正态与实测经验分布）构建三维催化层孔隙网络，定量对比不同孔径分布叠加
  Gibbs–Thomson 纳米孔冰点抑制对静态结冰、氧气输运与 Pt 失活的影响。
weight: 75
math: true
params:
  level: L3
  level_label: L3 · 微观孔隙网络
  extra: pemfrost[viz]
  runtime: ~6 s
  thumbnail: fig_psd_freezing_comparison.webp
  mode: execute
---

{{< nb-meta case="13-custom-psd-pnm" >}}

## 概述与物理动机

PEMFC 阴极催化层（CL）的 **孔径分布（PSD）** 同时决定了零下冷启动时的三大微观过程：毛细水侵入顺序、Knudsen 受限的 $\mathrm{O_2}$ 扩散输运，以及纳米孔隙中的 **Gibbs–Thomson 冰点抑制效应**：

$$\Delta T_f(r_p, \theta) = \frac{2\,T_m\,\sigma_{il}\,|\cos\theta|}{\rho_i\,L_{\mathrm{fus}}\,r_p}, \qquad T_f = T_m - \Delta T_f$$

由于 $\Delta T_f \propto 1/r_p$，半径小于临界值 $r_{\mathrm{crit}}(T, \theta)$ 的纳米孔隙在零下仍可保持过冷液态不结冰，从而避免 $8.7\%$ 结冰体积膨胀及固体冰对 Pt 活性位点的覆盖。在 $T = 271.65\ \mathrm{K}$（$-1.5\ ^\circ\mathrm{C}$）、疏水接触角 $\theta \approx 125^\circ$ 时，临界结冰半径 $r_{\mathrm{crit}} \approx 21.7\ \mathrm{nm}$，恰好位于团聚体内一次微孔与团聚体间二次介孔的过渡区。

本实时执行案例在**完全相同的宏观孔隙率（$\varepsilon = 0.35$）、层厚（$10\ \mu\mathrm{m}$）、孔数（$N_p = 900$）、配位数（$Z = 6$）、润湿性（$\theta \sim \mathcal{N}(125^\circ, 8^\circ)$）与随机种子**下，严格单变量对比 `PoreSizeDistribution` 原生支持的全部四种孔径分布，并叠加关闭（`Off`）与开启（`GT On`）Gibbs–Thomson 冰点抑制的准静态结冰差异：

| 分布类型（`kind`） | 对应物理原型 | 孔径分布特征 |
|---|---|---|
| `bimodal` | 商业 Pt/C 团聚体催化层 | $45\%$ 一次微孔（$6\ \mathrm{nm}$）+ $55\%$ 二次介孔（$38\ \mathrm{nm}$），配合 `agglomerate_backbone` 拓扑 |
| `truncated_gaussian` | 均质细介孔 / 模板法催化层 | 窄谱单峰（$18 \pm 4.5\ \mathrm{nm}$），整体跨过 $r_{\mathrm{crit}}$ |
| `lognormal` | 非均质宽谱催化层 | 右偏长尾（$22 \pm 10\ \mathrm{nm}$），兼具细孔左尾与大孔通道 |
| `empirical` | MIP 压汞 / FIB-SEM 实测导入 | 直接重采样离散实测半径数组（`empirical_samples_m`：$6.5\ \mathrm{nm}$ / $18\ \mathrm{nm}$ / $38\ \mathrm{nm}$） |

### 核心 API 与关键参数速查

| 符号 | 作用 | 关键参数（纯 SI 单位） |
|---|---|---|
| `PoreSizeDistribution` | 孔隙半径分布采样器 | `kind`, `mean_m`, `std_m`, `primary_fraction`, `primary_mean_m`, `secondary_mean_m`, `empirical_samples_m` |
| `MicroLayerSpec` | 单层几何与电化学属性定义 | `thickness_m`, `target_porosity`, `n_pores`, `pore_dist`, `wettability`, `mean_coordination`, `bimodal_topology` |
| `generate_network` | 生成三维 T2 圆柱喉道 `PorousNetwork` | `layers`, `lx_m`, `ly_m`, `seed` |
| `run_mode_a_sweep` | 准静态侵入 + 结冰 + 传质扫描 | `sat_levels`, `temperature_k`, `use_gibbs_thomson`（`False` / `True`） |
| `freeze_temperature_gibbs_thomson` | 计算单孔受抑平衡冰点 $T_f(r_p, \theta)$ | `r_pore_m`, `theta_rad` |

## 1. 构建四种自定义孔径网络并预测未冻比例

先分别构造四套 900 孔三维催化层网络，用 `audit_network` 校验几何/拓扑自洽性，并计算在 $-1.5\ ^\circ\mathrm{C}$ 下受 Gibbs–Thomson 效应保护的**孔隙数量占比**与**孔隙体积占比**。

{{< nb-cell case="13-custom-psd-pnm" cell="c1" >}}

## 2. 准静态结冰扫描：基准模式 vs Gibbs–Thomson 冰点抑制

对每套网络在 $T = 271.65\ \mathrm{K}$（$-1.5\ ^\circ\mathrm{C}$）下各执行两次 `run_mode_a_sweep`：
- **`use_gibbs_thomson=False`（Off）**：所有低于 $273.15\ \mathrm{K}$ 的充水孔全部结冰并经历严格质量守恒的 $8.7\%$ 体积膨胀；
- **`use_gibbs_thomson=True`（GT On）**：仅满足 $T < T_f(r_p, \theta)$ 的孔隙结冰，更小孔隙保持过冷液态（$s_l > 0$），避免膨胀排液与固体冰覆盖惩罚。

注意 `sat_levels`（$s_0$）是结冰前的名义注水饱和度，而 `ice_saturation_cl`（$s_i$）与 `liquid_saturation_global`（$s_l$）分别给出结冰后的实际冰饱和度与未冻过冷液态水饱和度。

{{< nb-cell case="13-custom-psd-pnm" cell="c2" >}}

## 3. 多维度机理对比（氧气扩散、冰液相分配与 Pt 失活）

将四种孔径分布在关闭（实线）与开启（虚线）冰点抑制下的全过程曲线并排展示：
- **图 a**：穿平面有效 $\mathrm{O_2}$ 扩散比 $D_{\mathrm{eff},z}/D_0$（综合反映 Knudsen + 分子 Bosanquet 导通与渗流主干拓扑）；
- **图 b**：实际催化层冰饱和度 $s_i$ 对名义饱和度 $s_0$ 的响应（高于虚对角线 $s_i = s_0$ 源于 $8.7\%$ 结冰膨胀，远低于对角线源于 Gibbs–Thomson 冰点抑制）；
- **图 c**：壁膜结冰与死团簇剪枝下的活态 Pt 位点比例 $a_{\mathrm{Pt}}$ 衰减曲线；
- **图 d**：$s_0 = 0.70$ 工况下各分布的冻结冰 $s_i$ 与未冻过冷液态水 $s_l$ 堆叠柱状对比。

{{< nb-cell case="13-custom-psd-pnm" cell="c3" >}}

### 读图要点与关键物理结论

1. **冰点抑制的「孔数占比」与「体积占比」差异（$r^3$ 标度律）**：在 `bimodal` 团聚体网络中，近半数孔隙（$48.8\%$）是低于 $r_{\mathrm{crit}} \approx 21.7\ \mathrm{nm}$ 的 $6\ \mathrm{nm}$ 一次微孔，但受 $V \propto r_p^3$ 标度支配，其体积仅占总孔隙体积的 **$1.3\%$**，因此总冰饱和度降幅很小；而在均质细介孔 `truncated_gaussian`（$18 \pm 4.5\ \mathrm{nm}$）中，受保护的**孔隙体积高达 $53.5\%$**，$s_0 = 0.70$ 时实际冰饱和度几乎腰斩（$0.726 \to 0.377$，保留 $s_l = 0.337$ 过冷液态水）。
2. **同等孔隙率下，连通拓扑与孔径同样决定传质**：四套网络宏观孔隙率严格相等（$\varepsilon = 0.35$），干态 $D_{\mathrm{eff},z}/D_0$ 却相差逾 $6$ 倍（`bimodal` 为 `0.0288`，`empirical` 为 `0.0045`）。`bimodal` 借助 `agglomerate_backbone` 空间分群把 $38\ \mathrm{nm}$ 二次介孔串联为高导通穿平面主干，而随机混排的大小孔容易出现细喉道串联瓶颈。
3. **为何开启冰点抑制后 $s_i$ 骤降，而 $D_{\mathrm{eff},z}$ 变化温和**：在 `wall_film` 规则下，未冻液态水与固体冰同样占据气相孔喉体积；冰点抑制的主要增益在于消除 $8.7\%$ 结冰膨胀排液、并减轻固体冰对 Pt 活性位点的覆盖惩罚（`tpb_beta_ice=1.5` 对比 `tpb_beta_liquid=0.0`），因此细介孔网络的活态 Pt 比例显著回升（`0.214 -> 0.226`）。
4. **质量守恒自检**：所有网络在全部饱和度点上的结冰膨胀质量相对残差均达机器精度（`~1e-16`），确保无数值漏水。

### 动手尝试

- **降低仿真温度**至 `T_SIM_K = 263.15`（$-10\ ^\circ\mathrm{C}$）：临界半径收缩至 $r_{\mathrm{crit}} \approx 3.3\ \mathrm{nm}$，观察细介孔 `truncated_gaussian` 的冰点抑制保护如何迅速消失；
- **将 `bimodal` 切换为 `bimodal_topology="random_knn"`**：对比其与默认 `agglomerate_backbone` 的干态 $D_{\mathrm{eff},z}/D_0$ 差值，直观分离“孔径分布”与“团聚体空间拓扑”各自的贡献。
