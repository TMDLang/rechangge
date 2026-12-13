#!/bin/sh
set -e

python3 scripts/generate_song_markdown.py
# 若已設定 R2 環境變數，可取消註解以同步媒體至 Cloudflare R2：
# sh scripts/sync_media_to_r2.sh
