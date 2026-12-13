"""Re:Changge collection, volume, and SEO catalog definitions."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DOCS_ROOT = REPO_ROOT / "docs"
DUPLICATE_INDEX_JSON = DOCS_ROOT / "duplicate_songs.json"
DUPLICATE_INDEX_MD = DOCS_ROOT / "duplicate_songs.md"

# ---------------------------------------------------------------------------
# Collection & Volume registry
# Add new songbooks here in chronological order.
# ---------------------------------------------------------------------------

COLLECTION_ORDER: list[tuple[str, str]] = [
    ("sample_xuetang", "學堂樂歌範例集（1910s）"),
]

COLLECTION_TITLES: dict[str, str] = {
    "sample_xuetang": "《學堂樂歌範例集》",
}

VOLUME_TITLES: dict[str, str] = {
    "sample_xuetang": "範例選輯（骨架驗證用）",
}

COLLECTION_VOLUME_TITLES: dict[tuple[str, str], str] = {}

VOLUME_NAV_TITLES: dict[str, str] = {
    "sample_xuetang": "範例選輯",
}

# Single-level (flat) collections whose song folders sit directly under docs/<slug>/
SINGLE_LEVEL_COLLECTIONS: set[str] = {
    "sample_xuetang",
}

BOOK_INFO_IMAGE_DESCRIPTIONS: dict[str, str] = {
    "sample_xuetang": "近代中國／民國時期學堂樂歌與學校唱歌教材書訊與原書掃描頁（共 {img_count} 頁）。",
}

BOOK_INFO_EXTRA_SECTIONS: dict[tuple[str, str], str] = {}
BOOK_INFO_SEO_TEMPLATES: dict[str, str] = {}

DEFAULT_BOOK_INFO_SEO_TEMPLATE = (
    "收錄近代中國／民國時期{col_title}（{vol_title}）之原書封面、目錄、序言與版權頁掃描檔案（共 {img_count} 頁）。"
)

DEFAULT_VOLUME_SEO_TEMPLATE = (
    "收錄近代中國／民國時期{col_title}（{vol_title}）全冊 {song_count} 首歌曲之數位樂譜、原書掃描與鋼琴伴奏試聽。"
)

VOLUME_SEO_TEMPLATES: dict[str, str] = {}
VOLUME_SEO_OVERRIDES: dict[tuple[str, str], str] = {}

VOLUME_NOTES: dict[tuple[str, str], str] = {
    ("sample_xuetang", "sample_xuetang"): (
        "本冊為 **Re:Changge** 專案骨架內建之範例歌集，用以驗證 TMD 樂譜轉錄、ABC 五線譜渲染、MP3 音檔生成與 MkDocs 建置流程。"
        "正式開始收錄近代中國／民國時期學堂樂歌與學校唱歌教科書後，可依此格式於 `scripts/song_markdown/catalog.py` 註冊新歌集並移除本範例。"
    ),
}

VOLUME_BLOCKQUOTES = VOLUME_NOTES
VOLUME_EXTRA_LINKS: dict[tuple[str, str], list[tuple[str, str]]] = {}
VOLUME_EXTRA_SECTIONS: dict[tuple[str, str], str] = {}

FLAT_TABLE_FIRST_COL: dict[str, str] = {
    "sample_xuetang": "曲次",
}

FLAT_NUMBER_FORMATTERS: dict[str, Callable[[str, list[str]], str]] = {
    "sample_xuetang": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
}


def resolve_col_and_vol(folder: Path) -> tuple[str, str]:
    """Resolve (collection_slug, volume_slug) from a folder inside docs/."""
    rel = folder.resolve().relative_to(DOCS_ROOT.resolve())
    parts = rel.parts
    if not parts:
        return ("", "")
    col = parts[0]
    if col in SINGLE_LEVEL_COLLECTIONS:
        return (col, col)
    if len(parts) >= 2:
        return (col, parts[1])
    return (col, col)


def get_volume_title(col_slug: str, vol_slug: str) -> str:
    return COLLECTION_VOLUME_TITLES.get(
        (col_slug, vol_slug), VOLUME_TITLES.get(vol_slug, vol_slug)
    )


def get_volume_nav_title(col_slug: str, vol_slug: str) -> str:
    return VOLUME_NAV_TITLES.get(vol_slug, get_volume_title(col_slug, vol_slug))


def classify_song_section(col_slug: str, vol_slug: str, folder_name: str) -> tuple[int, str, str]:
    """Return (section_order, section_name, display_number) for a song folder."""
    parts = folder_name.split("_")
    formatter = FLAT_NUMBER_FORMATTERS.get(col_slug)
    if formatter is not None:
        return (0, "", formatter(folder_name, parts))
    num = f"第 {int(parts[0])} 首" if parts and parts[0].isdigit() else (parts[0] if parts else "")
    return (0, "", num)
