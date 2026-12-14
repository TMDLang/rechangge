"""Re:changge collection, volume, and SEO catalog definitions."""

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
    ("jiaoyu_changgeji", "教育唱歌集（1905）"),
    ("xinxuan_changge_300_1906", "新選學校唱歌三百首・調例附錄（1906）"),
    ("sample_xuetang", "學堂樂歌範例集（1910s）"),
    ("changge_bisai_1933", "唱歌比賽會用歌曲（1933）"),
    ("xingong_changgeji", "心工唱歌集（1937）"),
    ("qingnianjun_geji", "青年軍歌集（1945）"),
]

COLLECTION_TITLES: dict[str, str] = {
    "jiaoyu_changgeji": "《教育唱歌集》",
    "xinxuan_changge_300_1906": "《新選學校唱歌三百首・調例附錄》",
    "sample_xuetang": "《學堂樂歌範例集》",
    "changge_bisai_1933": "《唱歌比賽會用歌曲》",
    "xingong_changgeji": "《心工唱歌集》",
    "qingnianjun_geji": "《青年軍歌集》",
}

VOLUME_TITLES: dict[str, str] = {
    "jiaoyu_changgeji": "訂正四版（曾志忞編，光緒三十一年／1905）",
    "xinxuan_changge_300_1906": "調例附錄 11 首（陌南小學堂編輯部，光緒三十二年／1906）",
    "sample_xuetang": "範例選輯（骨架驗證用）",
    "changge_bisai_1933": "北平市中小學二十二年春季（1933）",
    "xingong_changgeji": "全一冊（原名《學校唱歌集》，1937）",
    "qingnianjun_geji": "青年軍人叢書第十五種（1945）",
}

COLLECTION_VOLUME_TITLES: dict[tuple[str, str], str] = {}

VOLUME_NAV_TITLES: dict[str, str] = {
    "jiaoyu_changgeji": "全一冊",
    "xinxuan_changge_300_1906": "調例附錄",
    "sample_xuetang": "範例選輯",
    "changge_bisai_1933": "全一冊",
    "xingong_changgeji": "全一冊",
    "qingnianjun_geji": "全一冊",
}

# Single-level (flat) collections whose song folders sit directly under docs/<slug>/
SINGLE_LEVEL_COLLECTIONS: set[str] = {
    "jiaoyu_changgeji",
    "xinxuan_changge_300_1906",
    "sample_xuetang",
    "changge_bisai_1933",
    "xingong_changgeji",
    "qingnianjun_geji",
}

BOOK_INFO_IMAGE_DESCRIPTIONS: dict[str, dict[str, str]] = {
    "jiaoyu_changgeji": {
        "P001.jpg": "封面：《訂正四版 教育唱歌集 全》。",
        "P002.jpg": "內封：上海曾志忞編《訂正四版 教育唱歌集 全》，附樂典摘要、教授方法、進行曲（索書號 `MG G633.951 3`）。",
        "P003.jpg": "目次：幼稚園用 8 章、尋常小學用 7 章、高等小學用 6 章、中學用 5 章（共 26 章）。",
        "P062.jpg": "師生參考：〈樂典摘要〉首頁。",
        "P081.jpg": "扉頁題記（Wallon's Warble's Book）。",
        "P082.jpg": "版權頁：光緒三十年四月十五日初版、三十一年九月十五日四版，留學日本東京上海曾志忞編發行，東京並木活版所印刷，上海開明書店總經售。",
        "P083.jpg": "封底。",
    },
    "xinxuan_changge_300_1906": {
        "P001.jpg": "封面：《陌南學堂教科書 新選學校唱歌三百首》，古今圖書局出版。",
        "P002.jpg": "內封：《陌南學堂教科書 新選學校唱歌三百首》，古今圖書局出版。",
        "P003.jpg": "序（首頁）。",
        "P117.jpg": "版權頁：光緒三十二年（1906）十月三日印刷、十一月五日出版，陌南小學堂編輯部編、華商古今圖書局（日本東京神田區）出版、秀光社印刷。",
    },
    "changge_bisai_1933": {
        "P001.jpg": "封面：《北平市中小學二十二年春季唱歌比賽會用歌曲》，中華樂社出版。",
        "P002.jpg": "目錄：全書 5 題共 9 個聲部編制版本（頁 1–15）。",
        "P018.jpg": "廣告頁：中華樂社（王府井大街三五號）中華鋼琴、樂器、唱片、唱機、樂譜與零件。",
        "P019.jpg": "出版書目與版權頁：中華樂社出版音樂書譜目錄；中華民國二十二年五月出版，北平市中小學唱歌比賽會編，中華樂社發行，和濟印書局印刷。",
        "P020.jpg": "封底（中華樂社社徽）。",
    },
    "xingong_changgeji": {
        "P001.jpg": "封面：《心工唱歌集》。",
        "P002.jpg": "吳稚暉先生序（一）。",
        "P003.jpg": "吳稚暉先生序（二，民國十九年八月吳敬恆）／黃今吾（黃自）先生序（一）。",
        "P004.jpg": "黃今吾（黃自）先生序（二）。",
        "P005.jpg": "黃今吾（黃自）先生序（三，民國二十五年冬後學黃自）。",
        "P006.jpg": "沈心工自序（民國二十五年冬）。",
        "P007.jpg": "目錄（一）：第 1–36 首（頁 1–36）。",
        "P008.jpg": "目錄（二）：第 37–82 首（頁 36–68）。",
        "P009.jpg": "樂理附頁：〈各調長音階與鍵盤〉。",
        "P078.jpg": "版權頁：中華民國二十六年三月出版，著者／發行者沈心工，文瑞印書館印，生活書店代售。",
        "P079.jpg": "封底。",
    },
    "qingnianjun_geji": {
        "P001.jpg": "封面：《青年軍人叢書 第十五種 青年軍歌集》，軍事委員會全國知識青年志願從軍編練總監部印行，中華民國三十四年六月。",
        "P002.jpg": "〈青年軍人叢書編輯大意〉（青年軍人叢書編輯委員會，民國三十四年六月一日）。",
        "P003.jpg": "目次（一）：第 1–23 首（頁 1–36）。",
        "P004.jpg": "目次（二）：第 24–40 首（頁 38–65）。",
    },
}

