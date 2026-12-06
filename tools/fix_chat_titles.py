#!/usr/bin/env python3
"""公開済みの茶話の見出しから、末尾の媒体名（（産経）（Nスタ）など）を外し、長すぎるものを切る（一度だけ実行）。

  python3 tools/fix_chat_titles.py
  python3 scripts/build.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "updater"))
import chat  # noqa: E402

p = ROOT / "data" / "chat.json"
doc = json.loads(p.read_text(encoding="utf-8"))
n = 0
for ep in doc["episodes"]:
    nw = ep["news"]
    if nw["kind"] in ("paper", "mail"):
        continue
    old = nw.get("title_ja") or nw["title"]
    new = chat.short_head(old, nw["title"])
    if new != old:
        nw["title_ja"] = new
        n += 1
        print(f"{old}\n  → {new}")
p.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"{n}回分の見出しを直しました。")
