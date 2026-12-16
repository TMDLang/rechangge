"""Re:chànggē collection, volume, and SEO catalog definitions."""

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
    ("changge_1912_lijiang", "唱歌・麗江萬松氏手抄本（1912）"),
    ("minguo_changgeji_1", "民國唱歌集 第一集（1913）"),
    ("minguo_changgeji_2", "民國唱歌集 第二集（1913）"),
    ("minguo_changgeji_3", "民國唱歌集 第三集（1913）"),
    ("minguo_changgeji_4", "民國唱歌集 第四集（1913）"),
    ("xinfa_guoyu_changgeji_1", "新法國語唱歌集 第一冊（1920）"),
    ("xinfa_guoyu_changgeji_2", "新法國語唱歌集 第二冊（1920）"),
    ("xiaoxuesheng_changgeji_1930", "小學生唱歌集（1930）"),
    ("changge_bisai_1933", "唱歌比賽會用歌曲（1933）"),
    ("qingliang_geji_1936", "清涼歌集（1936）"),
    ("xingong_changgeji", "心工唱歌集（1937）"),
    ("dazhong_jiuwang_1937", "大眾救亡歌集（1937）"),
    ("qingnianjun_geji", "青年軍歌集（1945）"),
]

COLLECTION_TITLES: dict[str, str] = {
    "jiaoyu_changgeji": "《教育唱歌集》",
    "xinxuan_changge_300_1906": "《新選學校唱歌三百首》",
    "changge_1912_lijiang": "《唱歌》",
    "minguo_changgeji_1": "《民國唱歌集》",
    "minguo_changgeji_2": "《民國唱歌集》",
    "minguo_changgeji_3": "《民國唱歌集》",
    "minguo_changgeji_4": "《民國唱歌集》",
    "xinfa_guoyu_changgeji_1": "《新法國語唱歌集》",
    "xinfa_guoyu_changgeji_2": "《新法國語唱歌集》",
    "xiaoxuesheng_changgeji_1930": "《小學生唱歌集》",
    "changge_bisai_1933": "《唱歌比賽會用歌曲》",
    "qingliang_geji_1936": "《清涼歌集》",
    "xingong_changgeji": "《心工唱歌集》",
    "dazhong_jiuwang_1937": "《大眾救亡歌集》",
    "qingnianjun_geji": "《青年軍歌集》",
}

VOLUME_TITLES: dict[str, str] = {
    "jiaoyu_changgeji": "訂正四版（曾志忞編，光緒三十一年／1905）",
    "xinxuan_changge_300_1906": "調例附錄（陌南小學堂編輯部，光緒三十二年／1906）",
    "changge_1912_lijiang": "手抄本全一冊（萬松氏置，中國紀元年季春月／1912，麗江古城區圖書館藏）",
    "minguo_changgeji_1": "第一集（沈慶鴻編纂、胡君復校訂，上海商務印書館，1913）",
    "minguo_changgeji_2": "第二集（沈慶鴻編纂、胡君復校訂，上海商務印書館，1913）",
    "minguo_changgeji_3": "第三集・女學校適用（沈慶鴻編纂、胡君復校訂，上海商務印書館，1913）",
    "minguo_changgeji_4": "第四集・遊戲軍隊社會適用（沈慶鴻編纂、胡君復校訂，上海商務印書館，1913）",
    "xinfa_guoyu_changgeji_1": "第一冊（松江王崇杞編纂、武進莊俞校訂，上海商務印書館，1920）",
    "xinfa_guoyu_changgeji_2": "第二冊（松江王崇杞編纂、武進莊俞校訂，上海商務印書館，1920）",
    "xiaoxuesheng_changgeji_1930": "全一冊（錢君匋、陳嘯空合編，上海北新書局，1930 初版／1935 三版）",
    "changge_bisai_1933": "北平市中小學二十二年春季（1933）",
    "qingliang_geji_1936": "全一冊（弘一法師作歌，劉質平等作曲，1936）",
    "xingong_changgeji": "全一冊（原名《學校唱歌集》，1937）",
    "dazhong_jiuwang_1937": "全一冊（俞樹連編著，七七社發行、上海聯益書局總經售，1937）",
    "qingnianjun_geji": "青年軍人叢書第十五種（1945）",
}

COLLECTION_VOLUME_TITLES: dict[tuple[str, str], str] = {}

