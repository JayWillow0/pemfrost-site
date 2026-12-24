"""One-way read-only upstream synchronization pipeline for pemfrostWeb.

Reads metadata, parameter schema, presets, citations, bibliography, changelog,
Sphinx /api/ docs, and Example Library outputs from PEMFROST_REPO (default
``../pemfrost``) without writing a single byte into the upstream repository.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

# Allow running directly via ``python scripts/sync_upstream.py``
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from sync_examples import (
    WEB_ROOT,
    convert_to_webp,
    resolve_upstream_paths,
    sync_all_examples,
)

DATA_GENERATED = WEB_ROOT / "data" / "generated"
STATIC_API_DIR = WEB_ROOT / "static" / "api"
SPHINX_SRC_DIR = WEB_ROOT / "sphinx_api"
SPHINX_BUILD_DIR = SPHINX_SRC_DIR / "_build" / "html"

_INTROSPECT_SNIPPET = r"""
import json
import pemfrost
import pemfrost.micro  # registers micro presets
import pemfrost.physics  # registers physics correlations
from pemfrost.core.registry import list_correlations
from pemfrost.presets import build_default_specs, list_presets, load_preset

specs = build_default_specs()
params_out = []
for key in sorted(specs):
    s = specs[key]
    low, high = s.bounds
    if low is not None and high is not None:
        bounds_str = f"[{low:g}, {high:g}]"
    elif low is not None:
        bounds_str = f">= {low:g}"
    elif high is not None:
        bounds_str = f"<= {high:g}"
    else:
        bounds_str = "—"
    default_val = s.default
    if isinstance(default_val, float):
        default_str = f"{default_val:g}"
    else:
        default_str = str(default_val)
    params_out.append(
        {
            "key": s.key,
            "group": s.key.split(".", 1)[0],
            "unit": s.unit,
            "default": default_str,
            "bounds": bounds_str,
            "source": s.source,
            "tag": s.tag,
            "category": s.category or "",
            "description": s.description,
        }
    )

presets_out = []
for name in list_presets():
    p = load_preset(name)
    is_micro = name in ("cl_standard", "cl_mpl_composite")
    if is_micro:
        desc = (
            f"3D T2 pore-network preset ({p.n_pores} pores, {p.n_throats} throats, "
            f"regions: {', '.join(p.region_names)}, porosity={p.porosity:.3f})."
        )
        presets_out.append(
            {
                "name": name,
                "version": "1",
                "description": desc,
                "is_calibrated": False,
                "calibration_dof": [],
                "tag": "micro",
            }
        )
    else:
        cal_status = str(getattr(p, "calibration_status", "direct_prediction"))
        cal_dofs = list(getattr(p, "calibrated_dofs", ()))
        canonical = str(getattr(p, "name", name))
        desc = str(getattr(p, "description", ""))
        if canonical != name:
            desc = f"Legacy alias of `{canonical}`. {desc}"
        presets_out.append(
            {
                "name": name,
                "version": str(getattr(p, "model_protocol", "macro-v1")),
                "description": desc,
                "is_calibrated": cal_status == "calibrated",
                "calibration_dof": cal_dofs,
                "tag": str(getattr(p, "scope", "macro")),
            }
        )

corrs_out = [{"category": c, "name": n} for c, n in list_correlations()]

