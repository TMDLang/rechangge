"""Site-wide navigation (mkdocs.yml) and song index JSON generator for Re:chànggē."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .catalog import (
    COLLECTION_ORDER,
    COLLECTION_TITLES,
    NAV_COLLECTION_GROUPS,
    SINGLE_LEVEL_COLLECTIONS,
    get_volume_nav_title,
)
from .tmd_parser import parse_metadata
from .utils import choose_main_tmd, natural_sort_key

MKDOCS_CONFIG_HEADER = """site_name: Re:chànggē — 民國歌謠重建
site_description: Re:chànggē 是 TMD 電腦音樂語言的非官方子計畫，運用 AI 協助重建清末民初至民國時期學堂樂歌與中小學唱歌教科書的音樂史，提供原版掃描、五線譜、純文字 TMD 樂譜與合成伴奏／歌聲試聽。
site_author: TMD Contributors
site_url: https://tmdlang.github.io/rechangge/
copyright: Released under the MIT License. In memory of Chen, Chih-Han / aguai (阿怪, 1974–2019)
repo_name: TMDLang/rechangge
repo_url: https://github.com/TMDLang/rechangge

theme:
  name: material
  custom_dir: overrides
  language: zh-Hant
  palette:
    # Light mode
    - media: "(prefers-color-scheme: light)"
      scheme: default
      primary: white
      accent: indigo
      toggle:
        icon: material/brightness-7
        name: 切換為深色模式
    # Dark mode
    - media: "(prefers-color-scheme: dark)"
      scheme: slate
      primary: black
      accent: indigo
      toggle:
        icon: material/brightness-4
        name: 切換為淺色模式
  features:
    - navigation.instant
    - navigation.tracking
    - navigation.top
    - navigation.prune
    - search.suggest
    - search.highlight
    - content.code.copy

plugins:
  - search:
      lang:
        - zh
        - en
      separator: '[\\s\\-\\.、，。／（）「」『』【】・]+'

markdown_extensions:
  - meta
  - admonition
  - pymdownx.details
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format
        - name: abc
          class: abc
          format: !!python/name:pymdownx.superfences.fence_code_format
  - pymdownx.highlight:
      anchor_linenums: true
      line_spans: __span
      pygments_lang_class: true
  - pymdownx.inlinehilite
  - pymdownx.snippets
  - pymdownx.tabbed:
      alternate_style: true
  - pymdownx.tasklist:
      custom_checkbox: true
  - attr_list
  - md_in_html
  - tables
  - toc:
      permalink: true

extra_css:
  - stylesheets/extra.css

extra_javascript:
  - https://cdn.jsdelivr.net/npm/abcjs@6.4.4/dist/abcjs-basic-min.js
  - javascripts/abc-render.js
  - javascripts/audio-analytics.js

nav:
  - 首頁: index.md
  - 史料來源: sources.md