BOOK_INFO_EXTRA_SECTIONS: dict[tuple[str, str], str] = {}
BOOK_INFO_SEO_TEMPLATES: dict[str, str] = {
    "jiaoyu_changgeji": "曾志忞編《教育唱歌集》（訂正四版，光緒三十一年／1905 年東京印刷、上海開明書店發行）原書封面、內封、目次、樂典摘要與版權頁掃描（共 {img_count} 頁）。",
    "xinxuan_changge_300_1906": "陌南小學堂編輯部編《新選學校唱歌三百首》（古今圖書局，光緒三十二年／1906 年出版）原書封面、內封、序言與版權頁掃描（共 {img_count} 頁）。",
    "changge_bisai_1933": "北平市中小學唱歌比賽會編《北平市中小學二十二年春季唱歌比賽會用歌曲》（中華樂社，民國二十二年五月出版）原書封面、目錄、廣告、出版書目、版權頁與封底掃描（共 {img_count} 頁）。",
    "xingong_changgeji": "沈心工著《心工唱歌集》（原名《學校唱歌集》，民國二十六年三月出版）原書封面、吳稚暉序、黃自序、自序、目錄、各調長音階與鍵盤、版權頁與封底掃描（共 {img_count} 頁）。",
    "qingnianjun_geji": "軍事委員會全國知識青年志願從軍編練總監部印行《青年軍歌集》（青年軍人叢書第十五種，民國三十四年六月）封面、編輯大意與目次掃描（共 {img_count} 頁）。",
}

DEFAULT_BOOK_INFO_SEO_TEMPLATE = "收錄近代中國／民國時期{col_title}（{vol_title}）之原書封面、目錄、序言與版權頁掃描檔案（共 {img_count} 頁）。"

DEFAULT_VOLUME_SEO_TEMPLATE = "收錄近代中國／民國時期{col_title}（{vol_title}）全冊 {song_count} 首歌曲之數位樂譜、原書掃描與鋼琴伴奏試聽。"

VOLUME_SEO_TEMPLATES: dict[str, str] = {}
VOLUME_SEO_OVERRIDES: dict[tuple[str, str], str] = {}

