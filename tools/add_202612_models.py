#!/usr/bin/env python3
"""2026年12月：Sarashinaサービスに増えたAPIモデルを、モデル目録と年譜に足す（何度実行しても同じ結果）。

  python3 tools/add_202612_models.py
  python3 scripts/build.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = "https://docs.sarashina.ai/models"
API = {"name": "API（提供元の利用規約に従う）", "commercial": None}

NEW_MODELS = [
    {"id": "sarashina3.2v-nano-thinking", "name": "Sarashina3.2v nano thinking", "generation": "Sarashina3.2",
     "kind": "vision", "modality": ["text", "image"], "params_b": None, "architecture": None,
     "training_tokens": None, "context_length": 32768, "license": API, "availability": "api",
     "released": "2026-12", "hf_repo": None, "spark": "api",
     "notes": "画像を読める思考モデル。グラフ（チャート）の読み取りや縦書き文書のOCRができる。速さと軽さを重視した設計で、reasoning_effortで考える量を指定できる。",
     "sources": [DOCS, "https://sarashina.ai/"]},
    {"id": "sarashina3.2-tts", "name": "Sarashina3.2 TTS", "generation": "Sarashina3.2",
     "kind": "tts", "modality": ["text", "audio"], "params_b": None, "architecture": None,
     "training_tokens": None, "context_length": None, "license": API, "availability": "api",
     "released": None, "hf_repo": None, "spark": "api",
     "notes": "文章を読み上げる音声合成。日本語の声は女性2種類・男性1種類。1回に700文字まで。この帖の茶話の声にも使っている。",
     "sources": [DOCS]},
    {"id": "sarashina3.2-asr", "name": "Sarashina3.2 ASR", "generation": "Sarashina3.2",
     "kind": "asr", "modality": ["text", "audio"], "params_b": None, "architecture": None,
     "training_tokens": None, "context_length": None, "license": API, "availability": "api",
     "released": None, "hf_repo": None, "spark": "api",
     "notes": "音声を文字にする音声認識。Sarashinaサービスで提供。",
     "sources": [DOCS]},
]

NEW_EVENT = {
    "id": "sarashina3.2v-nano-thinking", "date": "2026-12", "kind": "release",
    "title": "画像を読める思考モデル「Sarashina3.2v nano thinking」を追加",
    "summary": "Sarashinaサービスに、画像を入力できるマルチモーダルの思考モデルが加わった。グラフの読み取りや縦書き文書のOCRに対応し、言語の力と画像を読む力を両立させたとしている。",
    "models": ["sarashina3.2v-nano-thinking"], "sources": [DOCS, "https://sarashina.ai/"],
}


def main():
    mp = ROOT / "data" / "models.json"
    md = json.loads(mp.read_text(encoding="utf-8"))
    have = {m["id"] for m in md["models"]}
    added = [m for m in NEW_MODELS if m["id"] not in have]
    md["models"].extend(added)
    mp.write_text(json.dumps(md, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    ep = ROOT / "data" / "events.json"
    ed = json.loads(ep.read_text(encoding="utf-8"))
    ev_added = 0
    if NEW_EVENT["id"] not in {e["id"] for e in ed["events"]}:
        ed["events"].append(NEW_EVENT)
        ev_added = 1
    ep.write_text(json.dumps(ed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"モデル {len(added)} 件、年譜 {ev_added} 件を足しました:", [m["id"] for m in added])


if __name__ == "__main__":
    main()
