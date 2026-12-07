"""放送済みの茶話の見出しを直す（閉じていないかっこ、「イルミ」のような略しすぎ）。"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "updater"))
import chat  # noqa: E402

p = ROOT / "data" / "chat.json"
d = json.loads(p.read_text(encoding="utf-8"))
n = 0
for ep in d.get("episodes", []):
    nw = ep.get("news", {})
    if nw.get("kind") in ("paper", "mail") or not nw.get("title_ja"):
        continue
    new = chat.short_head(nw["title_ja"], nw.get("title", ""))
    if new != nw["title_ja"]:
        print(f"  {nw['title_ja']}  →  {new}")
        nw["title_ja"] = new; n += 1
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"直した見出し：{n}件")
