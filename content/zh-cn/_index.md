---
title: pemfrost
layout: wide
hideTitle: true
---

<div class="pf-hero">
  <div class="pf-hero-top">
    <img class="pf-hero-mark" src="/pemfrost-site/images/logo.png" alt="pemfrost 品牌标识" width="60" height="60" />
    <div class="pf-hero-badge">开源科学计算 Python 框架 · v0.1.0.dev0（Alpha 预览版）</div>
  </div>
  <h1>PEM 燃料电池零下冷启动多尺度仿真框架</h1>
  <p class="pf-hero-lead">
    <strong>pemfrost</strong> 是面向质子交换膜燃料电池（PEMFC）零下冷启动模拟的开源可扩展 Python 框架。框架在同一套纯 SI 可溯源物理本构库之上，耦合 1D 穿平面 MEA 刚性 DAE 宏观模型与 3D T2 催化层/微孔层孔隙网络微观模型。
  </p>
  <div class="pf-hero-actions">
    <a class="pf-btn pf-btn-primary" href="{{< relref "/docs/installation" >}}">安装与快速开始</a>
    <a class="pf-btn pf-btn-secondary" href="{{< relref "/examples" >}}">浏览案例库（13 个算例）</a>
    <a class="pf-btn pf-btn-secondary" href="/pemfrost-site/api/">Sphinx API 文档 (EN) ↗</a>
    <a class="pf-btn pf-btn-secondary" href="https://github.com/JayWillow0/pemfrost" target="_blank" rel="noopener noreferrer">GitHub 源码仓库 ↗</a>
  </div>
  <div class="pf-stats-strip">
    <div class="pf-stat-card">
      <span class="pf-stat-value">纯 SI 制</span>
      <span class="pf-stat-label">m · s · kg · mol · K · Pa · A · V · J · W</span>
    </div>
    <div class="pf-stat-card">
      <span class="pf-stat-value">89 项参数</span>
      <span class="pf-stat-label">四形态可扩展参数与本构方程</span>
    </div>
    <div class="pf-stat-card">
      <span class="pf-stat-value">10 套预设</span>
      <span class="pf-stat-label">直接预测预设与透明标定预设分离</span>
    </div>
    <div class="pf-stat-card">
      <span class="pf-stat-value">10⁻¹²–10⁻⁹</span>
      <span class="pf-stat-label">水、能量、电荷与气体默认守恒审计</span>
    </div>
  </div>
</div>

<figure class="pf-arch-figure">
  <img src="/pemfrost-site/images/pemfrost-architecture.webp" alt="pemfrost 多尺度架构：pemfrost.macro、pemfrost.micro 共享 pemfrost.physics，由 pemfrost.bridge 实现离线与在线双向耦合" />
  <figcaption><strong>框架架构：</strong><code>pemfrost.macro</code> 与 <code>pemfrost.micro</code> 互不导入，共同复用基于 NumPy/CasADi 双后端算子的逐点 <code>pemfrost.physics</code> 本构库，统一经由 <code>pemfrost.bridge</code> 完成离线均质化或在线双向耦合。</figcaption>
</figure>

## 三层解耦架构，一套物理真源

<div class="pf-pillar-grid">
  <div class="pf-pillar">
    <div class="pf-pillar-kicker">pemfrost.macro</div>
    <h3>1D 穿平面 MEA 刚性 DAE</h3>
    <p>11 层非均匀有限体积 MEA 瞬态模型，采用 CasADi 自动微分与 SUNDIALS IDAS 整体求解。涵盖 Darcy 气体压力排放、连续毛细液态水输运、能量守恒链式温度积分及显式物理/定义域/数值终止事件分类。</p>
  </div>
  <div class="pf-pillar">
    <div class="pf-pillar-kicker">pemfrost.micro</div>
    <h3>3D T2 孔隙网络微观模型</h3>
    <p>面向催化层与微孔层的万级孔隙圆柱喉道网络，支持 Washburn/Purcell 毛细侵入、严格质量守恒 8.7% 结冰膨胀、死团簇渗流剪枝、Bosanquet 氧气输运、瞬态动态结冰与 ParaView VTP / PyVista 三维管网渲染。</p>
  </div>
  <div class="pf-pillar">
    <div class="pf-pillar-kicker">pemfrost.bridge</div>
    <h3>离线与在线双向跨尺度桥接</h3>
    <p>既支持多随机实现 PNM 扫描经 PAVA 保序投影导出 C¹/C² PCHIP CasADi 闭合（离线桥接），也支持时间步内显式事件与 Picard 紧耦合（在线双向耦合），并采用精确 Dirichlet 能量分层有效扩散分解。</p>
  </div>
</div>

## 10 行代码运行一次零下冷启动

```python
from pemfrost.diagnostics import format_budget_table
from pemfrost.macro import solve_macro

# -20 °C，1000 A/m²，初始膜含水量 lambda = 6
res = solve_macro(
    "tajiri2007_supercooled",
    t_end_s=30.0,
    overrides={"macro.t_init": 253.15, "macro.t_ambient": 253.15, "macro.lambda_init": 6.0},
)
print(f"{res.termination.status} ({res.termination.classification}) at t = {res.termination.time_s:.2f} s")
print(format_budget_table(res.budget))
```

想深入查看自定义扩散系数方程、三维孔隙网络结冰云图以及文献基准对标？直接前往 [案例库（Example Library）]({{< relref "/examples" >}})。

## 引用 `pemfrost`

若在学术论文或工程研究中使用了 `pemfrost`，请按下方自动同步自源仓 `CITATION.cff` 的规范格式引用：

{{< cite-box >}}
