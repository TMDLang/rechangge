---
name: changge-score-grounding
description: >-
  Re:chànggē 專案歷史樂譜轉錄、校對與防幻覺審查指南。
  適用於清末民初至民國時期學堂樂歌、中小學唱歌教科書、簡譜與五線譜掃描檔之高解析轉錄與驗證。
---

# 歷史唱歌樂譜防幻覺轉錄與校對專家（Changge Score Grounding）

## 核心防幻覺原則

1. **唯一資料來源**：圖檔像素是唯一事實；圖上沒有的音符、休止符或反覆記號，嚴禁憑傳唱記憶自行補全。
2. **高解析切片**：轉錄前先用 `scripts/slice_score.py` 切出單行五線譜／簡譜切片，避免縮圖模糊誤讀。
3. **TMD 語法隔離**：
   - 高八度用 `^`（如 `1^`, `3^`），低八度用 `_`（如 `5_`, `6_`）。
   - `'` 為升記號 ♯，`,` 為降記號 ♭；絕不可與 LilyPond 八度記號混淆。
   - 單聲部主旋律軌道統一命名為 `:Piano@|0|{`；鋼琴伴奏版使用 `:PianoRH@|0|{` 與 `:PianoLH@|0|{`。
   - `TmdSwift` 中不加八度記號的 `1` 永遠位於第 4 八度（`C4`–`B4`）。
4. **原文正字保留**：忠實保留原刊漢字與標記，不得擅自簡化或改字。

## 標準作業流程

1. 切片檢查：`python3 .agents/skills/changge-score-grounding/scripts/slice_score.py path/to/song_dir -o .tmp/slices`
2. 撰寫主譜 `<slug>.tmd` 與伴奏版 `<slug>_piano.tmd`。
3. 語法與常理稽核：
   ```bash
   tmd check --strict path/to/song.tmd
   python3 .agents/skills/changge-score-grounding/scripts/audit_score.py path/to/song.tmd
   ```
4. 產生頁面與音訊並更新導覽（切勿手動編輯 `mkdocs.yml` 的 `nav:`）：
   ```bash
   python3 scripts/generate_song_markdown.py --force path/to/song_dir
   sh rebuild_all.sh
   ```
