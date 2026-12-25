---
title: pemfrost
layout: wide
hideTitle: true
---

<div class="pf-hero">
  <div class="pf-hero-top">
    <img class="pf-hero-mark" src="/pemfrost-site/images/logo.png" alt="pemfrost brand mark" width="60" height="60" />
    <div class="pf-hero-badge">Open-Source Scientific Python · v0.1.0.dev0 (Alpha Preview)</div>
  </div>
  <h1>Multiscale PEM Fuel Cell Cold-Start Modeling</h1>
  <p class="pf-hero-lead">
    <strong>pemfrost</strong> is an extensible, pure-SI Python framework for simulating sub-zero cold start of proton exchange membrane fuel cells (PEMFCs). It couples a 1D through-plane MEA stiff DAE solver with a 3D T2 catalyst-layer / MPL pore-network model sharing one inspectable, citable physics library.
  </p>
  <div class="pf-hero-actions">
    <a class="pf-btn pf-btn-primary" href="{{< relref "/docs/installation" >}}">Get Started &amp; Install</a>
    <a class="pf-btn pf-btn-secondary" href="{{< relref "/examples" >}}">Browse Example Library</a>
    <a class="pf-btn pf-btn-secondary" href="/pemfrost-site/api/">Sphinx API Reference ↗</a>
    <a class="pf-btn pf-btn-secondary" href="https://github.com/JayWillow0/pemfrost" target="_blank" rel="noopener noreferrer">GitHub Source ↗</a>
  </div>
  <div class="pf-stats-strip">
    <div class="pf-stat-card">
      <span class="pf-stat-value">Pure SI</span>
      <span class="pf-stat-label">m · s · kg · mol · K · Pa · A · V · J · W</span>
    </div>
    <div class="pf-stat-card">
      <span class="pf-stat-value">89 Schema Keys</span>
      <span class="pf-stat-label">4-form extensible parameters &amp; closures</span>
    </div>
    <div class="pf-stat-card">
      <span class="pf-stat-value">10 Presets</span>
      <span class="pf-stat-label">Direct prediction &amp; transparent calibrated sets</span>
    </div>
    <div class="pf-stat-card">
      <span class="pf-stat-value">10⁻¹²–10⁻⁹</span>
      <span class="pf-stat-label">Audited water, energy, charge &amp; gas conservation</span>
    </div>
  </div>
</div>

<figure class="pf-arch-figure">
  <img src="/pemfrost-site/images/pemfrost-architecture.webp" alt="pemfrost multiscale architecture connecting pemfrost.macro, pemfrost.micro, and pemfrost.bridge over shared pemfrost.physics" />
  <figcaption><strong>Framework architecture:</strong> <code>pemfrost.macro</code> and <code>pemfrost.micro</code> never import each other—both share pointwise <code>pemfrost.physics</code> closures over dual NumPy/CasADi operators, bridged offline or online exclusively by <code>pemfrost.bridge</code>.</figcaption>
</figure>

## Three Coupled Scales, One Physics Truth

<div class="pf-pillar-grid">
  <div class="pf-pillar">
    <div class="pf-pillar-kicker">pemfrost.macro</div>
    <h3>1D Through-Plane MEA DAE</h3>
    <p>Graded 11-layer finite-volume MEA model solved as a monolithic stiff DAE with CasADi automatic differentiation and SUNDIALS IDAS. Includes Darcy gas venting, continuous capillary flux, energy-conservative temperature integration, and explicit physical/domain/numerical termination classification.</p>
  </div>
  <div class="pf-pillar">
    <div class="pf-pillar-kicker">pemfrost.micro</div>
    <h3>3D T2 Pore-Network Microscale</h3>
    <p>Catalyst-layer and MPL cylindrical-throat pore networks (~10⁴ pores) with Washburn/Purcell invasion percolation, exact mass-conserving 8.7% freezing volume expansion, dead-cluster percolation pruning, Bosanquet O₂ transport, transient dynamic freezing, and ParaView VTP / PyVista 3D tube export.</p>
  </div>
  <div class="pf-pillar">
    <div class="pf-pillar-kicker">pemfrost.bridge</div>
    <h3>Offline &amp; Online Micro–Macro Bridge</h3>
    <p>Homogenize multi-realization PNM sweeps with PAVA isotonic projection into C¹/C² PCHIP CasADi closures, or run two-way online in-time-step coupling (explicit event &amp; Picard tight) with exact Dirichlet-energy slice diffusivity decomposition.</p>
  </div>
</div>

## 10-Line Cold-Start Quickstart

```python
from pemfrost.diagnostics import format_budget_table
from pemfrost.macro import solve_macro

# -20 °C, 1000 A/m², initial membrane water content lambda = 6
res = solve_macro(
    "tajiri2007_supercooled",
    t_end_s=30.0,
    overrides={"macro.t_init": 253.15, "macro.t_ambient": 253.15, "macro.lambda_init": 6.0},
)
print(f"{res.termination.status} ({res.termination.classification}) at t = {res.termination.time_s:.2f} s")
print(format_budget_table(res.budget))
```

Ready to explore custom diffusivity equations, 3D pore-network cloud maps, and literature validation? Jump straight into the [Example Library]({{< relref "/examples" >}}).

## Cite pemfrost

If you use `pemfrost` in academic research, please cite the software metadata synchronized directly from upstream `CITATION.cff`:

{{< cite-box >}}
