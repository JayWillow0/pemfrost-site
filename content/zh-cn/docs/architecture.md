---
title: 架构与物理设计
weight: 30
math: true
---

`pemfrost` 面向严肃的学术研究与算法开发，强调**物理透明性、数值严谨性与跨尺度可扩展性**——每一项本构方程都可审查、可溯源、可在不改动求解器内核的前提下自由替换。

## 模块依赖边界

```text
core  <-  physics  <-  presets
  ^          ^
  |          +-------------------+
  |                              |
macro (core, physics)      micro (core, physics)
  ^                              ^
  +--------- bridge -------------+     diagnostics / benchmarks / viz
```

- `pemfrost.core` 仅依赖 Python 标准库、NumPy 与 SciPy；
- `pemfrost.physics` 中的所有本构函数均**逐点、无拓扑依赖**，不感知网格、孔隙或单元结构；
- `pemfrost.macro` 与 `pemfrost.micro` **严禁互相导入**，只有 `pemfrost.bridge` 可以同时导入两者。

## 核心设计原则

1. **内部纯 SI 单位制**：全链路计算统一采用 `m`, `s`, `kg`, `mol`, `K`, `Pa`, `A`, `V`, `J`, `W`，单位换算只允许在输入/输出或绘图边界显式进行。
2. **物理方程只写一次（`pemfrost.core.ops`）**：所有本构使用 `ops.exp`、`ops.power`、`ops.where`、`ops.smooth_step`、`ops.smooth_donor`，同一段代码既可在 NumPy 数组上求值，也可无缝构建 CasADi 自动微分符号图。
3. **四形态统一扩展（`ParameterSet`）**：所有开放参数与本构入口统一接受（1）标量常数、（2）注册模型名（`@register_correlation`）、（3）基于 `ops` 的自定义 Python 函数、（4）单调 `Tabulated1D`（PCHIP）/ `Tabulated2D`（双三次）查表。
4. **默认开启守恒审计**：每次宏观仿真自动校验五相水质量、气体组分（$\mathrm{H_2}$、$\mathrm{O_2}$、$\mathrm{N_2}$）、电荷与总焓守恒残差；动态孔隙网络同样审计全局水与氧气守恒。
5. **拒绝静默截断与静默回退**：严禁在步后偷偷裁剪存量或饱和度来强行续算；异常统一抛出带类型异常（`PemfrostError` 体系），终止原因明确分类为 `physical`、`domain_guard` 或 `numerical`。
6. **DAE 光滑性纪律**：默认宏观闭合至少保持 $C^1$/$C^2$ 光滑以保障 Newton/IDAS 收敛；文献原始分段不连续方程以非默认预设保留，并由 `lint_model` 自动检出预警。
7. **全链路可复现清单（`RunManifest`）**：每次运行自动记录包版本、`model_protocol`、解析后的参数来源、配置与源码 SHA-256 哈希及依赖版本。

## 适用范围与已知边界

- 宏观模块为 **1D 穿平面 MEA 模型**，不包含 2D/3D 流道 CFD 或整堆热管理模型；
- 直接预测预设忠实保留文献公开参数，不人为拟合参考曲线；标定预设单独命名并公开拟合自由度；
- 单次计算不代表空间网格收敛（`res.convergence == "not_established_by_single_run"`），空间独立性验证请使用 `run_grid_convergence_study()`。
