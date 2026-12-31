"""年譜の「海外の動き」を、影響の大きかった発表だけに絞り、国内の主なLLMの動きを足す（2026-12-31）。
使い方：python3 tools/trim_world_1231.py   （何度実行しても同じ結果になる）"""
import json, pathlib

KEEP = {  # 米国・中国：世代が変わった発表や、業界に大きな影響があったものだけ残す
    "gpt-4", "gpt-4o", "gpt-5", "gpt-6-astra",
    "gemini-1", "gemini-3",
    "claude-3-5-sonnet", "claude-mythos-preview", "claude-fable-5",
    "deepseek-v3", "deepseek-shock", "deepseek-v4",
    "qwen3", "kimi-k2", "kimi-k3", "glm-4-5", "glm-5",
}
JAPAN = [
    {"id": "llm-jp-13b", "date": "2023-10-20", "company": "nii", "title": "LLM-jp-13B 公開",
     "summary": "NIIが主宰する勉強会LLM-jpの最初の成果。日本語と英語で一から学習した130億パラメータのモデルを、オープンなライセンスで公開した。",
     "sources": ["https://www.nii.ac.jp/news/release/2023/1020.html", "https://llm-jp.nii.ac.jp/en/news/llm-jp-13b-is-now-available"]},
    {"id": "swallow", "date": "2023-12-19", "company": "swallow", "title": "Swallow 公開",
     "summary": "MetaのLlama 2に日本語を追加で学習させ、日本語の力を伸ばしたモデル。以後、海外のオープンモデルを日本語向けに鍛える「Swallow」シリーズが続く。",
     "sources": ["https://www.titech.ac.jp/news/2023/068089.html", "https://pc.watch.impress.co.jp/docs/news/1556104.html"]},
    {"id": "tsuzumi", "date": "2024-03-25", "company": "ntt", "title": "tsuzumi 商用提供開始",
     "summary": "NTTが一から開発した軽量なLLM。70億パラメータのモデルから提供を始め、オンプレミスでも使えることを打ち出した。",
     "sources": ["https://group.ntt/jp/magazine/blog/tsuzumi20240325/", "https://cloud.watch.impress.co.jp/docs/news/1579138.html"]},
    {"id": "llama-3-elyza-jp", "date": "2024-06-26", "company": "elyza", "title": "Llama-3-ELYZA-JP 発表",
     "summary": "Llama 3に日本語を追加で学習させたモデル。70Bは日本語のベンチマークでGPT-4などと同等以上としている。8Bは商用利用できる形で公開。",
     "sources": ["https://www.watch.impress.co.jp/docs/news/1603370.html", "https://it.impress.co.jp/articles/-/26511"]},
    {"id": "plamo-beta", "date": "2024-08-07", "company": "pfn", "title": "PLaMo β版のトライアル開始",
     "summary": "GENIACで開発した1,000億パラメータのフルスクラッチモデル「PLaMo-100B」をもとにしたAPIを、期間限定で無料公開した。",
     "sources": ["https://forest.watch.impress.co.jp/docs/news/1615727.html", "https://www.watch.impress.co.jp/docs/news/1614637.html"]},
    {"id": "llm-jp-3-172b", "date": "2024-12-24", "company": "nii", "title": "LLM-jp-3 172B 公開",
     "summary": "約1,720億パラメータのモデルを一から学習して公開。学習データまで含めてすべてオープンなモデルとしては世界最大規模とした。",
     "sources": ["https://www.nii.ac.jp/news/release/2024/1224.html", "https://gihyo.jp/article/2024/12/llm-jp-3-172b-instruct3"]},
    {"id": "plamo-2", "date": "2025-02-25", "company": "pfn", "title": "PLaMo 2 8B 公開",
     "summary": "フルスクラッチの「PLaMo 2」シリーズの8BモデルをHugging Faceで公開。個人や中小規模の企業は商用でも使えるライセンスにした。",
     "sources": ["https://forest.watch.impress.co.jp/docs/news/1668415.html"]},
    {"id": "tsuzumi-2", "date": "2025-10-20", "company": "ntt", "title": "tsuzumi 2 提供開始",
     "summary": "300億パラメータの次世代版。GPU1基で動く軽さを保ちながら、金融・医療・自治体の専門知識を強化した。",
     "sources": ["https://group.ntt/jp/newsrelease/2025/10/20/251020a.html", "https://it.impress.co.jp/articles/-/28511"]},
    {"id": "gennai-kokusan", "date": "2026-03-06", "company": "digital", "title": "デジタル庁、政府の生成AI「源内」で試す国産LLM7件を選定",
     "summary": "15件の応募から、tsuzumi 2・Sarashina2 mini・PLaMo 2.0 Prime・cotomi v3・Takane 32B・Llama-3.1-ELYZA-JP-70B・CC Gov-LLMを選んだ。全府省庁で試し、2027年度の政府調達を検討する。",
     "sources": ["https://www.digital.go.jp/news/10d55c63-b3e1-42b9-9cc5-93a06943ae0e", "https://codezine.jp/news/detail/23569"]},
    {"id": "llm-jp-4", "date": "2026-04-03", "company": "nii", "title": "LLM-jp-4 公開",
     "summary": "約12兆トークンの学習コーパスで一から学習した8BとMoEの32B-A3Bを、オープンソースライセンスで公開。一部のベンチマークでGPT-4oやQwen3-8Bを上回るとした。",
     "sources": ["https://www.nii.ac.jp/news/release/2026/0403.html", "https://current.ndl.go.jp/car/277042"]},
    {"id": "plamo-3-prime", "date": "2026-06-22", "company": "pfn", "title": "PLaMo 3.0 Prime 正式リリース",
     "summary": "フルスクラッチのPLaMoの最新フラッグシップ。推論する（Reasoning）モデルと速く答えるモデルの2種類を用意し、扱える長さを256kに広げた。",
     "sources": ["https://forest.watch.impress.co.jp/docs/news/2119200.html", "https://www.watch.impress.co.jp/docs/news/2118910.html"]},
]

p = pathlib.Path(__file__).resolve().parents[1] / "data" / "events.json"
d = json.loads(p.read_text(encoding="utf-8"))
before = len(d["world"])
world = [w for w in d["world"] if w["id"] in KEEP]
have = {w["id"] for w in world}
world += [j for j in JAPAN if j["id"] not in have]
world.sort(key=lambda w: w["date"])
d["world"] = world
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"海外・国内の動き：{before}件 → {len(world)}件（うち国内 {sum(1 for w in world if w['company'] in ('nii','swallow','ntt','elyza','pfn','digital'))}件）")
