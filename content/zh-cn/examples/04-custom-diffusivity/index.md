---
title: 自定义物理方程：四形态扩散系数与光滑性审查
linkTitle: 04 · 自定义扩散系数
description: 使用 ParameterSet 四种统一形态（常数、@register_correlation 注册模型、ops 匿名函数、Tabulated1D/2D
  查表）替换气体与离聚物扩散系数，执行 lint_model 光滑性检查并接入 DAE 求解。
weight: 40
math: true
params:
  level: L2
  level_label: L2 · 自定义本构
  extra: pemfrost[macro,viz]
  runtime: ~3 s
  thumbnail: fig_custom_diffusivity.webp
  mode: execute
---

{{< nb-meta case="04-custom-diffusivity" >}}

## 概述与物理动机

`pemfrost` 的核心扩展能力在于：**无需改动求解器源码，即可替换任意物理本构方程**（气体扩散系数、膜电导率、水吸附等温线、结冰动力学等）。由于宏观 1D 求解器依赖 **CasADi 自动微分（AD）** 构建解析雅可比矩阵供 SUNDIALS IDAS 求解，用户自定义方程需同时满足两项要求：**后端无关**（通过 `pemfrost.core.ops` 兼容 NumPy 数值与 CasADi 符号表达式）以及**足够光滑**（$C^1/C^2$），避免刚性牛顿迭代震荡。

### 参数与本构覆写的四种合法形态

| 形态 | 示例写法 | 适用场景 |
|---|---|---|
| **1. 标量常数** | `2.0e-5` | 快速敏感性扫描或固定常数基线 |
| **2. 已注册字符串名** | `"fuller"` 或 `"custom_chapman_enskog"` | 通过 `@register_correlation` 注册的可复用命名本构 |
| **3. 内联 `ops` 可调用函数** | `def f(T, P, params=None): ...` | 临时实验性解析公式（须使用 `pemfrost.core.ops` 算子） |
| **4. 查表插值对象** | `Tabulated2D(..., interp="bicubic")` | 实验数据表或微观均质化查表（自带 $C^1/C^2$ 光滑样条） |

## 1. 定义并求值四种形态的氧气扩散系数

基于 `pemfrost.core.ops` 注册自定义 Chapman–Enskog 幂律（温度指数 $n = 1.75$），并在 $T = 263.15\ \mathrm{K}$、$P = 101325\ \mathrm{Pa}$ 下横向比对全部四种形态的求值结果。

{{< nb-cell case="04-custom-diffusivity" cell="c1" >}}

## 2. 光滑性静态审查（`lint_model`）与实跑注入

在投入刚性 DAE 求解前，先用 `lint_model` 对自定义本构、`huo2019`（$C^2$ 光滑版）和 `huo2019_literal`（保留分段跳变的文献原式）进行静态光滑性审查，再把 `custom_chapman_enskog` 直接注入 `solve_macro` 验证端到端运行。

{{< nb-cell case="04-custom-diffusivity" cell="c2" >}}

### 读图要点与关键结论

1. **零侵入注入 DAE 求解器**：只需在 `overrides` 中传入 `"gas.diffusivity.o2": "custom_chapman_enskog"`，即可自动接入 CasADi 符号计算图，且通过 `lint_model`（`ok=True, is_smooth=True, warnings=0`）。
2. **`lint_model` 为何对 `huo2019_literal` 发出告警（图 b）**：文献原式中的离聚物水扩散系数 $D_m(\lambda)$ 在 $\lambda \approx 2\text{–}4$ 处存在阶跃间断（红色虚线），容易拖慢刚性牛顿求解；`huo2019` 采用 $C^2$ 光滑过渡（蓝色实线）在保持物理趋势的同时消除导数奇点。
3. **为何 $t = 15\ \mathrm{s}$ 时两组末态电压同为 `0.7233 V`**：在 $15\ \mathrm{s}$ 时阴极结冰尚未进入氧气浓差极化主导区；延长至停机前，$D_{\mathrm{O_2}}$ 差异会在浓差极化陡降阶段显现。

### 动手尝试

- 将第 2 单元中的 `t_end_s` 改为 `30.0`，观察 `custom_chapman_enskog` 在低温区更低的氧气扩散系数如何提前触发电压截止；
- 将 `overrides["gas.diffusivity.o2"]` 换成 `tab2d`，体验二维双三次样条查表直接参与 CasADi 自动微分求解。