print(
    json.dumps(
        {
            "version": pemfrost.__version__,
            "params": params_out,
            "presets": presets_out,
            "correlations": corrs_out,
        },
        ensure_ascii=False,
    )
)
"""


def _git_output(repo: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def _clean_latex_braces(text: str) -> str:
    """Convert minimal BibTeX formatting to clean Unicode/plain text."""
    replacements = {
        r"{\'o}": "ó",
        r"{\'a}": "á",
        r"{\"a}": "ä",
        r"{\"u}": "ü",
        r"{\ss}": "ß",
        r"\&": "&",
        "---": "—",
        "--": "–",
    }
    out = text
    for old, new in replacements.items():
        out = out.replace(old, new)
    out = out.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", out).strip()


def parse_bibtex_file(bib_path: Path) -> list[dict[str, Any]]:
    """Parse ``docs/references.bib`` preserving thematic category headers."""
    text = bib_path.read_text(encoding="utf-8")
    sections: list[tuple[int, str]] = []
    for m in re.finditer(r"^%\s*-{10,}\n%\s*(.+?)\n%\s*-{10,}", text, flags=re.MULTILINE):
        sections.append((m.start(), m.group(1).strip()))

    entries: list[dict[str, Any]] = []
    entry_re = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", flags=re.MULTILINE)
    for m in entry_re.finditer(text):
        etype = m.group(1).lower()
        key = m.group(2).strip()
        start_pos = m.end()
        depth = 1
        pos = start_pos
        while pos < len(text) and depth > 0:
            ch = text[pos]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
            pos += 1
        body = text[start_pos : pos - 1]

        fields: dict[str, str] = {}
        i = 0
        n = len(body)
        while i < n:
            fm = re.match(r"\s*(\w+)\s*=\s*", body[i:])
            if not fm:
                i += 1
                continue
            fname = fm.group(1).lower()
            i += fm.end()
            if i >= n:
                break
            if body[i] == "{":
                d = 1
                j = i + 1
                while j < n and d > 0:
                    if body[j] == "{":
                        d += 1
                    elif body[j] == "}":
                        d -= 1
                    j += 1
                val = body[i + 1 : j - 1]
                i = j
            elif body[i] == '"':
                j = i + 1
                while j < n and body[j] != '"':
                    j += 1
                val = body[i + 1 : j]
                i = j + 1
            else:
                j = i
                while j < n and body[j] not in ",\n":
                    j += 1
                val = body[i:j]
                i = j
            fields[fname] = _clean_latex_braces(val)
            while i < n and body[i] in " ,\t\r\n":
                i += 1

        category = "General References"
        for sec_pos, sec_title in sections:
            if sec_pos < m.start():
                category = sec_title

        doi = fields.get("doi", "")
        entries.append(
            {
                "key": key,
                "type": etype,
                "category": category,
                "author": fields.get("author") or fields.get("editor", ""),
                "title": fields.get("title", ""),
                "venue": fields.get("journal") or fields.get("publisher", ""),
                "volume": fields.get("volume", ""),
                "number": fields.get("number", ""),
                "pages": fields.get("pages", ""),
                "year": fields.get("year", ""),
                "doi": doi,
                "doi_url": f"https://doi.org/{doi}" if doi else "",
                "isbn": fields.get("isbn", ""),
            }
        )
    return entries


def build_citation_payload(cff_path: Path) -> dict[str, Any]:
    """Convert ``CITATION.cff`` to JSON + ready-to-copy BibTeX."""
    cff = yaml.safe_load(cff_path.read_text(encoding="utf-8"))
    authors = cff.get("authors", [])
    author_bib = " and ".join(
        f"{a.get('family-names', '')}, {a.get('given-names', '')}".strip(", ")
        for a in authors
    )
    version = str(cff.get("version", "0.1.0.dev0"))
    repo_url = str(cff.get("repository-code", "https://github.com/JayWillow0/pemfrost"))
    site_url = str(cff.get("url", "https://jaywillow0.github.io/pemfrost-site/"))
    year = dt.datetime.now(dt.UTC).year
    bibtex = (
        f"@software{{pemfrost_{year},\n"
        f"  author  = {{{author_bib}}},\n"
        f"  title   = {{{cff.get('title', 'pemfrost')}}},\n"
        f"  version = {{{version}}},\n"
        f"  year    = {{{year}}},\n"
        f"  license = {{{cff.get('license', 'MIT')}}},\n"
        f"  url     = {{{site_url}}},\n"
        f"  note    = {{Source repository: {repo_url}}}\n"
        f"}}"
    )
    return {
        "title": cff.get("title", "pemfrost"),
        "message": cff.get("message", ""),
        "version": version,
        "license": cff.get("license", "MIT"),
        "authors": authors,
        "repository_code": repo_url,
        "url": site_url,
        "abstract": cff.get("abstract", ""),
        "keywords": cff.get("keywords", []),
        "bibtex": bibtex,
    }


def sync_sphinx_api(pemfrost_repo: Path) -> None:
    """Build strict English Sphinx /api/ HTML into ``static/api/``."""
    sphinx_bin = WEB_ROOT / ".venv" / "bin" / "sphinx-build"
    if not sphinx_bin.is_file():
        raise RuntimeError(f"Missing sphinx-build at {sphinx_bin}")
    if SPHINX_BUILD_DIR.exists():
        shutil.rmtree(SPHINX_BUILD_DIR)
    env = os.environ.copy()
    env["PEMFROST_REPO"] = os.path.relpath(pemfrost_repo, WEB_ROOT)
    subprocess.run(
        [str(sphinx_bin), "-W", "-b", "html", str(SPHINX_SRC_DIR), str(SPHINX_BUILD_DIR)],
        cwd=WEB_ROOT,
        env=env,
        check=True,
    )
    if STATIC_API_DIR.exists():
        shutil.rmtree(STATIC_API_DIR)
    shutil.copytree(
        SPHINX_BUILD_DIR,
        STATIC_API_DIR,
        ignore=shutil.ignore_patterns(".buildinfo", "objects.inv", ".doctrees"),
    )
    print(f"Built Sphinx API reference -> {STATIC_API_DIR.relative_to(WEB_ROOT)}")


def sync_upstream(*, skip_sphinx: bool = False, skip_examples: bool = False, skip_execute: bool = False) -> None:
    """Run full read-only synchronization from upstream ``pemfrost``."""
    pemfrost_repo, pemfrost_py = resolve_upstream_paths()
    if not (pemfrost_repo / "src" / "pemfrost").is_dir():
        raise RuntimeError(f"Upstream pemfrost repo not found at {pemfrost_repo}")

    DATA_GENERATED.mkdir(parents=True, exist_ok=True)

    # 1. Introspect schema, presets, correlations, and version via PEMFROST_PYTHON
    proc = subprocess.run(
        [str(pemfrost_py), "-c", _INTROSPECT_SNIPPET],
        cwd=WEB_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    introspected = json.loads(proc.stdout)
    commit_sha = _git_output(pemfrost_repo, "rev-parse", "HEAD")
    commit_short = _git_output(pemfrost_repo, "rev-parse", "--short", "HEAD")
    commit_date = _git_output(pemfrost_repo, "show", "-s", "--format=%cs", "HEAD")

    upstream_meta = {
        "version": introspected["version"],
        "commit_sha": commit_sha,
        "commit_short": commit_short,
        "commit_date": commit_date,
        "synced_at": dt.datetime.now(dt.UTC).strftime("%Y-%m-%d"),
        "param_count": len(introspected["params"]),
        "preset_count": len(introspected["presets"]),
        "correlation_count": len(introspected["correlations"]),
        "repository_url": "https://github.com/JayWillow0/pemfrost",
    }
    (DATA_GENERATED / "upstream.yaml").write_text(
        yaml.safe_dump(upstream_meta, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    (DATA_GENERATED / "params.json").write_text(
        json.dumps(introspected["params"], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (DATA_GENERATED / "presets.json").write_text(
        json.dumps(introspected["presets"], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (DATA_GENERATED / "correlations.json").write_text(
        json.dumps(introspected["correlations"], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # 2. Citation & Bibliography
    citation = build_citation_payload(pemfrost_repo / "CITATION.cff")
    (DATA_GENERATED / "citation.json").write_text(
        json.dumps(citation, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    refs = parse_bibtex_file(pemfrost_repo / "docs" / "references.bib")
    (DATA_GENERATED / "references.json").write_text(
        json.dumps(refs, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # 3. Changelog snapshot (strip leading H1 so Hugo renders page title cleanly)
    changelog_raw = (pemfrost_repo / "CHANGELOG.md").read_text(encoding="utf-8").strip()
    changelog_body = re.sub(r"^#\s+Changelog\s*\n+", "", changelog_raw, count=1)
    (DATA_GENERATED / "changelog.json").write_text(
        json.dumps({"markdown": changelog_body}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # 4. Architecture diagram -> WebP
    arch_src = pemfrost_repo / "docs" / "source" / "_static" / "pemfrost_architecture.jpeg"
    if arch_src.is_file():
        convert_to_webp(arch_src, WEB_ROOT / "static" / "images" / "pemfrost-architecture.webp", max_width=1800)

    print(
        f"Synced metadata from pemfrost {upstream_meta['version']} ({commit_short}): "
        f"{len(introspected['params'])} params, {len(introspected['presets'])} presets, {len(refs)} refs."
    )

    # 5. Sphinx English /api/
    if not skip_sphinx:
        sync_sphinx_api(pemfrost_repo)

    # 6. Example Library
    if not skip_examples:
        sync_all_examples(skip_execute=skip_execute)


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only sync from upstream pemfrost into pemfrostWeb.")
    parser.add_argument("--skip-sphinx", action="store_true", help="Skip Sphinx /api/ rebuild.")
    parser.add_argument("--skip-examples", action="store_true", help="Skip Example Library sync.")
    parser.add_argument("--skip-execute", action="store_true", help="Reuse cached execute notebook payloads.")
    args = parser.parse_args()
    sync_upstream(
        skip_sphinx=args.skip_sphinx,
        skip_examples=args.skip_examples,
        skip_execute=args.skip_execute,
    )


if __name__ == "__main__":
    main()
