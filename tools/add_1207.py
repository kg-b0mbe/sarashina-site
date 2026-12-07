#!/usr/bin/env python3
"""12/7 の更新提案（PR #2）のうち、確かめて正しかったものだけを年譜に足す（何度実行しても同じ結果）。

PR #2 の6件の見直し結果：
  ・Sarashina3 mini / nano 公開（2026-06-30）… すでに「Sarashina3 シリーズ提供開始」がある → 足さない
  ・Sarashinaシリーズ一般公開と3900億パラメータ目標（2024-06-18）… すでに 2024-06-14 の出来事がある（日付も記事の日） → 足さない
  ・西日本データセンター提供開始（2026-06-30）… 6/30 は東日本での提供開始。西日本は10月予定の発表 → 足さない
  ・ソフトバンクと順天堂大の医療特化LLM共同研究（2026-08-12）… 公式の発表を確かめられない → 保留
  ・Sarashina2.2シリーズ公開（2025-03-10）… 年譜に無い。日付は公式ブログ（2025-03-06）に合わせて足す
  ・Claude Fable 5.1 発表（2026-09-05）… 発表は 2026-09-01。日付を直して足す
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "data" / "events.json"

EVENT = {
    "id": "sarashina2.2-open", "date": "2025-03-06", "kind": "release",
    "title": "Sarashina2.2（0.5B・1B・3B）を公開",
    "summary": "数学とコーディングの力を伸ばした小型の第2.2世代。翌日には対話向けのInstruct版も公開し、手元のパソコンでも動かしやすい大きさのモデルがそろった。",
    "models": ["sarashina2.2-0.5b-instruct", "sarashina2.2-1b-instruct", "sarashina2.2-3b-instruct"],
    "sources": ["https://www.sbintuitions.co.jp/blog/entry/2025/03/06/112144",
                "https://www.sbintuitions.co.jp/blog/entry/2025/03/07/093143"],
}
WORLD = {
    "id": "claude-fable-5-1", "date": "2026-09-01", "company": "anthropic",
    "title": "Claude Fable 5.1・Mythos 5.1 発表",
    "summary": "Fable 5の後継。価格は据え置きでキャッシュの読み出しを大きく値下げし、長い作業での性能を高めた。",
    "sources": ["https://claude.com/de/changelog/claude-fable-5-1-and-mythos-5-1", "https://gori.me/it/169523"],
}

doc = json.loads(P.read_text(encoding="utf-8"))
mids = {m["id"] for m in json.loads((ROOT / "data" / "models.json").read_text(encoding="utf-8"))["models"]}
EVENT["models"] = [m for m in EVENT["models"] if m in mids]
n = 0
if EVENT["id"] not in {e["id"] for e in doc["events"]}:
    doc["events"].append(EVENT)
    n += 1
if WORLD["id"] not in {w["id"] for w in doc.get("world", [])}:
    doc.setdefault("world", []).append(WORLD)
    n += 1
P.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"年譜に {n} 件足しました。")
