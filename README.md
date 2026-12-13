# Re:Changge — 近代中國／民國時期學堂樂歌與學校唱歌數位典藏

**Re:Changge** 是以 [TMD (Timebase Mark Down)](https://github.com/TMDLang/TmdSwift) 與 [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) 建構的歷史樂譜數位典藏計畫，專注於系統化保存、轉錄與重現清末民初至民國時期的學堂樂歌、中小學唱歌教科書、校歌與歷史期刊樂譜。

## 目錄結構

```text
rechangge/
├── docs/                          # 網站內容與各歌集曲目
│   ├── index.md                   # 首頁
│   ├── sources.md                 # 史料來源總表
│   ├── stylesheets/extra.css      # 網站自訂樣式
│   ├── javascripts/               # ABCjs 五線譜渲染與音訊事件追蹤
│   └── sample_xuetang/            # 範例歌集（可依此結構擴充新歌集）
│       ├── 0_book_info/           # 原書封面、目錄、序言與版權頁掃描
│       └── 01_songbie/            # 單曲資料夾（.tmd / _piano.tmd / .abc / .mp3 / 掃描頁）
├── scripts/
│   ├── generate_song_markdown.py  # 核心建置腳本：TMD -> ABC/MP3/Markdown/mkdocs.yml
│   ├── song_markdown/             # 歌集註冊（catalog.py）、導覽（site_nav.py）與頁面生成模組
│   ├── externalize_media.py       # CI 階段改寫靜態媒體路徑至 R2 CDN
│   └── sync_media_to_r2.sh        # 同步 docs/ 影像與音檔至 Cloudflare R2（bucket: rechangge-assets）
├── .agents/skills/                # 歷史樂譜防幻覺轉錄與稽核 Skill（slice_score.py / audit_score.py）
├── .github/workflows/deploy.yml   # GitHub Pages 自動部署工作流
├── rebuild_all.sh                 # 一鍵重建所有頁面與 mkdocs.yml
└── run.sh                         # 啟動本機 MkDocs 預覽伺服器
```

## 快速開始

1. **啟動本機預覽**：
   ```sh
   sh run.sh
   ```
2. **新增歌集與曲目**：
   - 於 `docs/<collection_slug>/<song_folder>/` 放入 `<slug>.tmd`（主譜）與 `<slug>_piano.tmd`（鋼琴伴奏版，選用）及原譜掃描圖（`P001.jpg` 等）。
   - 於 `scripts/song_markdown/catalog.py` 註冊 `COLLECTION_ORDER`、`COLLECTION_TITLES`、`VOLUME_TITLES` 與 `VOLUME_NOTES`（若為單層歌集，加入 `SINGLE_LEVEL_COLLECTIONS`）。
   - 執行驗證與重建：
     ```sh
     tmd check --strict docs/<collection_slug>/<song_folder>/<slug>.tmd
     python3 .agents/skills/changge-score-grounding/scripts/audit_score.py docs/<collection_slug>/<song_folder>/<slug>.tmd
     sh rebuild_all.sh
     ```
3. **同步媒體至 Cloudflare R2**：
   設定 `R2_ACCESS_KEY_ID`、`R2_SECRET_ACCESS_KEY`、`R2_ENDPOINT` 後執行：
   ```sh
   sh scripts/sync_media_to_r2.sh
   ```
