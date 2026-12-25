"""Synchronize Example Library notebooks and cached visualization artifacts for pemfrostWeb.

Reads canonical notebooks from ``notebooks/<slug>/`` and optional read-only artifacts from
``PEMFROST_REPO`` (default ``../pemfrost``). Executes ``mode: execute`` notebooks via
``PEMFROST_PYTHON`` (default ``../pemfrost/.venv/bin/python``) in an isolated temp directory,
never writing to the upstream repository.
"""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import nbformat
import yaml
from PIL import Image

WEB_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS_DIR = WEB_ROOT / "notebooks"
DATA_EXAMPLES_DIR = WEB_ROOT / "data" / "examples"
STATIC_EXAMPLES_DIR = WEB_ROOT / "static" / "examples"
CONTENT_EN_EXAMPLES_DIR = WEB_ROOT / "content" / "en" / "examples"
SITE_REPO_SLUG = "JayWillow0/pemfrost-site"
UPSTREAM_GIT_URL = "https://github.com/JayWillow0/pemfrost.git"

_CELL_RUNNER_SCRIPT = r"""
import contextlib
import io
import json
import os
import sys
import traceback
from pathlib import Path

os.environ["MPLBACKEND"] = "Agg"

payload_path = Path(sys.argv[1])
out_dir = Path(sys.argv[2])
result_path = Path(sys.argv[3])
out_dir.mkdir(parents=True, exist_ok=True)

cells = json.loads(payload_path.read_text(encoding="utf-8"))

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except Exception:
    plt = None

ns: dict[str, object] = {"__name__": "__main__"}
results = []

for idx, cell in enumerate(cells, start=1):
    cell_id = cell["id"]
    code = cell["code"]
    fig_paths: list[str] = []
    fig_counter = [0]

    def _capture_open_figures() -> None:
        if plt is None:
            return
        for num in list(plt.get_fignums()):
            fig = plt.figure(num)
            fig_counter[0] += 1
            png_path = out_dir / f"{cell_id}_fig{fig_counter[0]}.png"
            fig.savefig(png_path, dpi=160, bbox_inches="tight")
            fig_paths.append(str(png_path))
            plt.close(fig)

    if plt is not None:
        plt.show = lambda *args, **kwargs: _capture_open_figures()

    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
            exec(compile(code, f"<cell:{cell_id}>", "exec"), ns)
        _capture_open_figures()
    except Exception:
        traceback.print_exc(file=stderr_buf)
        results.append(
            {
                "id": cell_id,
                "index": idx,
                "ok": False,
                "stdout": stdout_buf.getvalue(),
                "stderr": stderr_buf.getvalue(),
                "figures": fig_paths,
            }
        )
        result_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
        sys.exit(1)

    results.append(
        {
            "id": cell_id,
            "index": idx,
            "ok": True,
            "stdout": stdout_buf.getvalue(),
            "stderr": stderr_buf.getvalue(),
            "figures": fig_paths,
        }
    )

result_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
"""


def resolve_upstream_paths() -> tuple[Path, Path]:
    """Resolve read-only upstream ``pemfrost`` repo and Python executable."""
    repo = (WEB_ROOT / os.environ.get("PEMFROST_REPO", "../pemfrost")).resolve()
    py_env = os.environ.get("PEMFROST_PYTHON")
    py = (WEB_ROOT / py_env).resolve() if py_env else (repo / ".venv" / "bin" / "python")
    return repo, py


