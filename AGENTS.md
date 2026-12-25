# AGENTS.md — pemfrostWeb

Engineering rules and architecture contract for the standalone **`pemfrost`** official website repository (`pemfrostWeb`, deployed to `https://jaywillow0.github.io/pemfrost-site/`).

Read this file completely before modifying anything. To change a convention, update this file first, then update the implementation.

---

## 1. Project Identity & Decoupling Boundary

- **Purpose**: Standalone bilingual (`en` + `zh-cn`) official website, documentation portal, Jupyter-style Example Library, and English Sphinx `/api/` reference for `pemfrost`.
- **Target URLs**:
  - Homepage: `https://jaywillow0.github.io/pemfrost-site/`
  - English API Reference: `https://jaywillow0.github.io/pemfrost-site/api/`
  - Source repository: `https://github.com/JayWillow0/pemfrost`
- **Hard decoupling contract (one-way read-only pull)**:
  1. `pemfrostWeb` must **never** modify, create, or delete any file inside the upstream `pemfrost` repository.
  2. `pemfrost` source CI never runs website or Sphinx builds; website updates are pulled explicitly on demand via `scripts/sync_upstream.py`.
  3. Upstream repository location is configured via environment variables (`PEMFROST_REPO`, default relative `../pemfrost`; `PEMFROST_PYTHON`, default relative `../pemfrost/.venv/bin/python`). **Never hardcode machine-specific absolute paths anywhere in this repository.**

---

## 2. Toolchain & Fixed Versions

- **Hugo**: Fixed `ghcr.io/gohugoio/hugo:v0.166.0` (`v0.166.0+extended`) local Docker image invoked exclusively through `./scripts/hugo.sh` (CI installs the matching `v0.166.0` extended release).
- **Theme**: `imfing/hextra` pinned as a Git submodule under `themes/hextra/`. Never edit files inside `themes/hextra/`; override templates or styles in root `layouts/` and `assets/css/custom.css`.
- **Python**: Local isolated `.venv/` built with Python 3.11 for Sphinx (`sphinx`, `pydata-sphinx-theme`, `sphinx-copybutton`), sync scripts (`pyyaml`, `pillow`, `nbformat`), and checks (`pytest`, `ruff`). Heavy physics packages (`casadi`, `pyvista`) are NOT installed in `pemfrostWeb/.venv`; executable (`mode: execute`) notebooks invoke `PEMFROST_PYTHON` read-only.
- **Static & pure**: No runtime backend, database, third-party analytics, comment widgets, or external trackers.

---

## 3. Directory Contract

| Path | Ownership | Policy |
| --- | --- | --- |
| `AGENTS.md` | Manual | Authoritative rules; edit before changing conventions |
| `hugo.yaml` | Manual | Hextra configuration, EN/ZH-CN menus, KaTeX, FlexSearch |
| `themes/hextra/` | Git submodule | Read-only pinned theme |
| `assets/css/custom.css` | Manual | Site design tokens, Jupyter cell UI, gallery cards |
| `assets/lib/flexsearch/` | Vendored | Self-hosted FlexSearch bundle (zero CDN dependency) |
| `static/katex/` | Vendored | Self-hosted KaTeX 0.18.4 CSS + woff2 fonts (matches Hugo 0.166) |
| `static/images/` | Synced/Manual | Site icons and compressed WebP architecture image |
| `layouts/` | Manual | Custom shortcodes (`nb-meta`, `nb-cell`, `param-table`, `bib-list`, `cite-box`) and minimal overrides |
| `notebooks/<case>/` | Manual | Canonical executable `.ipynb` + `meta.yaml` (single source of truth for Example Library) |
| `sphinx_api/` | Manual | Standalone Sphinx configuration reading `../pemfrost/src` read-only |
| `scripts/` | Manual | `hugo.sh`, `sync_upstream.py`, `sync_examples.py`, `check_site.py` |
| `content/en/` | Mixed | English pages (`examples/<case>/index.md` auto-generated from `notebooks/`, others authored) |
| `content/zh-cn/` | Manual | Chinese pages; examples share identical `{{< nb-cell >}}` payloads with English |
| `data/generated/` | Generated | Synced snapshots (`upstream.yaml`, `citation.json`, `references.json`, `params.json`, `presets.json`, `changelog.md`) — committed so GitHub Pages builds remain pure Hugo and self-contained |
| `data/examples/` | Generated | Structured Notebook cell payloads (`<case>.json`) — committed snapshot |
| `static/examples/` | Generated | Compressed WebP figures + downloadable `.ipynb` & `.py` — committed snapshot |
| `static/api/` | Generated | Built English Sphinx `/api/` HTML — committed snapshot |
| `tests/` | Manual | Unit tests for sync pipeline, data contracts, and repository hygiene |
| `.github/workflows/` | Manual | GitHub Pages Hugo deploy workflow (`pages.yml`) and manual cloud upstream sync PR workflow (`sync-upstream.yml`) |
| `public/`, `resources/`, `.venv/`, `sphinx_api/_build/` | Ignored | Local build artifacts; never commit |

---

## 4. Content & Notebook Contracts

1. **Open-Source Alpha Installation Transparency**: `pemfrost` source is public on GitHub (`v0.1.0.dev0`), while PyPI packaging is pending. Installation docs and Colab setup cells install directly from GitHub (`git+https://github.com/JayWillow0/pemfrost.git`) and keep the PyPI install syntax ready for a one-line flip upon PyPI release.
2. **Bilingual Parity**: Every section in `content/en/` has a matching `content/zh-cn/` page (excluding English-only `/api/`). Both languages reference identical `{{< nb-cell >}}` shortcodes for every Example Library case so code, `stdout`, tables, and figures never drift between languages.
3. **No Internal Plan Leaks**: Public pages, examples, and generated data must never expose internal RFC numbers, phase labels (`Phase 1`, `Phase 3`), or `AGENTS.md` references.
4. **Image Optimization**: Web figures in `static/examples/` and `assets/images/` are compressed to WebP (target <= 300 KB per figure where legible) so repository size stays lean and page load stays fast.
5. **External Links**: All external links use HTTPS and open safely with `rel="noopener noreferrer"` when using `target="_blank"`.

---

## 5. Verification Commands

Run from the `pemfrostWeb` repository root:

```bash
.venv/bin/ruff check scripts tests
.venv/bin/pytest -q
.venv/bin/python scripts/sync_upstream.py
./scripts/hugo.sh --gc --minify --panicOnWarning
.venv/bin/python scripts/check_site.py public
```

Visual or layout changes must additionally be checked in a browser across desktop (1440px), mobile (390px), light/dark mode, `en`/`zh-cn` switching, Jupyter cells, KaTeX math, and `/api/`.

---

## 6. Autonomy Boundaries & Git Conventions

- Always ask the maintainer before: deleting files/directories/history, modifying `.env`/tokens/CI workflows, installing global dependencies, running `git push` / `git rebase` / `git reset --hard`, or publishing publicly.
- Default branch: `main`. Conventional Commit prefixes (`feat`, `fix`, `docs`, `style`, `refactor`, `test`, `build`, `ci`, `chore`). One concern per commit.
- Never commit `public/`, `resources/`, `.venv/`, `sphinx_api/_build/`, secrets, or hardcoded local paths.
