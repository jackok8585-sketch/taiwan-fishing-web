#!/usr/bin/env python3
"""同一批 Unity 檔案使用同一版本，避免瀏覽器混用舊 wasm 與新 data。"""
from pathlib import Path
import hashlib, re
root = Path(__file__).resolve().parent
names = ['Web.data.unityweb', 'Web.framework.js.unityweb', 'Web.wasm.unityweb', 'Web.loader.js']
digest = hashlib.sha256()
for name in names:
    with (root / 'Build' / name).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''): digest.update(chunk)
version = digest.hexdigest()[:16]
index = root / 'index.html'
text = index.read_text()
for name in names:
    pattern = re.escape('Build/' + name) + r'(?:\?v=[A-Za-z0-9_-]+)?'
    text, count = re.subn(pattern, 'Build/' + name + '?v=' + version, text)
    if count != 1: raise RuntimeError('找不到唯一的遊戲檔案引用：' + name)
index.write_text(text)
print('網站遊戲版本：' + version)

# 正式站與試玩頁各自編號。以上一次發布為基準，重跑同一批不多加一次。
from datetime import datetime, timedelta, timezone
import subprocess
day = datetime.now(timezone(timedelta(hours=8))).strftime('%Y%m%d')
pattern = re.compile(r'(<span id="release">(?:試玩 )?)v(\d{8})0\.(\d+)(</span>)')
for page in ('index.html', 'float-test.html'):
    path = root / page
    if not path.exists():
        continue
    html = path.read_text()
    previous = subprocess.check_output(['git','show','origin/main:'+page],cwd=root).decode()
    old = pattern.search(previous)
    if not pattern.search(html):
        raise RuntimeError('找不到載入頁版號 ' + page)
    if old and pattern.sub('',html) == pattern.sub('',previous):
        continue
    seq = int(old[3])+1 if old and old[2]==day else 1
    label = f'v{day}0.{seq:02d}'
    path.write_text(pattern.sub(lambda m: m[1]+label+m[4],html))
    print(page, label)