def sha256_file(path: Path) -> str:
    """Return first 16 hex chars of file SHA-256 digest."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def convert_to_webp(src_png: Path, dst_webp: Path, *, max_width: int = 1800, quality: int = 86) -> dict[str, int]:
    """Convert PNG/JPEG figure to crisp WebP resized to at most ``max_width`` pixels."""
    dst_webp.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src_png) as img:
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")
        w, h = img.size
        if w > max_width:
            new_h = max(1, round(h * (max_width / w)))
            img = img.resize((max_width, new_h), Image.Resampling.LANCZOS)
            w, h = img.size
        img.save(dst_webp, format="WEBP", quality=quality, method=6)
    return {"width": w, "height": h, "bytes": dst_webp.stat().st_size}


def parse_csv_table(csv_path: Path, max_rows: int = 24) -> dict[str, Any]:
    """Read a CSV metrics file into a structured table dict."""
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)
    if not rows:
        return {"headers": [], "rows": [], "truncated": False}
    headers = rows[0]
    body = rows[1:]
    truncated = len(body) > max_rows
    formatted_rows: list[list[str]] = []
    for row in body[:max_rows]:
        fmt_row: list[str] = []
        for val in row:
            try:
                num = float(val)
                if num == 0.0:
                    fmt_row.append("0")
                elif abs(num) >= 1e4 or (0 < abs(num) < 1e-3):
                    fmt_row.append(f"{num:.3e}")
                elif abs(num - round(num)) < 1e-9 and abs(num) < 1e6:
                    fmt_row.append(str(round(num)))
                else:
                    fmt_row.append(f"{num:.4g}")
            except ValueError:
                fmt_row.append(val)
        formatted_rows.append(fmt_row)
    return {"headers": headers, "rows": formatted_rows, "truncated": truncated}


def export_script_from_notebook(nb: nbformat.NotebookNode, meta: dict[str, Any]) -> str:
    """Create a clean standalone Python script from notebook code cells."""
    lines = [
        f'"""{meta["title_en"]} — pemfrost Example Library ({meta["level"]}).',
        "",
        f'{meta["summary_en"]}',
        '"""',
        "",
    ]
    for idx, cell in enumerate(nb.cells, start=1):
        if cell.cell_type == "code":
            lines.append(f"# %% Cell {idx}")
            lines.append(cell.source.rstrip())
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def generate_english_page(slug: str, meta: dict[str, Any], nb: nbformat.NotebookNode) -> str:
    """Auto-generate ``content/en/examples/<slug>/index.md`` from canonical notebook."""
    fm = {
        "title": meta["title_en"],
        "linkTitle": meta.get("short_title_en", meta["title_en"]),
        "description": meta["summary_en"],
        "weight": int(meta["weight"]),
        "math": bool(meta.get("math", True)),
        "editURL": f"https://github.com/{SITE_REPO_SLUG}/blob/main/notebooks/{slug}/notebook.ipynb",
        "params": {
            "level": meta["level"],
            "level_label": meta["level_label_en"],
            "extra": meta["extra"],
            "runtime": meta["runtime"],
            "thumbnail": meta["thumbnail"],
            "mode": meta["mode"],
        },
    }
    fm_yaml = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True).strip()
    parts = [
        "---",
        fm_yaml,
        "---",
        "",
        f'{{{{< nb-meta case="{slug}" >}}}}',
        "",
    ]
    code_idx = 0
    for cell in nb.cells:
        if cell.cell_type == "markdown":
            text = cell.source.strip()
            if text:
                parts.append(text)
                parts.append("")
        elif cell.cell_type == "code":
            code_idx += 1
            cid = cell.get("metadata", {}).get("pemfrost_web", {}).get("id") or f"c{code_idx}"
            parts.append(f'{{{{< nb-cell case="{slug}" cell="{cid}" >}}}}')
            parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def _run_execute_notebook(
    slug: str,
    meta: dict[str, Any],
    nb: nbformat.NotebookNode,
    pemfrost_py: Path,
    static_case_dir: Path,
) -> tuple[dict[str, Any], nbformat.NotebookNode]:
    """Execute all code cells of ``nb`` using ``pemfrost_py`` in an isolated temp dir."""
    if not pemfrost_py.is_file():
        raise RuntimeError(f"PEMFROST_PYTHON not found at {pemfrost_py}")

    code_cells: list[dict[str, str]] = []
    code_nb_cells: list[tuple[str, nbformat.NotebookNode]] = []
    code_idx = 0
    for cell in nb.cells:
        if cell.cell_type == "code":
            code_idx += 1
            cid = cell.get("metadata", {}).get("pemfrost_web", {}).get("id") or f"c{code_idx}"
            code_cells.append({"id": cid, "code": cell.source})
            code_nb_cells.append((cid, cell))

    with tempfile.TemporaryDirectory(prefix=f"pemfrost_nb_{slug}_") as tmp_str:
        tmp = Path(tmp_str)
        runner_py = tmp / "runner.py"
        payload_json = tmp / "cells.json"
        result_json = tmp / "results.json"
        figs_dir = tmp / "figs"
        work_dir = tmp / "work"
        work_dir.mkdir()

        runner_py.write_text(_CELL_RUNNER_SCRIPT, encoding="utf-8")
        payload_json.write_text(json.dumps(code_cells, indent=2), encoding="utf-8")

        proc = subprocess.run(
            [str(pemfrost_py), str(runner_py), str(payload_json), str(figs_dir), str(result_json)],
            cwd=work_dir,
            capture_output=True,
            text=True,
            check=False,
            timeout=180,
        )
        if proc.returncode != 0:
            err_detail = result_json.read_text(encoding="utf-8") if result_json.is_file() else ""
            raise RuntimeError(
                f"Notebook execution failed for '{slug}' (rc={proc.returncode}):\n"
                f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}\nRESULTS:\n{err_detail}"
            )
        exec_results = json.loads(result_json.read_text(encoding="utf-8"))

        cells_data: dict[str, Any] = {}
        out_nb = nbformat.from_dict(json.loads(nbformat.writes(nb)))
        out_code_cells = [c for c in out_nb.cells if c.cell_type == "code"]

        for res, (cid, orig_cell), out_cell in zip(exec_results, code_nb_cells, out_code_cells, strict=True):
            cmeta = orig_cell.get("metadata", {}).get("pemfrost_web", {})
            captions_en = cmeta.get("captions_en", [])
            captions_zh = cmeta.get("captions_zh", [])
            fig_entries: list[dict[str, Any]] = []
            nb_outputs: list[nbformat.NotebookNode] = []

            stdout_text = res["stdout"].rstrip()
            if stdout_text:
                nb_outputs.append(
                    nbformat.v4.new_output(
                        output_type="stream",
                        name="stdout",
                        text=stdout_text + "\n",
                    )
                )

            for f_idx, png_str in enumerate(res["figures"], start=1):
                png_path = Path(png_str)
                webp_name = cmeta.get("figure_names", [None] * f_idx)[f_idx - 1] if len(cmeta.get("figure_names", [])) >= f_idx else f"{cid}_fig{f_idx}.webp"
                webp_path = static_case_dir / webp_name
                img_info = convert_to_webp(png_path, webp_path)
                cap_en = captions_en[f_idx - 1] if len(captions_en) >= f_idx else f"{meta['title_en']} — Figure {f_idx}"
                cap_zh = captions_zh[f_idx - 1] if len(captions_zh) >= f_idx else f"{meta['title_zh']} — 图 {f_idx}"
                fig_entries.append(
                    {
                        "src": f"examples/{slug}/{webp_name}",
                        "width": img_info["width"],
                        "height": img_info["height"],
                        "caption_en": cap_en,
                        "caption_zh": cap_zh,
                    }
                )
                b64 = base64.b64encode(png_path.read_bytes()).decode("ascii")
                nb_outputs.append(
                    nbformat.v4.new_output(
                        output_type="display_data",
                        data={"image/png": b64, "text/plain": [f"<Figure: {webp_name}>"]},
                        metadata={},
                    )
                )

            out_cell.execution_count = res["index"]
            out_cell.outputs = nb_outputs

            cells_data[cid] = {
                "id": cid,
                "index": res["index"],
                "code": orig_cell.source.rstrip(),
                "stdout": stdout_text,
                "table": None,
                "figures": fig_entries,
            }

    return cells_data, out_nb


