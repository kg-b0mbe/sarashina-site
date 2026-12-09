"""茶話の回を1つ取り下げる。使い方：python3 tools/drop_episode.py 20261208-1007"""
import json, pathlib, sys
p = pathlib.Path(__file__).resolve().parents[1] / "data" / "chat.json"
d = json.loads(p.read_text(encoding="utf-8"))
ids = set(sys.argv[1:])
before = len(d["episodes"])
d["episodes"] = [e for e in d["episodes"] if e["id"] not in ids]
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"取り下げた回：{before - len(d['episodes'])}件")