VOLUME_NAV_TITLES: dict[str, str] = {
    "jiaoyu_changgeji": "全一冊",
    "xinxuan_changge_300_1906": "調例附錄",
    "changge_1912_lijiang": "手抄本",
    "minguo_changgeji_1": "第一集",
    "minguo_changgeji_2": "第二集",
    "minguo_changgeji_3": "第三集",
    "minguo_changgeji_4": "第四集",
    "xinfa_guoyu_changgeji_1": "第一冊",
    "xinfa_guoyu_changgeji_2": "第二冊",
    "xiaoxuesheng_changgeji_1930": "全一冊",
    "changge_bisai_1933": "全一冊",
    "qingliang_geji_1936": "全一冊",
    "xingong_changgeji": "全一冊",
    "dazhong_jiuwang_1937": "全一冊",
    "qingnianjun_geji": "全一冊",
}

# Single-level (flat) collections whose song folders sit directly under docs/<slug>/
SINGLE_LEVEL_COLLECTIONS: set[str] = {
    "jiaoyu_changgeji",
    "xinxuan_changge_300_1906",
    "changge_1912_lijiang",
    "minguo_changgeji_1",
    "minguo_changgeji_2",
    "minguo_changgeji_3",
    "minguo_changgeji_4",
    "xinfa_guoyu_changgeji_1",
    "xinfa_guoyu_changgeji_2",
    "xiaoxuesheng_changgeji_1930",
    "changge_bisai_1933",
    "qingliang_geji_1936",
    "xingong_changgeji",
    "dazhong_jiuwang_1937",
    "qingnianjun_geji",
}