VOLUME_NOTES: dict[tuple[str, str], str] = {
    ("jiaoyu_changgeji", "jiaoyu_changgeji"): (
        "《教育唱歌集》為上海曾志忞留學日本東京時所編纂之近代中國最早出版的簡譜學堂樂歌集之一，"
        "初版於光緒三十年（1904）四月，本冊為光緒三十一年（1905）九月訂正四版（東京並木活版所印刷、上海開明書店總經售）。"
        "全書分幼稚園用（8 章）、尋常小學用（7 章）、高等小學用（6 章）與中學用（5 章）共 26 首簡譜歌曲，書末並附樂典摘要、教授方法與 R. C. Miller 風琴進行曲《蜂征曲》（The Bee March）。"
    ),
    ("xinxuan_changge_300_1906", "xinxuan_changge_300_1906"): (
        "《陌南學堂教科書 新選學校唱歌三百首》由陌南小學堂編輯部編纂、華商古今圖書局（日本東京神田區）於光緒三十二年（1906）十一月出版、秀光社印刷。"
        "全書前百頁為無譜純歌詞總集，書末《唱歌三百首調例附錄》（頁 95–104，PDF P105–P114）收錄 **11 首完整簡譜調例**（原書 90° 橫印，本站掃描圖已轉正以便閱讀），"
        "涵蓋清末黃龍旗國歌、黃帝軒轅頌、火燒圓明園國恥歌、自由鐘與唐詩〈涼州詞〉等珍貴早期學堂樂歌；本站僅收錄書末附有完整樂譜之 11 首曲目。"
    ),
    ("sample_xuetang", "sample_xuetang"): (
        "本冊為 **Re:changge** 專案骨架內建之範例歌集，用以驗證 TMD 樂譜轉錄、ABC 五線譜渲染、MP3 音檔生成與 MkDocs 建置流程。"
        "正式開始收錄近代中國／民國時期學堂樂歌與學校唱歌教科書後，可依此格式於 `scripts/song_markdown/catalog.py` 註冊新歌集並移除本範例。"
    ),
    ("changge_bisai_1933", "changge_bisai_1933"): (
        "《北平市中小學二十二年春季唱歌比賽會用歌曲》由北平市中小學唱歌比賽會編、中華樂社於中華民國二十二年（1933）五月出版、和濟印書局印刷。"
        "全書以五線譜附完整鋼琴伴奏與多聲部合唱譜印製，由萍因作詞、配歐美名曲（Kreisler、愛爾蘭民謠、Walter Kittredge、Beethoven、Pietro Mascagni），"
        "依小學獨唱／團唱與中學甲乙組男聲、女聲、混聲團唱及獨唱編列，共收錄 9 個曲目版本。"
    ),
    ("xingong_changgeji", "xingong_changgeji"): (
        "《心工唱歌集》（原名《學校唱歌集》）為沈心工自光緒二十九年（1903）起於南洋公學附屬小學編創之學堂樂歌增訂合集，"
        "於民國二十六年（1937）三月由沈心工自印發行、文瑞印書館印刷、生活書店代售，前有吳稚暉序、黃今吾（黃自）序與著者自序，"
        "全書共收錄 82 首單聲部五線譜歌曲（上海圖書館藏本，索書號 `A541 212 0015 2099B`）。"
    ),
    ("qingnianjun_geji", "qingnianjun_geji"): (
        "《青年軍歌集》（青年軍人叢書第十五種）於中華民國三十四年（1945）六月由軍事委員會全國知識青年志願從軍編練總監部印行，"
        "全書以簡譜印製，共收錄 40 首曲目，涵蓋中華民國國歌、國旗歌、二戰同盟國國歌、各軍校／軍種及青年遠征軍師團歌、抗戰愛國與激勵歌曲。"
    ),
}

VOLUME_BLOCKQUOTES = VOLUME_NOTES
VOLUME_EXTRA_LINKS: dict[tuple[str, str], list[tuple[str, str]]] = {}
VOLUME_EXTRA_SECTIONS: dict[tuple[str, str], str] = {}

FLAT_TABLE_FIRST_COL: dict[str, str] = {
    "jiaoyu_changgeji": "曲次",
    "xinxuan_changge_300_1906": "調例",
    "sample_xuetang": "曲次",
    "changge_bisai_1933": "曲次",
    "xingong_changgeji": "曲次",
    "qingnianjun_geji": "曲次",
}

FLAT_NUMBER_FORMATTERS: dict[str, Callable[[str, list[str]], str]] = {
    "jiaoyu_changgeji": lambda _, parts: (
        "附錄" if parts[0] == "27" else (f"第 {int(parts[0])} 章" if parts[0].isdigit() else parts[0])
    ),
    "xinxuan_changge_300_1906": lambda _, parts: (
        f"調例 {int(parts[0])}" if parts[0].isdigit() else parts[0]
    ),
    "sample_xuetang": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "changge_bisai_1933": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "xingong_changgeji": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "qingnianjun_geji": lambda _, parts: (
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


def classify_song_section(
    col_slug: str, vol_slug: str, folder_name: str
) -> tuple[int, str, str]:
    """Return (section_order, section_name, display_number) for a song folder."""
    parts = folder_name.split("_")
    formatter = FLAT_NUMBER_FORMATTERS.get(col_slug)
    if formatter is not None:
        return (0, "", formatter(folder_name, parts))
    num = (
        f"第 {int(parts[0])} 首"
        if parts and parts[0].isdigit()
        else (parts[0] if parts else "")
    )
    return (0, "", num)
