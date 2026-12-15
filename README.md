# Re:chànggē — 民國歌謠重建

**Re:chànggē** 是以 [TMD (Timebase Mark Down)](https://github.com/TMDLang/TmdSwift) 與 [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) 建構的歷史樂譜數位典藏計畫，專注於系統化保存、轉錄與重現清末民初至民國時期的學堂樂歌、中小學唱歌教科書、校歌與歷史期刊樂譜。

## 目錄結構

```text
rechangge/
├── docs/                                # 網站內容與各歌集曲目
│   ├── index.md                         # 首頁
│   ├── sources.md                       # 史料來源總表
│   ├── stylesheets/extra.css            # 網站自訂樣式
│   ├── javascripts/                     # ABCjs 五線譜渲染與音訊事件追蹤
│   ├── jiaoyu_changgeji/                # 《教育唱歌集》（曾志忞，1905）
│   ├── xinxuan_changge_300_1906/        # 《新選學校唱歌三百首・調例附錄》（1906）
│   ├── changge_bisai_1933/              # 《唱歌比賽會用歌曲》（北平，1933）
│   ├── xingong_changgeji/               # 《心工唱歌集》（沈心工，1937）
│   └── qingnianjun_geji/                # 《青年軍歌集》（1945）
│       ├── 0_book_info/                 # 原書封面、序言、目錄與版權頁掃描
│       └── 01_.../                      # 單曲資料夾（.tmd / _piano.tmd / .abc / .mp3 / 掃描頁）
├── scripts/
│   ├── generate_song_markdown.py        # 核心建置腳本：TMD -> ABC/MP3/Markdown/mkdocs.yml
│   ├── song_markdown/                   # 歌集註冊（catalog.py）、導覽（site_nav.py）與頁面生成模組
│   ├── install_diffsinger.sh            # 建立共用 venv/ 並安裝網站與 DiffSinger ONNX 依賴
│   ├── download_diffsinger_models.py    # 下載 OpenVPI ONNX Vocoder 與中文 DiffSinger 聲庫
│   ├── render_diffsinger.py             # TMD -> 拼音（pypinyin／選用 McBopomofoWeb）-> DiffSinger ONNX 歌聲合成與鋼琴混音
│   ├── pinyin_overrides.json            # 民國學堂樂歌文言／破音字讀音覆寫表
│   ├── externalize_media.py             # CI 階段改寫靜態媒體路徑至 R2 CDN
│   └── sync_media_to_r2.sh              # 同步 docs/ 影像與音檔至 Cloudflare R2（bucket: rechangge-assets）
├── .agents/skills/                      # 歷史樂譜防幻覺轉錄與稽核 Skill（audit_score.py 等）
├── .github/workflows/deploy.yml         # GitHub Pages 自動部署工作流
├── requirements.txt                     # MkDocs 靜態網站依賴（CI 使用）
├── requirements-svs.txt                 # 本機中文歌聲合成依賴（DiffSinger ONNX）
├── rebuild_all.sh                       # 一鍵重建所有頁面與 mkdocs.yml
└── run.sh                               # 啟動本機 MkDocs 預覽伺服器
```

## 工具鏈安裝（Toolchain）

### 1. 系統前置工具（macOS / Homebrew）

- **TMD CLI**：請先依 [TMDLang/TmdSwift](https://github.com/TMDLang/TmdSwift) 安裝 `tmd`（用於樂譜檢查、轉 ABC、輸出 WAV 與 UST）。
- **Homebrew 工具**：
  ```sh
  brew install python@3.14 ffmpeg poppler
  # 若需同步影音至 Cloudflare R2，另行安裝：
  brew install awscli
  ```
  > **Python 版本提醒**：`onnxruntime` 預編譯 wheel 目前支援 Python `3.11`–`3.14`（尚未提供 `3.15` wheel），請確保本機具備 `python3.14` 或 `python3.13`。

### 2. Python 虛擬環境（與 `run.sh` 共用 `venv/`）

- **僅需建置與預覽網站**：
  ```sh
  sh run.sh
  ```
- **安裝完整環境（含 DiffSinger ONNX 中文歌聲合成）**：
  ```sh
  sh scripts/install_diffsinger.sh
  ```
  腳本會自動檢查並共用根目錄的 `venv/`（若既有 `venv/` 為不支援的 Python 版本如 3.15，會自動改用 `python3.14`／`python3.13` 重建），並同時安裝 `requirements.txt` 與 `requirements-svs.txt`。

### 3. 下載中文 DiffSinger ONNX 聲庫與 Vocoder

模型檔不進入 Git，預設安裝於 `~/.local/share/diffsinger/`（可透過 `DIFFSINGER_HOME` 環境變數覆寫）：

```sh
# 檢視可用 Release 清單（不下載）
venv/bin/python scripts/download_diffsinger_models.py --list

# 下載預設中文女聲聲庫（綺萱 Qixuan v2.7.0）與 OpenVPI NSF-HiFiGAN Vocoder
venv/bin/python scripts/download_diffsinger_models.py

# 下載綺萱 v2.7.0 對應之 PC-NSF-HiFiGAN 2025.02 Vocoder
venv/bin/python scripts/download_diffsinger_models.py --only vocoder --vocoder-pattern pc_nsf_hifigan_44.1k_hop512_128bin_2025.02
```

> 若要使用其他 OpenUtau 格式的中文 DiffSinger ONNX 聲庫，也可透過 `sh scripts/install_diffsinger.sh --voicebank-zip /path/to/voicebank.zip` 解壓安裝。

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
3. **渲染 DiffSinger 中文歌聲合成版（選用）**：
   預設採跨平台整句 `pypinyin` 進行漢字轉拼音（macOS 與有安裝 `opencc` 時會自動先做繁轉簡以啟用詞組消歧義；若未安裝 `pypinyin` 則於 macOS fallback 至 CoreFoundation ICU），並套用 `scripts/pinyin_overrides.json` 處理文言破音字，產出 `<slug>_diffsinger.mp3`：
   ```sh
   venv/bin/python scripts/render_diffsinger.py docs/xingong_changgeji/01_meizai_zhonghua \
     --reverb 0.4
   # 產出後重新產生歌曲頁面以顯示雙播放器：
   python3 scripts/generate_song_markdown.py docs/xingong_changgeji/01_meizai_zhonghua
   ```
   - **多聲部合唱自動偵測與立體聲混音**：若主 `.tmd` 或 `*_piano.tmd` 內含 2 軌以上帶歌詞的聲部（如 SATB 四部合唱），腳本會自動逐軌合成、依合唱座席立體聲擺位並共用禮堂殘響混音（可用 `--part-voice`、`--part-gender`、`--part-gain` 個別微調，或以 `--no-multipart` 停用）。
   - **進階：搭配小麥注音（McBopomofoWeb）CLI 強化繁體破音字辨識（選用）**：若本機已安裝 [McBopomofoWeb](https://github.com/openvanilla/McBopomofoWeb) CLI（於該專案執行 `npm install && npm run build:cli && npm link` 使 `mcbopomofo` 位於 `PATH`，或設定環境變數 `MCBOPOMOFO_CLI=/path/to/McBopomofoWeb/output/cli/index.js`），`render_diffsinger.py` 在預設 `--pinyin-engine auto` 下會自動優先使用小麥注音詞庫轉拼音，無需修改任何程式碼。
   - 常用微調參數：`--pinyin-engine`（`auto|mcbopomofo|pypinyin|icu`）、`--octave-shift`（八度偏移，Qixuan 聲庫預設 `0` 即對應原譜音域，勿誤加 `-1`）、`--reverb`（禮堂殘響，預設 `0.35`）、`--gender`（音色共振峰 `-5..+5`）、`--expr`（唱腔表情 `0..1`）、`--steps`（擴散步數，預設 `20`）、`--voicebank`（指定聲庫）。
4. **同步媒體至 Cloudflare R2**：
   設定 `R2_ACCESS_KEY_ID`、`R2_SECRET_ACCESS_KEY`、`R2_ENDPOINT` 後執行：
   ```sh
   sh scripts/sync_media_to_r2.sh
   ```
   > 同步目標為 `s3://rechangge-assets/rechangge/<相對於 docs/ 的路徑>`，GitHub Actions 部署時請將 Secret `R2_PUBLIC_BASE_URL` 設為含 `/rechangge` 的公開基底網址。