def _run_cached_artifact_notebook(
    slug: str,
    meta: dict[str, Any],
    nb: nbformat.NotebookNode,
    pemfrost_repo: Path,
    static_case_dir: Path,
) -> tuple[dict[str, Any], nbformat.NotebookNode, dict[str, str]]:
    """Sync precomputed PNG figures and metrics CSVs read-only from ``pemfrost_repo``."""
    artifact_hashes: dict[str, str] = {}
    fig_registry: dict[str, dict[str, Any]] = {}
    csv_registry: dict[str, dict[str, Any]] = {}

    for art in meta.get("artifacts", []):
        src = pemfrost_repo / art["source"]
        if not src.is_file():
            raise FileNotFoundError(f"Missing upstream artifact for '{slug}': {src}")
        target_name = art["target"]
        dst = static_case_dir / target_name
        img_info = convert_to_webp(src, dst)
        artifact_hashes[target_name] = sha256_file(src)
        fig_registry[target_name] = {
            "src": f"examples/{slug}/{target_name}",
            "width": img_info["width"],
            "height": img_info["height"],
            "caption_en": art.get("caption_en", target_name),
            "caption_zh": art.get("caption_zh", art.get("caption_en", target_name)),
            "source_rel": art["source"],
        }

    for tbl in meta.get("csv_tables", []):
        src = pemfrost_repo / tbl["source"]
        if not src.is_file():
            raise FileNotFoundError(f"Missing upstream CSV for '{slug}': {src}")
        artifact_hashes[tbl["id"]] = sha256_file(src)
        parsed = parse_csv_table(src, max_rows=int(tbl.get("max_rows", 20)))
        parsed["title_en"] = tbl.get("title_en", tbl["id"])
        parsed["title_zh"] = tbl.get("title_zh", tbl.get("title_en", tbl["id"]))
        parsed["source_rel"] = tbl["source"]
        csv_registry[tbl["id"]] = parsed

    out_nb = nbformat.from_dict(json.loads(nbformat.writes(nb)))
    cells_data: dict[str, Any] = {}
    code_idx = 0
    for orig_cell, out_cell in zip(nb.cells, out_nb.cells, strict=True):
        if orig_cell.cell_type != "code":
            continue
        code_idx += 1
        cmeta = orig_cell.get("metadata", {}).get("pemfrost_web", {})
        cid = cmeta.get("id") or f"c{code_idx}"
        stdout_text = str(cmeta.get("stdout", "")).rstrip()
        fig_entries = [fig_registry[name] for name in cmeta.get("figures", [])]
        table_data = csv_registry[cmeta["csv_table"]] if cmeta.get("csv_table") else None

        nb_outputs: list[nbformat.NotebookNode] = []
        if stdout_text:
            nb_outputs.append(
                nbformat.v4.new_output(output_type="stream", name="stdout", text=stdout_text + "\n")
            )
        out_cell.execution_count = code_idx
        out_cell.outputs = nb_outputs

        cells_data[cid] = {
            "id": cid,
            "index": code_idx,
            "code": orig_cell.source.rstrip(),
            "stdout": stdout_text,
            "table": table_data,
            "figures": fig_entries,
        }

    return cells_data, out_nb, artifact_hashes


