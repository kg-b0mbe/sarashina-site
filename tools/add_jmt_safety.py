#!/usr/bin/env python3
"""論文手帖に JMT-Safety（日本語マルチターン安全性評価ベンチマーク）を足す（何度実行しても同じ結果）。

  python3 tools/add_jmt_safety.py
  python3 scripts/build.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOG = "https://www.sbintuitions.co.jp/blog/entry/2026/07/29/100000"
PAPER = "https://www.anlp.jp/proceedings/annual_meeting/2026/pdf_dir/B8-18.pdf"
DATA = "https://huggingface.co/datasets/sbintuitions/japanese-multiturn-safety"

ENTRY = {
    "id": "jmt-safety",
    "title": "JMT-Safety: 日本語マルチターン対話における安全性評価ベンチマーク",
    "title_ja": "何往復かの会話で、AIがどこまで有害な答えを避けられるかを測る",
    "authors": ["五十里渚", "福田創", "高山隼矢", "綿岡晃輝", "河原大輔"],
    "venue": "言語処理学会 第32回年次大会（NLP2026）",
    "date": "2026-03",
    "topic": "trust",
    "summary": "一問一答では見えにくい、会話の流れを使った「すり抜け」に、日本語のAIがどれだけ強いかを測るベンチマーク。早稲田大学 河原研究室との共同研究で、約1万2千件の対話をHugging Faceで公開している。",
    "points": [
        "日本語の安全性データセットAnswerCarefullyをもとに、8種類の攻撃手法で2〜3往復の会話に広げた。",
        "評価したすべてのモデルで、何往復かの会話のほうが一問一答より有害な答えが増えた。増え方は最大で約3.9倍。",
        "同じシリーズでも、モデルを大きくすれば必ず安全になるわけではなかった。",
        "採点はgpt-oss-120bを使ったLLM-as-a-Judgeで、人の判定との一致率は人同士の一致率を上回った。",
    ],
    "sarashina": "Sarashina2.2-3B-Instructも評価対象。有害な答えの割合は、一問一答で0.140、何往復かの会話で0.260だった。",
    "models": ["sarashina2.2-3b-instruct"],
    "links": {"paper": PAPER, "blog": BLOG, "data": DATA},
    "sources": [BLOG, PAPER],
}


GUARD_NOTE = ("入力と応答の両方を判定し、有害なものはT1〜T12の12カテゴリに分ける専用モデル（文章は生成しない）。"
              "一般対話用のSarashinaをもとに学習。社内の日本語テストでは、入出力平均のF1が68.1で、"
              "比べた中で最も高かった他社モデル（gpt-oss-safeguard-20b、66.6）を上回ったと公式ブログで報告。")
GUARD_BLOG = "https://www.sbintuitions.co.jp/blog/entry/2026/07/01/071349"


def guard():
    mp = ROOT / "data" / "models.json"
    md = json.loads(mp.read_text(encoding="utf-8"))
    for m in md["models"]:
        if m["id"] == "sarashina3-guard" and "F1" not in m["notes"]:
            m["notes"] = GUARD_NOTE
            if GUARD_BLOG not in m["sources"]:
                m["sources"].insert(0, GUARD_BLOG)
            mp.write_text(json.dumps(md, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print("Sarashina3 guard の説明に、公式ブログの結果を足しました。")


def main():
    guard()
    p = ROOT / "data" / "papers.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    if ENTRY["id"] in {x["id"] for x in doc["papers"]}:
        print("JMT-Safety はもう載っています。")
        return
    doc["papers"].insert(0, ENTRY)
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("論文手帖に JMT-Safety を足しました。")


if __name__ == "__main__":
    main()
