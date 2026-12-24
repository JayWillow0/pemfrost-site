pemfrost API Reference
======================

Auto-generated Python API reference extracted read-only from the ``pemfrost``
source package. All internal calculations follow pure SI units
(``m``, ``s``, ``kg``, ``mol``, ``K``, ``Pa``, ``A``, ``V``, ``J``, ``W``).

Looking for installation guides, physical background, or Jupyter-style case
studies? Return to the main `pemfrost portal <https://jaywillow0.github.io/pemfrost-site/>`_
or browse the `Example Library <https://jaywillow0.github.io/pemfrost-site/examples/>`_.

Package Architecture
--------------------

- ``pemfrost.core`` — Pure-SI parameter schema, 4-form ``ParameterSet``,
  ``ops`` dual NumPy/CasADi backend, registries, tabulated curves, ``RunManifest``,
  and typed exceptions.
- ``pemfrost.physics`` — Pointwise, topology-free constitutive laws shared by
  both scales (thermodynamics, phase change, transport, electrochemistry, thermal).
- ``pemfrost.presets`` — Immutable direct-prediction and calibrated parameter bundles.
- ``pemfrost.macro`` — 1D through-plane MEA cold-start DAE solver (CasADi + SUNDIALS IDAS).
- ``pemfrost.micro`` — 3D T2 catalyst-layer / MPL pore-network models (quasi-static and dynamic).
- ``pemfrost.bridge`` — Offline homogenization and online two-way micro-macro coupling.
- ``pemfrost.diagnostics`` — Conservation budgets, pre-integration smoothness linter, and network audit.
- ``pemfrost.benchmarks`` — Digitized literature curves, ablation suite, and grid convergence.
- ``pemfrost.viz`` — Nature-style 2D plots and 3D cylindrical-tube PyVista rendering.

.. toctree::
   :maxdepth: 2
   :caption: Subpackages

   modules/core
   modules/physics
   modules/presets
   modules/macro
   modules/micro
   modules/bridge
   modules/diagnostics
   modules/benchmarks
   modules/viz