def _inject_colab_setup_cell(nb: nbformat.NotebookNode, meta: dict[str, Any]) -> nbformat.NotebookNode:
    """Prepend a Colab-only guarded install cell for downloadable executable notebooks."""
    extra_spec = str(meta.get("extra", ""))
    pkg_spec = (
        f"pemfrost[macro] @ git+{UPSTREAM_GIT_URL}"
        if "macro" in extra_spec
        else f"pemfrost @ git+{UPSTREAM_GIT_URL}"
    )
    setup_code = (
        "# Auto-install pemfrost when opened in Google Colab (skipped automatically in local environments)\n"
        "import sys\n"
        'if "google.colab" in sys.modules:\n'
        f'    !pip install -q "{pkg_spec}" matplotlib\n'
    )
    cloned = nbformat.from_dict(json.loads(nbformat.writes(nb)))
    cloned.cells.insert(0, nbformat.v4.new_code_cell(setup_code, metadata={"pemfrost_colab_setup": True}))
    return cloned


def sync_all_examples(*, skip_execute: bool = False) -> list[dict[str, Any]]:
    """Synchronize all Example Library notebooks into ``data/examples``, ``static/examples``, and EN pages."""
    pemfrost_repo, pemfrost_py = resolve_upstream_paths()
    DATA_EXAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    STATIC_EXAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    CONTENT_EN_EXAMPLES_DIR.mkdir(parents=True, exist_ok=True)

    case_dirs = sorted(p for p in NOTEBOOKS_DIR.iterdir() if p.is_dir() and (p / "meta.yaml").is_file())
    catalog: list[dict[str, Any]] = []

    for case_dir in case_dirs:
        meta = yaml.safe_load((case_dir / "meta.yaml").read_text(encoding="utf-8"))
        slug = meta["slug"]
        nb = nbformat.read(case_dir / "notebook.ipynb", as_version=4)
        mode = meta["mode"]

        static_case_dir = STATIC_EXAMPLES_DIR / slug
        data_json_path = DATA_EXAMPLES_DIR / f"{slug}.json"

        if mode == "execute" and skip_execute and data_json_path.is_file():
            existing = json.loads(data_json_path.read_text(encoding="utf-8"))
            cells_data = existing["cells"]
            artifact_hashes = existing.get("artifact_hashes", {})
            out_nb = nb
        else:
            if static_case_dir.exists():
                shutil.rmtree(static_case_dir)
            static_case_dir.mkdir(parents=True, exist_ok=True)
            artifact_hashes = {}
            if mode == "execute":
                print(f"  [execute] {slug} ...")
                cells_data, out_nb = _run_execute_notebook(slug, meta, nb, pemfrost_py, static_case_dir)
            elif mode == "cached_artifact":
                print(f"  [cached ] {slug} ...")
                cells_data, out_nb, artifact_hashes = _run_cached_artifact_notebook(
                    slug, meta, nb, pemfrost_repo, static_case_dir
                )
            else:
                raise ValueError(f"Unsupported example mode '{mode}' in {case_dir / 'meta.yaml'}")

            # Write downloadable .ipynb (with guarded Colab setup cell for execute cases) and .py
            export_nb = _inject_colab_setup_cell(out_nb, meta) if mode == "execute" else out_nb
            nbformat.write(export_nb, static_case_dir / f"{slug}.ipynb")
            (static_case_dir / f"{slug}.py").write_text(
                export_script_from_notebook(nb, meta), encoding="utf-8"
            )

        colab_url = (
            f"https://colab.research.google.com/github/{SITE_REPO_SLUG}/blob/main/static/examples/{slug}/{slug}.ipynb"
            if mode == "execute"
            else None
        )

        payload = {
            "slug": slug,
            "meta": meta,
            "notebook_download": f"examples/{slug}/{slug}.ipynb",
            "script_download": f"examples/{slug}/{slug}.py",
            "colab_url": colab_url,
            "thumbnail_src": f"examples/{slug}/{meta['thumbnail']}",
            "artifact_hashes": artifact_hashes,
            "cells": cells_data,
        }
        data_json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        # Auto-generate English page from canonical notebook
        en_case_dir = CONTENT_EN_EXAMPLES_DIR / slug
        en_case_dir.mkdir(parents=True, exist_ok=True)
        (en_case_dir / "index.md").write_text(generate_english_page(slug, meta, nb), encoding="utf-8")

        catalog.append(
            {
                "slug": slug,
                "level": meta["level"],
                "level_label_en": meta["level_label_en"],
                "level_label_zh": meta["level_label_zh"],
                "title_en": meta["title_en"],
                "title_zh": meta["title_zh"],
                "summary_en": meta["summary_en"],
                "summary_zh": meta["summary_zh"],
                "extra": meta["extra"],
                "runtime": meta["runtime"],
                "mode": mode,
                "weight": int(meta["weight"]),
                "thumbnail_src": f"examples/{slug}/{meta['thumbnail']}",
            }
        )

    catalog.sort(key=lambda item: item["weight"])
    catalog_path = WEB_ROOT / "data" / "generated" / "examples_catalog.json"
    catalog_path.parent.mkdir(parents=True, exist_ok=True)
    catalog_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return catalog


def main() -> None:
    parser = argparse.ArgumentParser(description="Synchronize pemfrostWeb Example Library.")
    parser.add_argument("--skip-execute", action="store_true", help="Reuse cached execute payloads if present.")
    args = parser.parse_args()
    catalog = sync_all_examples(skip_execute=args.skip_execute)
    print(f"Synced {len(catalog)} Example Library cases.")


if __name__ == "__main__":
    main()
