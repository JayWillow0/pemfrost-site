"""Static site verification checks for built pemfrostWeb HTML output."""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

WEB_ROOT = Path(__file__).resolve().parents[1]
BASE_PREFIX = "/pemfrost-site"

REQUIRED_PAGES = [
    "index.html",
    "zh-cn/index.html",
    "docs/index.html",
    "docs/installation/index.html",
    "docs/quickstart/index.html",
    "docs/architecture/index.html",
    "docs/parameters-and-presets/index.html",
    "zh-cn/docs/index.html",
    "zh-cn/docs/installation/index.html",
    "zh-cn/docs/quickstart/index.html",
    "zh-cn/docs/architecture/index.html",
    "zh-cn/docs/parameters-and-presets/index.html",
    "examples/index.html",
    "zh-cn/examples/index.html",
    "references/index.html",
    "zh-cn/references/index.html",
    "changelog/index.html",
    "zh-cn/changelog/index.html",
    "api/index.html",
    "api/modules/core.html",
    "api/modules/physics.html",
    "api/modules/macro.html",
    "api/modules/micro.html",
    "api/modules/bridge.html",
]

ABS_PATH_PATTERNS = [
    re.compile(r"/Users/[A-Za-z0-9_.-]+"),
    re.compile(r"/home/[A-Za-z0-9_.-]+"),
]


class _AssetLinkExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.images: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "a" and attr_map.get("href"):
            self.links.append(attr_map["href"] or "")
        elif tag == "img" and attr_map.get("src"):
            self.images.append(attr_map["src"] or "")


def _resolve_local_target(public_dir: Path, page_path: Path, raw_url: str) -> Path | None:
    if not raw_url or raw_url.startswith(("#", "mailto:", "javascript:", "data:")):
        return None
    parsed = urlparse(raw_url)
    if parsed.scheme in ("http", "https"):
        return None
    path_str = unquote(parsed.path)
    if not path_str:
        return None
    if path_str.startswith(BASE_PREFIX + "/"):
        rel = path_str[len(BASE_PREFIX) + 1 :]
        candidate = public_dir / rel
    elif path_str == BASE_PREFIX:
        candidate = public_dir / "index.html"
    elif path_str.startswith("/"):
        candidate = public_dir / path_str.lstrip("/")
    else:
        candidate = (page_path.parent / path_str).resolve()
    if candidate.is_dir():
        return candidate / "index.html"
    return candidate


def check_site(public_dir: Path) -> list[str]:
    """Validate built static site under ``public_dir`` and return a list of errors."""
    errors: list[str] = []
    if not public_dir.is_dir():
        return [f"Built output directory not found: {public_dir}"]

    # 1. Required pages & Sphinx /api/ mount
    for rel in REQUIRED_PAGES:
        if not (public_dir / rel).is_file():
            errors.append(f"Missing required built page: {rel}")

    # 2. All Example Library cases present in both EN and ZH-CN
    catalog_path = WEB_ROOT / "data" / "generated" / "examples_catalog.json"
    if not catalog_path.is_file():
        errors.append("Missing data/generated/examples_catalog.json")
    else:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        for item in catalog:
            slug = item["slug"]
            for rel in (f"examples/{slug}/index.html", f"zh-cn/examples/{slug}/index.html"):
                p = public_dir / rel
                if not p.is_file():
                    errors.append(f"Missing built example page: {rel}")
                else:
                    html = p.read_text(encoding="utf-8", errors="ignore")
                    if "Missing cell" in html or "Missing notebook metadata" in html:
                        errors.append(f"Broken nb-cell/nb-meta shortcode in {rel}")

    # 3. Validate internal links, images, and zero local path leaks on Hugo pages
    for html_file in sorted(public_dir.rglob("*.html")):
        rel = html_file.relative_to(public_dir)
        # Skip internal Sphinx generated source views for abs-path check only? No, check all!
        text = html_file.read_text(encoding="utf-8", errors="ignore")
        for pat in ABS_PATH_PATTERNS:
            m = pat.search(text)
            if m:
                errors.append(f"Hardcoded local path '{m.group(0)}' leaked into {rel}")
                break

        # Skip heavy Sphinx internal cross-links; validate all Hextra pages thoroughly
        if rel.parts and rel.parts[0] == "api":
            continue

        parser = _AssetLinkExtractor()
        parser.feed(text)
        for img_src in parser.images:
            target = _resolve_local_target(public_dir, html_file, img_src)
            if target is not None and not target.is_file():
                errors.append(f"Broken image '{img_src}' referenced in {rel}")

        for href in parser.links:
            target = _resolve_local_target(public_dir, html_file, href)
            if target is not None and not target.exists():
                errors.append(f"Broken internal link '{href}' referenced in {rel}")

    return errors


def main() -> None:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else (WEB_ROOT / "public")
    errors = check_site(target.resolve())
    if errors:
        print(f"Site verification FAILED with {len(errors)} error(s):", file=sys.stderr)
        for err in errors[:40]:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)
    print(f"Site verification PASSED for {target} (0 errors).")


if __name__ == "__main__":
    main()
