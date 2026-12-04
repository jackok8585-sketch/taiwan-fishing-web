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
