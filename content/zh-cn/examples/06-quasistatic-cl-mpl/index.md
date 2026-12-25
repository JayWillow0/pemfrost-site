---
title: 准静态三维 CL+MPL 孔隙网络侵入、结冰与传质
linkTitle: 06 · 准静态 CL+MPL 孔隙网络
description: 构建三维 T2 CL+MPL 复合孔隙网络，执行准静态毛细侵入、8.7% 结冰膨胀、死团簇渗流剪枝与氧气传质，并输出纯圆柱管三维 PyVista
  渲染图与机理曲线。
weight: 60
math: true
params:
  level: L3
  level_label: L3 · 微观孔隙网络
  extra: pemfrost[viz]
  runtime: ~5 s
  thumbnail: fig01_cl_mpl_cross_section.webp
  mode: cached_artifact
---

{{< nb-meta case="06-quasistatic-cl-mpl" >}}

## 概述与物理动机

传统宏观连续介质模型仅用平均孔隙率 $\varepsilon$ 与经验 Bruggeman 幂律（$D_{\mathrm{eff}}/D_0 = \varepsilon^{1.5}$）估算有效扩散系数，却忽略了冷启动中最致命的**三维孔隙连通性截断**：当少量关键喉道被冰堵死后，大量原本未填满的孔隙会沦为与外界隔绝的**孤立死团簇（Dead Clusters）**，导致氧气传输在名义冰饱和度远未达到 $1.0$ 时便提前崩溃。

`pemfrost.micro` 将催化层（CL）与微孔层（MPL）建模为**纯 SI 三维 T2 圆柱喉道孔隙网络**（严格满足 $r_{\mathrm{throat}} \le \min(r_i, r_j)$）。准静态链路（`run_mode_a_sweep`）顺序耦合四大微观机制：

1. **毛细侵入渗流**：按 Washburn / Purcell 最小入口压力准则确定液态水侵入序列；
2. **严格质量守恒的 $8.7\%$ 结冰体积膨胀**：水结冰体积膨胀（$\rho_l/\rho_i \approx 1.087$）将多余液态水沿最低阻力路径挤入邻孔或排向 GDL 界面，质量相对残差达机器精度；
3. **死团簇渗流剪枝**：将每个孔隙划分为 `ACCESSIBLE`（与 GDL 气源连通）、`PLUGGED`（局部冰堵）与 `INACCESSIBLE`（被冰墙孤立的死团簇）；
4. **Bosanquet + 受限构型 $\mathrm{O_2}$ 输运与三机理 Pt 失活**：综合分子与 Knudsen 扩散，并按冰膜覆盖、孔喉堵塞、死团簇孤立三机理分解 Pt 活性损失（借鉴 Ye et al. 2019）。

### 核心 API 与参数速查

| 符号 | 作用 | 关键参数 |
|---|---|---|
| `build_cl_mpl_composite` | 构建双层堆叠三维 CL+MPL 孔隙网络 | `n_pores_cl`, `n_pores_mpl`, `cl_porosity`, `mpl_porosity`, `seed` |
| `audit_network` | 审查半径层级、孤立节点与边界连通性 | `net` |
| `run_mode_a_sweep` | 执行准静态侵入 $\to$ 结冰 $\to$ 传质全链路扫描 | `sat_levels`, `temperature_k`, `ice_growth_rule`, `conductance_model` |
| `export_vtp` / `render_3d_tube_network_png` | 导出 ParaView `.vtp` 网格与 PyVista 三维圆柱管图 | `net`, `path`, `freezing`, `transport` |

## 1. 构建复合孔隙网络并输出三维管网演化图

生成 3,000 孔复合网络（CL `1200` 孔 + MPL `1800` 孔），审查拓扑并在 $-10\ ^\circ\mathrm{C}$（`263.15 K`）下执行饱和度扫描，同步渲染截面演化云图（图 01）与纯圆柱管三维 PyVista 视图（图 02）。

{{< nb-cell case="06-quasistatic-cl-mpl" cell="c1" >}}

## 2. 准静态有效传质与 Pt 失活机理曲线

借助 `plot_mode_a_summary_png` 将三维微观计算提炼为有效扩散衰减、三态连通占比与三机理 Pt 失活曲线——这些曲线也是案例 09 离线跨尺度均质化桥接的直接微观输入。

{{< nb-cell case="06-quasistatic-cl-mpl" cell="c2" >}}

### 读图要点与关键结论

1. **渗流阈值导致的提前传质崩溃**：由扫描输出与图 03 可见，干态 $D_{\mathrm{eff}}/D_0$ 为 `0.0245`，在 $s_i = 0.388$ 时降至 `0.0127`，而到 $s_i = 0.777$ 时已骤降逾 **60 倍**至 `0.0004`——此时仍有 $22\%$ 名义孔隙未结冰，但贯通气相通路已近乎断开，这是传统 Bruggeman 公式无法预测的。
2. **死团簇隔离效应（图 01）**：截面演化清晰显示，随着结冰切断穿平面主干喉道，`INACCESSIBLE` 孤立孔隙迅速增多，使内部未完全覆冰的 Pt 位点因缺氧而失活。
3. **CL/MPL 润湿性梯度阻水（图 02）**：MPL 强疏水（$150^\circ$）形成毛细屏障，液态水与冰优先滞留于催化层内部，三维纯管网渲染直观呈现了层间相态分界。

### 延伸学习

- 想在 6 秒内实时实跑**自定义四种孔径分布 + Gibbs–Thomson 冰点抑制对比**？请见 **案例 13**；
- 想从准静态扫描进阶到**含时间演化的动态产水与形核结冰**？请见 **案例 07**。