"""

COLLECTION_EXTRA_NAV_ITEMS: dict[str, list[tuple[str, str]]] = {}


def _yaml_quote(text: str) -> str:
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _try_main_tmd(song_dir: Path) -> Path | None:
    try:
        return choose_main_tmd(song_dir)
    except RuntimeError:
        return None


def _song_nav_entry(song_dir: Path, docs_dir: Path) -> tuple[str, str] | None:
    main_tmd = _try_main_tmd(song_dir)
    if not main_tmd:
        return None
    title, _, _, _ = parse_metadata(main_tmd.read_text(encoding="utf-8"))
    title = title or song_dir.name
    prefix = song_dir.name.split("_")[0]
    label = f"{prefix} {title}" if prefix.isdigit() else title
    rel_md = (song_dir / "index.md").relative_to(docs_dir).as_posix()
    return (label, rel_md)


def write_song_index_json(docs_dir: Path) -> Path:
    """Write a lightweight docs/data/songs.json manifest of all songs."""
    docs_dir = docs_dir.resolve()
    entries: list[dict[str, Any]] = []
    for col_slug, _ in COLLECTION_ORDER:
        col_dir = docs_dir / col_slug
        if not col_dir.is_dir():
            continue
        if col_slug in SINGLE_LEVEL_COLLECTIONS:
            vol_dirs = [(col_slug, col_dir)]
        else:
            vol_dirs = [
                (d.name, d)
                for d in sorted(
                    col_dir.iterdir(), key=lambda p: natural_sort_key(p.name)
                )
                if d.is_dir() and not d.name.startswith(".") and d.name != "0_book_info"
            ]
        for vol_slug, vol_dir in vol_dirs:
            for item in sorted(
                vol_dir.iterdir(), key=lambda p: natural_sort_key(p.name)
            ):
                if (
                    not item.is_dir()
                    or item.name in ("0_book_info",)
                    or item.name.startswith(".")
                ):
                    continue
                main_tmd = _try_main_tmd(item)
                if not main_tmd:
                    continue
                title, _, _, score_info = parse_metadata(
                    main_tmd.read_text(encoding="utf-8")
                )
                entries.append(
                    {
                        "id": item.relative_to(docs_dir).as_posix(),
                        "title": title or item.name,
                        "collection": col_slug,
                        "collection_title": COLLECTION_TITLES.get(col_slug, col_slug),
                        "volume": vol_slug,
                        "key": score_info.get("key", ""),
                        "meter": score_info.get("meter", ""),
                        "tempo": score_info.get("tempo", ""),
                        "url": item.relative_to(docs_dir).as_posix() + "/",
                    }
                )
    out = docs_dir / "data" / "songs.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(
            {"total": len(entries), "songs": entries}, ensure_ascii=False, indent=2
        )
        + "\n",
        encoding="utf-8",
    )
    return out


def update_site_indexes_and_mkdocs(docs_dir: Path, mkdocs_path: Path) -> None:
    """Regenerate mkdocs.yml nav: and docs/data/songs.json from docs/."""
    docs_dir = docs_dir.resolve()
    write_song_index_json(docs_dir)

    lines: list[str] = [MKDOCS_CONFIG_HEADER.rstrip()]
    active_nav_group: str | None = None

    for col_slug, col_nav_title in COLLECTION_ORDER:
        col_dir = docs_dir / col_slug
        if not col_dir.is_dir():
            continue

        group_title = NAV_COLLECTION_GROUPS.get(col_slug)

        if col_slug in SINGLE_LEVEL_COLLECTIONS:
            if group_title:
                if active_nav_group != group_title:
                    lines.append(f"  - {group_title}:")
                    active_nav_group = group_title
                sub_label = get_volume_nav_title(col_slug, col_slug)
                lines.append(f"      - {sub_label}:")
                item_indent = "          "
            else:
                active_nav_group = None
                lines.append(f"  - {col_nav_title}:")
                item_indent = "      "

            if (col_dir / "index.md").is_file():
                lines.append(f"{item_indent}- 總覽: {col_slug}/index.md")
            if (col_dir / "0_book_info" / "index.md").is_file():
                lines.append(
                    f"{item_indent}- 書訊與掃描頁: {col_slug}/0_book_info/index.md"
                )
            for extra_title, extra_path in COLLECTION_EXTRA_NAV_ITEMS.get(col_slug, []):
                lines.append(f"{item_indent}- {_yaml_quote(extra_title)}: {extra_path}")
            for item in sorted(
                col_dir.iterdir(), key=lambda p: natural_sort_key(p.name)
            ):
                if (
                    not item.is_dir()
                    or item.name == "0_book_info"
                    or item.name.startswith(".")
                ):
                    continue
                entry = _song_nav_entry(item, docs_dir)
                if entry:
                    lines.append(f"{item_indent}- {_yaml_quote(entry[0])}: {entry[1]}")
        else:
            active_nav_group = None
            vol_dirs = [
                d
                for d in sorted(
                    col_dir.iterdir(), key=lambda p: natural_sort_key(p.name)
                )
                if d.is_dir() and not d.name.startswith(".") and d.name != "0_book_info"
            ]
            if not vol_dirs:
                continue
            lines.append(f"  - {col_nav_title}:")
            for extra_title, extra_path in COLLECTION_EXTRA_NAV_ITEMS.get(col_slug, []):
                lines.append(f"      - {_yaml_quote(extra_title)}: {extra_path}")
            for vol_dir in vol_dirs:
                vol_label = get_volume_nav_title(col_slug, vol_dir.name)
                lines.append(f"      - {vol_label}:")
                if (vol_dir / "index.md").is_file():
                    rel = (vol_dir / "index.md").relative_to(docs_dir).as_posix()
                    lines.append(f"          - 總覽: {rel}")
                if (vol_dir / "0_book_info" / "index.md").is_file():
                    rel = (
                        (vol_dir / "0_book_info" / "index.md")
                        .relative_to(docs_dir)
                        .as_posix()
                    )
                    lines.append(f"          - 書訊與掃描頁: {rel}")
                for item in sorted(
                    vol_dir.iterdir(), key=lambda p: natural_sort_key(p.name)
                ):
                    if (
                        not item.is_dir()
                        or item.name == "0_book_info"
                        or item.name.startswith(".")
                    ):
                        continue
                    entry = _song_nav_entry(item, docs_dir)
                    if entry:
                        lines.append(f"          - {_yaml_quote(entry[0])}: {entry[1]}")

    mkdocs_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[網站導覽] 已更新：{mkdocs_path}")