# Optional nav grouping: map a flat collection slug to a shared parent folder
# title in mkdocs.yml nav: (without changing on-disk paths or URLs).
NAV_COLLECTION_GROUPS: dict[str, str] = {
    "minguo_changgeji_1": "民國唱歌集（1913）",
    "minguo_changgeji_2": "民國唱歌集（1913）",
    "minguo_changgeji_3": "民國唱歌集（1913）",
    "minguo_changgeji_4": "民國唱歌集（1913）",
    "xinfa_guoyu_changgeji_1": "新法國語唱歌集（1920）",
    "xinfa_guoyu_changgeji_2": "新法國語唱歌集（1920）",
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
    "minguo_changgeji_1": {
        "P001.jpg": "封面：《民國唱歌集 第一編》，上海商務印書館發行。",
        "P002.jpg": "封底（商務印書館社徽）。",
        "P003.jpg": "目次：《民國唱歌集 第一集》（小學校、中學校、師範學校適用），全冊 30 首。",
        "P076.jpg": "版權頁與廣告：《民國唱歌集四集》（Republican Song Book），編纂者沈慶鴻（沈心工）、校訂者胡君復，上海商務印書館發行。",
    },
    "minguo_changgeji_2": {
        "P001.jpg": "封面：《民國唱歌集 第二編》，上海商務印書館發行（國家圖書館藏本彩掃）。",
        "P002.jpg": "國家圖書館藏書登錄卡（登錄號 `001756888`）。",
        "P003.jpg": "目次：《民國唱歌集 第二集》（小學校、中學校、師範學校適用），全冊 20 首。",
        "P066.jpg": "版權頁與兒童用書廣告：中華民國二年一月初版、三年五月五版，《民國唱歌集四集》第二集，編纂者沈慶鴻、校訂者胡君復，上海商務印書館發行。",
        "P067.jpg": "封底（商務印書館社徽）。",
    },
    "minguo_changgeji_3": {
        "P001.jpg": "封面：《民國唱歌集 第三編》，上海商務印書館發行。",
        "P002.jpg": "目次：《民國唱歌集 第三集》（女學校適用，北平特別市中山圖書館藏書章），全冊 21 首。",
        "P065.jpg": "版權頁與少年讀本廣告：中華民國二年五月再版，《民國唱歌集四集》第三集，編纂者沈慶鴻、校訂者胡君復，上海商務印書館發行。",
        "P066.jpg": "封底（商務印書館社徽）。",
    },
    "minguo_changgeji_4": {
        "P001.jpg": "封面：《民國唱歌集 第四編》，上海商務印書館發行。",
        "P002.jpg": "目次：《民國唱歌集 第四集》（遊戲適用 9 首、軍隊適用 4 首、社會適用 8 首，北平特別市中山圖書館藏書章），全冊 21 首。",
        "P064.jpg": "封底與館藏編號（`341103`）。",
    },
    "xinfa_guoyu_changgeji_1": {
        "P001.jpg": "封面：《新法國語唱歌集 第一冊》（國民學校用），上海商務印書館印行。",
        "P002.jpg": "目錄：含編纂大意、教學順序、進行曲、發音練習曲、正譜簡譜對照與樂歌 20 首。",
        "P003.jpg": "〈編纂的大意〉首頁（說明全套四冊採白話文、注音字母與五線正譜）。",
        "P008.jpg": "〈進行曲一〉（HINOMARU—FLAG MARCH）風琴／鋼琴譜。",
        "P015.jpg": "〈發音練習曲〉五線譜。",
        "P018.jpg": "〈正譜音符和簡譜音符的對照〉圖表。",
        "P062.jpg": "版權頁：中華民國九年（1920）九月初版，《新法國語唱歌集四冊》第一冊（New Method School Songs in Pai Hua and Phonetic Script），松江王崇杞編纂、武進莊俞校訂，商務印書館發行。",
        "P063.jpg": "封底與館藏印記。",
    },
    "xinfa_guoyu_changgeji_2": {
        "P001.jpg": "封面：《新法國語唱歌集 第二冊》（國民學校用），上海商務印書館印行。",
        "P002.jpg": "目錄：含第二學年教學順序、進行曲、發音練習曲與口形圖、音階練習曲、正譜簡譜對照與樂歌 20 首。",
        "P003.jpg": "〈第二學年的教學順序〉首頁。",
        "P006.jpg": "〈進行曲一〉大譜表。",
        "P015.jpg": "〈口形圖〉（A、E、I、O、U 母音發音剖面與口型示意圖）。",
        "P020.jpg": "〈正譜和簡譜的對照〉（C 調鍵盤與高低音譜對照表）。",
        "P066.jpg": "版權頁：中華民國九年（1920）十月初版，《新法國語唱歌集四冊》第二冊，松江王崇杞編纂、武進莊俞校訂，商務印書館發行。",
        "P067.jpg": "封底（商務印書館社徽）。",
    },
    "xiaoxuesheng_changgeji_1930": {
        "P002.jpg": "封面：《小學生唱歌集》，錢君匋、陳嘯空合編（錢君匋經典紅藍幾何 Art Deco 裝幀設計）。",
        "P004.jpg": "內封：《小學生唱歌集》，錢君匋、陳嘯空合編，上海北新書局印行（臺灣省圖書館藏書章）。",
        "P005.jpg": "版權頁：1930 年 8 月初版、1935 年 9 月三版，每冊實價三角。",
        "P006.jpg": "目次：全冊正文頁 1–49，收錄 59 首白話兒童歌曲（目次頁 37 誤植為「回家 四季歌」，正文實為單曲〈田家四季歌〉）。",
        "P057.jpg": "臺灣省圖書館借書卡與書袋（登記號 `4608`、類碼 `784 To`）。",
    },
    "changge_bisai_1933": {
        "P001.jpg": "封面：《北平市中小學二十二年春季唱歌比賽會用歌曲》，中華樂社出版。",
        "P002.jpg": "目錄：全書 5 題共 9 個聲部編制版本（頁 1–15）。",
        "P018.jpg": "廣告頁：中華樂社（王府井大街三五號）中華鋼琴、樂器、唱片、唱機、樂譜與零件。",
        "P019.jpg": "出版書目與版權頁：中華樂社出版音樂書譜目錄；中華民國二十二年五月出版，北平市中小學唱歌比賽會編，中華樂社發行，和濟印書局印刷。",
        "P020.jpg": "封底（中華樂社社徽）。",
    },
    "qingliang_geji_1936": {
        "P001.jpg": "篆書封面：《清涼歌集》，釋弘一撰。",
        "P002.jpg": "內封：《清涼歌集》，作歌者：弘一法師；作曲者：劉質平、俞紋棠、潘伯英、徐希一、唐學詠；開明書店印行。",
        "P003.jpg": "弘一上人肖像。",
        "P004.jpg": "夏丏尊〈清涼歌集序〉（民國二十五年八月）。",
        "P005.jpg": "目次：清涼歌、山色歌、花香歌、世夢歌、觀心歌、觀心四部合唱、釋弘一書清涼歌集歌詞、清涼歌述恉。",
        "P051.jpg": "開明書店音樂書目廣告（劉質平、豐子愷、吳夢非等編著）。",
        "P052.jpg": "版權頁：民國廿五年（1936）十月初版，作歌者弘一法師、作曲者劉質平等，上海開明書店發行，美成印刷公司印刷。",
        "P053.jpg": "封底（開明書店社徽）。",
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
    "dazhong_jiuwang_1937": {
        "P001.jpg": "封面：《大眾救亡歌集（附全面抗戰）》，總經售處上海聯益書局。",
        "P002.jpg": "目錄：《大眾救亡歌曲集》全冊 36 首曲目總目（頁 1–38）。",
        "P041.jpg": "版權頁：編著人俞樹連、發行者七七社、總經售處上海聯益書局（西安中山大街三八三號），每冊實價壹角，中華民國二十六年十一月初版。",
        "P042.jpg": "封底（附早期讀者英文手寫練習與圖書館印記）。",
    },
    "changge_1912_lijiang": {
        "P001.jpg": "封面：《唱歌》，右題「中國紀元年季春月」，左署「萬松氏置」，附朱文藏印與麗江古城區圖書館「天雨流芳」數位典藏浮水印。",
        "P004.jpg": "〈簡譜略說〉（一）：（1）音名及音階（天干丙丁戊己庚甲乙對應 1–7 與五個八度音階表）、（2）音符（普通音符與附點音符）。",
        "P005.jpg": "〈簡譜略說〉（二）：普通音符五種（全音符至十六分音符）、附點音符三種與時值換算式、（3）休止符定義。",
        "P006.jpg": "〈簡譜略說〉（三）：（甲）普通休止符五種（全休止符至十六分休止符之記號與拍數）。",
        "P012.jpg": "〈樂典・第一章 譜表〉（一）：第一節「譜表成與位置」（五線譜線與間之構成與自下而上命名圖解）。",
        "P013.jpg": "〈樂典・第一章 譜表〉（二）：第二節「譜表上下之位置」（上加間／下加間與上加線／下加線之圖解與呼法）。",
        "P021.jpg": "封底（線裝宣紙原貌）。",
    },
}

BOOK_INFO_EXTRA_SECTIONS: dict[tuple[str, str], str] = {}
BOOK_INFO_SEO_TEMPLATES: dict[str, str] = {
    "jiaoyu_changgeji": "曾志忞編《教育唱歌集》（訂正四版，光緒三十一年／1905 年東京印刷、上海開明書店發行）原書封面、內封、目次、樂典摘要與版權頁掃描（共 {img_count} 頁）。",
    "xinxuan_changge_300_1906": "陌南小學堂編輯部編《新選學校唱歌三百首》（古今圖書局，光緒三十二年／1906 年出版）原書封面、內封、序言與版權頁掃描（共 {img_count} 頁）。",
    "changge_1912_lijiang": "民國元年（1912）麗江萬松氏毛筆手抄本《唱歌》（麗江古城區圖書館藏）封面、〈簡譜略說〉、〈樂典・第一章 譜表〉與封底掃描（共 {img_count} 頁）。",
    "minguo_changgeji_1": "沈慶鴻（沈心工）編纂、胡君復校訂《民國唱歌集 第一集》（上海商務印書館，1913 年初版）原書彩色封面、目次、廣告與版權頁掃描（共 {img_count} 頁）。",
    "minguo_changgeji_2": "沈慶鴻（沈心工）編纂、胡君復校訂《民國唱歌集 第二集》（上海商務印書館，民國二年一月初版、三年五月五版，國家圖書館藏本）原書彩色封面、藏書卡、目次、版權頁與封底掃描（共 {img_count} 頁）。",
    "minguo_changgeji_3": "沈慶鴻（沈心工）編纂、胡君復校訂《民國唱歌集 第三集（女學校適用）》（上海商務印書館，民國二年五月再版）原書封面、目次、版權頁與封底掃描（共 {img_count} 頁）。",
    "minguo_changgeji_4": "沈慶鴻（沈心工）編纂、胡君復校訂《民國唱歌集 第四集（遊戲・軍隊・社會適用）》（上海商務印書館，1913 年初版）原書封面、目次與封底掃描（共 {img_count} 頁）。",
    "xinfa_guoyu_changgeji_1": "王崇杞編纂、莊俞校訂《新法國語唱歌集 第一冊》（上海商務印書館，民國九年九月初版）原書封面、目錄、編纂大意、進行曲、發音練習曲、正譜簡譜對照與版權頁掃描（共 {img_count} 頁）。",
    "xinfa_guoyu_changgeji_2": "王崇杞編纂、莊俞校訂《新法國語唱歌集 第二冊》（上海商務印書館，民國九年十月初版）原書封面、目錄、教學順序、進行曲、發音口形圖、正譜簡譜對照與版權頁掃描（共 {img_count} 頁）。",
    "xiaoxuesheng_changgeji_1930": "錢君匋、陳嘯空合編《小學生唱歌集》（上海北新書局，1930 年 8 月初版、1935 年 9 月三版，國立臺灣圖書館藏本）原書紅藍幾何封面、內封、版權頁、目次與臺灣省圖書館借書卡掃描（共 {img_count} 頁）。",
    "changge_bisai_1933": "北平市中小學唱歌比賽會編《北平市中小學二十二年春季唱歌比賽會用歌曲》（中華樂社，民國二十二年五月出版）原書封面、目錄、廣告、出版書目、版權頁與封底掃描（共 {img_count} 頁）。",
    "qingliang_geji_1936": "弘一法師作歌、劉質平等作曲《清涼歌集》（開明書店，民國二十五年十月初版）原書篆書封面、弘一上人肖像、夏丏尊序、目次、書目廣告與版權頁掃描（共 {img_count} 頁）。",
    "xingong_changgeji": "沈心工著《心工唱歌集》（原名《學校唱歌集》，民國二十六年三月出版）原書封面、吳稚暉序、黃自序、自序、目錄、各調長音階與鍵盤、版權頁與封底掃描（共 {img_count} 頁）。",
    "dazhong_jiuwang_1937": "俞樹連編著《大眾救亡歌集（附全面抗戰）》（七七社發行、上海聯益書局總經售，民國二十六年十一月初版）原書封面、目錄、版權頁與封底掃描（共 {img_count} 頁）。",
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
    ("changge_1912_lijiang", "changge_1912_lijiang"): (
        "《唱歌》為中華民國元年季春月（1912 年農曆三月）雲南麗江「萬松氏」以毛筆書於宣紙線裝冊頁之珍貴學堂樂歌手抄本（麗江古城區圖書館數位典藏，`NAXI-1491571038844438`），全冊共 21 頁。"
        "內含 **15 首完整數字簡譜歌曲**（多採天干記調如丙調、丁調、庚調、變乙調，間亦兼用西洋字母調名）、1 首無譜歌詞〈顯親歌〉，以及〈簡譜略說〉、〈樂典・第一章 譜表〉兩篇樂理手抄筆記。"
        "選曲橫跨清末民初學堂樂歌經典（〈上學〉、〈陸軍〉、〈遠足〉、〈採蓮〉、〈黃帝歌〉、〈進兮歌〉、〈行軍歌〉、〈自治〉、〈摘選日本西鄉女士送兄詩〉）、辛亥光復初期共和新歌（〈國歌〉、〈歡送北伐〉、〈提燈慶祝會〉），"
        "並獨見極具雲南邊疆危機意識的在地名作〈滇危〉（詠滇越鐵路、礦山約與滇緬界），見證民國肇建之初西南邊陲學堂音樂教育的真實面貌。"
    ),
    ("minguo_changgeji_1", "minguo_changgeji_1"): (
        "《民國唱歌集 第一集》（Republican Song Book）由沈慶鴻（沈心工）編纂、胡君復校訂，上海商務印書館於民國初年（1913 年初版）發行，供小學校、中學校與師範學校適用。"
        "全冊採橫開本單聲部簡譜印製，共收錄 30 首歌曲（含書末兩首不同曲調之〈鬪蟋蟀〉），各曲並附詳盡多段歌詞、曲源與教學解說。"
    ),
    ("minguo_changgeji_2", "minguo_changgeji_2"): (
        "《民國唱歌集 第二集》（Republican Song Books）由沈慶鴻（沈心工）編纂、胡君復校訂，上海商務印書館於中華民國二年（1913）一月初版（本冊為國家圖書館藏民國三年五月五版），供小學校、中學校與師範學校適用。"
        "全冊共收錄 20 首簡譜歌曲，涵蓋傳統詩歌（〈四時讀書樂〉）、共和公民教育（〈自立〉、〈自由〉、〈公德〉、〈共和國民〉、〈慶祝共和〉）、地理懷古長篇組歌（〈十八省〉18 段、〈西湖十景〉10 段、〈金陵懷古〉12 段）與天文物理科學歌（〈地球〉、〈八大行星〉、〈月界旅行〉、〈日月食〉、〈磁石〉）。"
    ),
    ("minguo_changgeji_3", "minguo_changgeji_3"): (
        "《民國唱歌集 第三集》（女學校適用）由沈慶鴻（沈心工）編纂、胡君復校訂，上海商務印書館於中華民國二年（1913）五月再版，專供女子學校唱歌教學使用。"
        "全冊共收錄 21 首簡譜歌曲，涵蓋女子求學與日常生活（〈好姊姊〉、〈勸學〉、〈新搖籃〉、〈數學遊戲〉、〈地圖手巾〉、〈采茶歌〉）、跳舞用曲與三部和聲原譜（〈四時樂遊〉、〈雛鳳〉），以及近代中國女權與歷史女傑歌詠（〈女學生訓〉、〈中國女傑〉18 段、〈女界鐘〉、〈女著作〉、〈婦人從軍〉、〈赤十字會〉）。"
    ),
    ("minguo_changgeji_4", "minguo_changgeji_4"): (
        "《民國唱歌集 第四集》由沈慶鴻（沈心工）編纂、胡君復校訂，上海商務印書館於民國初年（1913）發行，分為「遊戲適用」（9 首，附隊形圖解與演習規則）、「軍隊適用」（4 首，含三部和聲原譜〈鳩迦進軍〉即 *Marching Through Georgia*）與「社會適用」（8 首，涵蓋〈親恩〉、〈尊俠〉、〈戒賭博〉、〈戒鴉片〉、〈戒紙煙〉、〈剪辮〉、〈勸用國貨〉、〈改良私塾〉），全冊共 21 首。"
    ),
    ("xinfa_guoyu_changgeji_1", "xinfa_guoyu_changgeji_1"): (
        "《新法國語唱歌集 第一冊》（*New Method School Songs in Pai Hua and Phonetic Script*）由松江王崇杞編纂、武進莊俞校訂，上海商務印書館於中華民國九年（1920）九月初版，係民國九年國民學校全面改授「國語」白話文與注音字母後最早刊行之五線譜國語唱歌教材之一。"
        "全冊正文收錄 20 首單聲部五線譜白話兒歌（由二音、三音循序漸進至完整音階），每曲皆附直排注音字母歌詞與「注意」教學指引。"
    ),
    ("xinfa_guoyu_changgeji_2", "xinfa_guoyu_changgeji_2"): (
        "《新法國語唱歌集 第二冊》（*New Method School Songs in Pai Hua and Phonetic Script*）由松江王崇杞編纂、武進莊俞校訂，上海商務印書館於中華民國九年（1920）十月初版，供國民學校第二學年使用。"
        "全冊正文收錄 20 首附**原版大譜表低音八度伴奏**之五線譜白話兒歌（如〈螢〉、〈蟋蟀〉、〈不字的練習〉、〈雪的人〉、〈紙鳶〉、〈跳繩〉、〈儲蓄的器具〉等），各曲均附注音字母歌詞與教學注意，伴奏版忠實還原原書低音譜表。"
    ),
    ("xiaoxuesheng_changgeji_1930", "xiaoxuesheng_changgeji_1930"): (
        "《小學生唱歌集》由民國著名書籍裝幀家兼音樂教育家錢君匋（1907–1998）與陳嘯空合編，上海北新書局於 1930 年 8 月初版印行（本冊為國立臺灣圖書館藏 1935 年 9 月三版，封面採錢君匋招牌之紅藍現代幾何裝幀設計）。"
        "全書以清晰手寫石印單聲部五線譜收錄 59 首民國白話新體兒歌與童謠，題材涵蓋昆蟲花鳥、四時自然、兒童生活遊戲與民間歌謠（如〈小蟬子〉、〈放風箏〉、〈月亮白光光〉、〈王小五〉、〈採茶〉、〈不倒翁〉、〈竹馬歌〉、〈田家四季歌〉、〈打豆歌〉、〈小老鼠〉等），呈現五四以後清新活潑的民國小學音樂風貌。"
    ),
    ("changge_bisai_1933", "changge_bisai_1933"): (
        "《北平市中小學二十二年春季唱歌比賽會用歌曲》由北平市中小學唱歌比賽會編、中華樂社於中華民國二十二年（1933）五月出版、和濟印書局印刷。"
        "全書以五線譜附完整鋼琴伴奏與多聲部合唱譜印製，由萍因作詞、配歐美名曲（Kreisler、愛爾蘭民謠、Walter Kittredge、Beethoven、Pietro Mascagni），"
        "依小學獨唱／團唱與中學甲乙組男聲、女聲、混聲團唱及獨唱編列，共收錄 9 個曲目版本。"
    ),
    ("qingliang_geji_1936", "qingliang_geji_1936"): (
        "《清涼歌集》由弘一法師（李叔同）作歌，其弟子劉質平與學友、再傳弟子俞紋棠、潘伯英、徐希一、唐學詠歷時七年反覆推敲譜曲並經弘一法師印可，"
        "於民國二十五年（1936）十月由上海開明書店初版印行，前有弘一上人肖像與夏丏尊序。"
        "全書收錄五首獨唱藝術歌曲（〈清涼〉、〈山色〉、〈花香〉、〈世夢〉、〈觀心〉，均附完整雙手鋼琴原譜伴奏）與〈觀心四部合唱〉（古典 C 譜號 SATB 無伴奏四部合唱），"
        "各曲目頁並附收原書所印弘一大師親筆手書歌詞墨寶。"
    ),
    ("xingong_changgeji", "xingong_changgeji"): (
        "《心工唱歌集》（原名《學校唱歌集》）為沈心工自光緒二十九年（1903）起於南洋公學附屬小學編創之學堂樂歌增訂合集，"
        "於民國二十六年（1937）三月由沈心工自印發行、文瑞印書館印刷、生活書店代售，前有吳稚暉序、黃今吾（黃自）序與著者自序，"
        "全書共收錄 82 首單聲部五線譜歌曲（上海圖書館藏本，索書號 `A541 212 0015 2099B`）。"
    ),
    ("dazhong_jiuwang_1937", "dazhong_jiuwang_1937"): (
        "《大眾救亡歌集》（附全面抗戰，目錄題《大眾救亡歌曲集》）由俞樹連編著、七七社發行、上海聯益書局（西安中山大街三八三號）總經售，"
        "於中華民國二十六年（1937）十一月初版印行（正值七七事變與淞滬會戰爆發後全面抗戰初期）。"
        "全書以簡譜鉛字排印，共收錄 36 首抗戰救亡歌曲，囊括聶耳（〈義勇軍進行曲〉、〈萬眾一心〉）、冼星海（〈戰歌〉、〈救國軍歌〉、〈熱血〉、〈青年進行曲〉、〈女性的吶喊〉、〈拉犁歌〉）、"
        "任光（〈抗敵歌〉、〈大地行軍曲〉）、呂驥（〈保衛我們的祖國〉、〈中華民族不會亡〉、〈民眾救國歌〉、〈民族解放運動進行曲〉）、孫慎（〈救亡進行曲〉、〈前進〉）、"
        "賀綠汀（〈全面抗戰〉）、孟波（〈犧牲已到最後關頭〉）、劉雪厂（〈幹！幹！幹！〉）、黎錦暉（〈向前快跑〉）與張寒暉（〈松花江上〉）等名家經典（國家圖書館藏本 `NLC416-16jh001878-81164`）。"
    ),
    ("qingnianjun_geji", "qingnianjun_geji"): (
        "《青年軍歌集》（青年軍人叢書第十五種）於中華民國三十四年（1945）六月由軍事委員會全國知識青年志願從軍編練總監部印行，"
        "全書以簡譜印製，共收錄 40 首曲目，涵蓋中華民國國歌、國旗歌、二戰同盟國國歌、各軍校／軍種及青年遠征軍師團歌、抗戰愛國與激勵歌曲。"
    ),
}

VOLUME_BLOCKQUOTES = VOLUME_NOTES
VOLUME_EXTRA_LINKS: dict[tuple[str, str], list[tuple[str, str]]] = {}
VOLUME_EXTRA_SECTIONS: dict[tuple[str, str], str] = {
    ("xinxuan_changge_300_1906", "xinxuan_changge_300_1906"): (
        "\n## 收錄說明與歷史背景\n\n"
        "- **為何僅收錄 11 首（而非全書 300 首）**：清末學堂樂歌初期仍延續傳統詩詞「詞調分離」與私塾吟誦（讀書音）習慣，且簡譜／五線譜鉛字排印成本高昂（本書亦須遠赴日本東京秀光社印製）。因此原書前 94 頁（PDF P011–P104）實為**無譜純歌詞總集**，並未替三百首歌詞逐一標註曲牌索引；僅於書末附錄《唱歌三百首調例附錄》（頁 95–104，PDF P105–P114），收錄 11 首自帶詞譜的完整簡譜作為曲調示範。基於 **Re:chànggē**「忠實依原譜重建、不憑空杜撰曲調」之原則，本站僅數位化書末附有完整樂譜的 11 首調例。\n"
        "- **與《教育唱歌集（1905）》之關係**：調例 1〈老鴉〉、調例 3〈實業〉、調例 4〈汝小生〉均源自曾志忞前一年刊行之《教育唱歌集》（1905），本冊依 1906 年附錄單段原貌忠實留存；其餘 8 首則收錄清末黃龍旗時期〈國旗赫赫〉、〈泱泱哉我中華〉、〈赫赫我祖〉、〈諸君聽我歌（自由鐘）〉、〈子孫當念祖宗功〉、〈建章三月圓明火（圓明園）〉與唐詩〈葡萄美酒夜光杯（涼州詞）〉等珍貴早期學堂樂歌簡譜。\n"
        "- **版面轉正與校勘原則**：原書《調例附錄》因簡譜橫寫而採順時針 90° 側印於直排版心內，本站已將 200 DPI 掃描圖檔逆時針轉正 90° 以便閱讀；針對 1906 年鉛字活版偶見之漏印小節線、減時底線與八度點，均已於各曲 `.tmd` 檔頭校勘記逐條註明。\n"
    ),
    ("changge_1912_lijiang", "changge_1912_lijiang"): (
        "\n## 手抄本結構與校勘說明\n\n"
        "- **原冊編排**：全冊 21 頁為毛筆手抄於薄宣紙線裝本上，內含 15 首完整簡譜歌曲、2 篇樂理筆記（P004–P006〈簡譜略說〉、P012–P013〈樂典・第一章 譜表〉，皆收錄於[書訊與掃描頁](0_book_info/index.md)）及 1 首純歌詞無譜之〈顯親歌〉（見 P015 下–P016 上，「現在文武科舉都廢，想要出頭只有路兩條……忠孝兩全纔算一英雄」）。\n"
        "- **記調與轉錄原則**：原抄本前期依〈簡譜略說〉採天干記調（丙=`C`、丁=`D`、戊=`E`、己=`F`、庚=`G`、甲=`A`、乙=`B`），後期兼用西洋字母調名（`C`、`D`、`G`）。歌詞重字號「々」均已展開為對應繁體實字以便讀譜與歌聲合成；因宣紙透墨、手抄偶見漏畫減時線或拍數出入，均已逐首核對並於各曲 `.tmd` 檔頭校勘記詳細說明。\n"
    ),
}

FLAT_TABLE_FIRST_COL: dict[str, str] = {
    "jiaoyu_changgeji": "曲次",
    "xinxuan_changge_300_1906": "調例",
    "changge_1912_lijiang": "曲次",
    "minguo_changgeji_1": "曲次",
    "minguo_changgeji_2": "曲次",
    "minguo_changgeji_3": "曲次",
    "minguo_changgeji_4": "曲次",
    "xinfa_guoyu_changgeji_1": "曲次",
    "xinfa_guoyu_changgeji_2": "曲次",
    "xiaoxuesheng_changgeji_1930": "曲次",
    "changge_bisai_1933": "曲次",
    "qingliang_geji_1936": "曲次",
    "xingong_changgeji": "曲次",
    "dazhong_jiuwang_1937": "曲次",
    "qingnianjun_geji": "曲次",
}

FLAT_NUMBER_FORMATTERS: dict[str, Callable[[str, list[str]], str]] = {
    "jiaoyu_changgeji": lambda _, parts: (
        "附錄" if parts[0] == "27" else (f"第 {int(parts[0])} 章" if parts[0].isdigit() else parts[0])
    ),
    "xinxuan_changge_300_1906": lambda _, parts: (
        f"調例 {int(parts[0])}" if parts[0].isdigit() else parts[0]
    ),
    "changge_1912_lijiang": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "minguo_changgeji_1": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "minguo_changgeji_2": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "minguo_changgeji_3": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "minguo_changgeji_4": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "xinfa_guoyu_changgeji_1": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "xinfa_guoyu_changgeji_2": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "xiaoxuesheng_changgeji_1930": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "changge_bisai_1933": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "qingliang_geji_1936": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "xingong_changgeji": lambda _, parts: (
        f"第 {int(parts[0])} 首" if parts[0].isdigit() else parts[0]
    ),
    "dazhong_jiuwang_1937": lambda _, parts: (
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
