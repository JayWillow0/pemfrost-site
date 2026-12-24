---
title: 安装指南
weight: 10
---

{{< callout type="info" >}}
**Alpha / 源码安装（私仓预览阶段 — `v0.1.0.dev0`）**  
`pemfrost` 源码仓库（`github.com/JayWillow0/pemfrost`）当前处于正式开源与 PyPI 发布前的私仓预览状态。已授权协作者可使用 GitHub 凭据直接通过 HTTPS/SSH 克隆安装；仓库正式开源后，下方命令将无需鉴权直接可用（并同步开放 `pip install pemfrost`）。
{{< /callout >}}

## 前置依赖

| 工具 | 版本要求 | 检查命令 |
| --- | --- | --- |
| **Python** | `>= 3.11`（3.11 为开发与 CI 基准版本） | `python3.11 --version` |
| **Git** | 任意近期版本（无子模块，无 Git LFS） | `git --version` |

无需配置本地 C/C++ 编译器：包括 CasADi（SUNDIALS IDAS）与 VTK/PyVista 在内的全部科学计算依赖均提供预编译 wheel。

## 从源码安装

```bash
git clone https://github.com/JayWillow0/pemfrost.git
cd pemfrost

python3.11 -m venv .venv
.venv/bin/python -m pip install -e ".[all,dev]"
.venv/bin/python -c "import pemfrost; print(pemfrost.__version__)"
```

预期输出：

```text
0.1.0.dev0
```

*（后续 PyPI 正式发布后将支持：`pip install "pemfrost[all]"`）*

## 可选扩展依赖（Extras）

仅安装基础依赖（`numpy`、`scipy`）即可 `import` 全部子包；重型科学计算库均在真正调用时延迟导入。

| Extra | 安装依赖 | 适用模块 |
| --- | --- | --- |
| *(基础)* | `numpy>=1.24`, `scipy>=1.11` | `core`, `physics`, `presets`, `micro`, `diagnostics` |
| `macro` | `casadi>=3.6` | `macro`, `benchmarks`, `bridge` |
| `micro` | `networkx>=3.1` | 声明用于 `micro`（基础安装已可运行核心孔隙网络） |
| `viz` | `matplotlib>=3.7`, `pyvista>=0.42` | `viz` 与 2D/3D 科研可视化脚本 |
| `dev` | `pytest>=8.0`, `ruff>=0.4`, `mypy>=1.10` | 单元测试、静态类型检查与代码规范检查 |
| `all` | `macro` + `micro` + `viz` | 完整多尺度仿真与可视化工具链 |

## 验证安装

在源码根目录执行快速验收套件：

```bash
.venv/bin/ruff format --check src tests
.venv/bin/ruff check src tests
.venv/bin/mypy src/pemfrost/core src/pemfrost/physics
.venv/bin/pytest -q -m "not slow"
```

{{< callout type="tip" >}}
**无头 Linux 服务器 3D 渲染提示**：`pemfrost.viz` 通过离屏 VTK 窗口渲染三维圆柱管孔隙网络。在无显示环境的 Linux 服务器上运行 PyVista 脚本时，请通过虚拟帧缓冲启动：`xvfb-run -a .venv/bin/python examples/render_micro_pyvista.py`。
{{< /callout >}}
