#!/bin/sh
# 把 Unity 最新打包的網頁版（../Web/Build）複製進來並存檔。之後在 GitHub Desktop 對這個資料夾按 Push，Vercel 就會自動更新網站。
set -e
cd "$(dirname "$0")"
cp ../Web/Build/Web.* Build/
# 釣場小包（第一次去某個釣場才下載）：整個資料夾照最新打包的換掉，舊版的小包一起清掉。
mkdir -p StreamingAssets/Spots
rsync -a --delete ../Web/StreamingAssets/Spots/ StreamingAssets/Spots/
# 更新四個遊戲檔的共同版本，避免新舊快取混用。
python3 version_build.py
git add -A
git commit -m "${1:-更新網頁版}" || echo "沒有變更"
