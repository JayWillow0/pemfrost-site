"""Repository hygiene, bilingual parity, and data contract tests for pemfrostWeb."""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

WEB_ROOT = Path(__file__).resolve().parents[1]

ABS_PATH_PATTERNS = [
    re.compile(r"/Users/[A-Za-z0-9_.-]+"),
    re.compile(r"/home/[A-Za-z0-9_.-]+"),
]

INTERNAL_LEAK_PATTERNS = [
    re.compile(r"\bRFC-\d+\b", re.IGNORECASE),
    re.compile(r"architecture_rfc", re.IGNORECASE),
    re.compile(r"\bPhase\s+[0-9][A-Z]?\b"),
]

NB_CELL_RE = re.compile(r'\{\{<\s*nb-cell\s+case="([^"]+)"\s+cell="([^"]+)"\s*>\}\}')


def _tracked_source_files() -> list[Path]:
    files: list[Path] = []
    for rel in ("hugo.yaml", "requirements.txt", "scripts", "sphinx_api", "layouts", "assets", "content", "notebooks"):
        p = WEB_ROOT / rel
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            for child in p.rglob("*"):
                if child.is_file() and child.suffix in {".py", ".md", ".yaml", ".yml", ".html", ".css", ".rst", ".ipynb", ".sh"}:
                    files.append(child)
    return files


def test_no_hardcoded_absolute_paths_in_repo() -> None:
    """No machine-specific absolute paths may exist in tracked project files."""
    violations: list[str] = []
    for path in _tracked_source_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pat in ABS_PATH_PATTERNS:
            m = pat.search(text)
            if m:
                violations.append(f"{path.relative_to(WEB_ROOT)}: {m.group(0)}")
    assert not violations, "Hardcoded local paths found:\n" + "\n".join(violations)


def test_no_internal_plan_leaks_in_public_content() -> None:
    """Public Hugo content and generated data must not expose internal RFC or Phase labels."""
    violations: list[str] = []
    for root in (WEB_ROOT / "content", WEB_ROOT / "data"):
        if not root.is_dir():
            continue
        for child in root.rglob("*"):
            if child.is_file() and child.suffix in {".md", ".json", ".yaml"}:
                text = child.read_text(encoding="utf-8", errors="ignore")
                for pat in INTERNAL_LEAK_PATTERNS:
                    m = pat.search(text)
                    if m:
                        violations.append(f"{child.relative_to(WEB_ROOT)}: {m.group(0)}")
    assert not violations, "Internal plan leaks found:\n" + "\n".join(violations)


def test_upstream_generated_snapshots_present_and_valid() -> None:
    """Synced upstream metadata, schema, presets, bibliography, and citation snapshots exist."""
    up = yaml.safe_load((WEB_ROOT / "data" / "generated" / "upstream.yaml").read_text(encoding="utf-8"))
    assert up["version"]
    assert len(up["commit_short"]) >= 7
    assert up["param_count"] >= 80
    assert up["preset_count"] >= 8

    params = json.loads((WEB_ROOT / "data" / "generated" / "params.json").read_text(encoding="utf-8"))
    assert len(params) == up["param_count"]

    presets = json.loads((WEB_ROOT / "data" / "generated" / "presets.json").read_text(encoding="utf-8"))
    preset_names = [p["name"] for p in presets]
    assert len(preset_names) == len(set(preset_names)), f"Duplicate preset rows: {preset_names}"

    refs = json.loads((WEB_ROOT / "data" / "generated" / "references.json").read_text(encoding="utf-8"))
    assert len(refs) >= 20

    cite = json.loads((WEB_ROOT / "data" / "generated" / "citation.json").read_text(encoding="utf-8"))
    assert "@software{" in cite["bibtex"]

    assert (WEB_ROOT / "static" / "api" / "index.html").is_file()


def test_example_library_bilingual_cell_parity() -> None:
    """Every Example Library case has matching EN and ZH-CN pages referencing valid cell IDs."""
    catalog = json.loads((WEB_ROOT / "data" / "generated" / "examples_catalog.json").read_text(encoding="utf-8"))
    notebook_cases = [
        p.name for p in (WEB_ROOT / "notebooks").iterdir() if p.is_dir() and (p / "meta.yaml").is_file()
    ]
    assert len(catalog) == len(notebook_cases) >= 13

    for item in catalog:
        slug = item["slug"]
        payload_path = WEB_ROOT / "data" / "examples" / f"{slug}.json"
        assert payload_path.is_file(), f"Missing data payload for {slug}"
        payload = json.loads(payload_path.read_text(encoding="utf-8"))
        valid_cells = set(payload["cells"].keys())
        assert valid_cells, f"No code cells found in {slug}"

        # Verify thumbnail & downloadable artifacts exist in static/
        assert (WEB_ROOT / "static" / payload["thumbnail_src"]).is_file(), f"Missing thumbnail for {slug}"
        nb_file = WEB_ROOT / "static" / payload["notebook_download"]
        assert nb_file.is_file(), f"Missing .ipynb for {slug}"
        assert (WEB_ROOT / "static" / payload["script_download"]).is_file(), f"Missing .py for {slug}"

        if item["mode"] == "execute":
            assert payload.get("colab_url", "").startswith(
                "https://colab.research.google.com/github/JayWillow0/pemfrost-site/blob/main/static/examples/"
            ), f"Missing or invalid colab_url for execute case {slug}"
            nb_json = json.loads(nb_file.read_text(encoding="utf-8"))
            assert nb_json["cells"][0].get("metadata", {}).get("pemfrost_colab_setup") is True
            assert "google.colab" in "".join(nb_json["cells"][0]["source"])
        else:
            assert payload.get("colab_url") is None

        en_text = (WEB_ROOT / "content" / "en" / "examples" / slug / "index.md").read_text(encoding="utf-8")
        assert f"notebooks/{slug}/notebook.ipynb" in en_text, f"Missing notebook editURL in EN {slug}"
        zh_text = (WEB_ROOT / "content" / "zh-cn" / "examples" / slug / "index.md").read_text(encoding="utf-8")

        en_cells = [(c, cid) for c, cid in NB_CELL_RE.findall(en_text)]
        zh_cells = [(c, cid) for c, cid in NB_CELL_RE.findall(zh_text)]
        assert en_cells == zh_cells, f"EN/ZH cell mismatch in {slug}: {en_cells} vs {zh_cells}"
        for c, cid in en_cells:
            assert c == slug
            assert cid in valid_cells
