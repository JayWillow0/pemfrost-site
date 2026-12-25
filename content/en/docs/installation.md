---
title: Installation
weight: 10
---

{{< callout type="info" >}}
**Open-Source Alpha (`v0.1.0.dev0`)**  
The `pemfrost` source repository (`github.com/JayWillow0/pemfrost`) is now publicly open-source under the MIT license! PyPI packaging is coming soon; in the meantime, you can install directly from GitHub via `pip` or clone the source repository below without authentication.
{{< /callout >}}

## Prerequisites

| Tool | Requirement | Verification |
| --- | --- | --- |
| **Python** | `>= 3.11` (3.11 is the development & CI baseline) | `python3.11 --version` |
| **Git** | Any recent release (no submodules or Git LFS required) | `git --version` |

No local C/C++ compiler is required: every scientific dependency—including CasADi (SUNDIALS IDAS) and VTK/PyVista—is published as a prebuilt wheel.

## Quick Install via `pip` (Direct from GitHub)

```bash
pip install "pemfrost[all] @ git+https://github.com/JayWillow0/pemfrost.git"
```

For lightweight macro-only or micro-only installs:

```bash
pip install "pemfrost[macro] @ git+https://github.com/JayWillow0/pemfrost.git"
```

## Install from Source (Development)

```bash
git clone https://github.com/JayWillow0/pemfrost.git
cd pemfrost

python3.11 -m venv .venv
.venv/bin/python -m pip install -e ".[all,dev]"
.venv/bin/python -c "import pemfrost; print(pemfrost.__version__)"
```

Expected output:

```text
0.1.0.dev0
```

*(Upcoming PyPI release command: `pip install "pemfrost[all]"`)*

## Optional Install Extras

Importing any subpackage works with only base dependencies (`numpy`, `scipy`); heavy optional libraries are imported lazily when invoked.

| Extra | Installs | Required For |
| --- | --- | --- |
| *(base)* | `numpy>=1.24`, `scipy>=1.11` | `core`, `physics`, `presets`, `micro`, `diagnostics` |
| `macro` | `casadi>=3.6` | `macro`, `benchmarks`, `bridge` |
| `micro` | `networkx>=3.1` | Declared for `micro` (base install already runs core PNM) |
| `viz` | `matplotlib>=3.7`, `pyvista>=0.42` | `viz` and 2D/3D figure generation examples |
| `dev` | `pytest>=8.0`, `ruff>=0.4`, `mypy>=1.10` | Running test suite and static type/style checks |
| `all` | `macro` + `micro` + `viz` | Complete multiscale simulation & visualization stack |

## Verify Your Installation

Run the fast verification suite from the repository root:

```bash
.venv/bin/ruff format --check src tests
.venv/bin/ruff check src tests
.venv/bin/mypy src/pemfrost/core src/pemfrost/physics
.venv/bin/pytest -q -m "not slow"
```

{{< callout type="tip" >}}
**Headless Linux 3D Rendering**: `pemfrost.viz` renders 3D cylindrical-tube pore networks via an off-screen VTK window. On headless Linux servers, wrap PyVista scripts with `xvfb-run -a .venv/bin/python examples/render_micro_pyvista.py`.
{{< /callout >}}
