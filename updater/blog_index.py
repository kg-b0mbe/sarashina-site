#!/usr/bin/env python3
"""SB Intuitions TECH BLOG の記事一覧を data/blog.json にまとめる。

  python3 updater/blog_index.py            # 一覧を取り直して、増えていれば build・commit・push
  python3 updater/blog_index.py --dry-run  # 取れた記事を表示するだけ

タイトル・日付・URLだけを公式のアーカイブから取り込む（LLMは通さない）。
分類（tag）とモデルとのつながり（models）は、タイトルの言葉から機械的に付ける。
手で直したいときは data/blog.json の "tag" / "models" を書き換え、"fixed": true を付けると上書きされない。
"""
import argparse
import datetime as dt
import html
import json
import re
import subprocess
import time
import sys
import unicodedata
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "blog.json"
SOURCES = ROOT / "data" / "blog_sources.json"  # テックブログ以外の発信（公式noteなど）。書き方はそのファイルを参照
MODELS = ROOT / "data" / "models.json"
BASE = "https://www.sbintuitions.co.jp/blog/archive"
UA = "sarashina-site-updater (+https://kg-b0mbe.github.io/sarashina-site/)"
ENTRY = re.compile(r'<a\b([^>]*?)href="(https://www\.sbintuitions\.co\.jp/blog/entry/(\d{4})/(\d{2})/(\d{2})/[^"#?]+)"([^>]*)>(.*?)</a>', re.S)

# 分類はタイトルの言葉で決める（上から順に見て、最初に当てはまったもの）
TAGS = [
    ("people", r"座談会|インタビュー|リーダー|本部長|部長が|入社|新卒|語る|エンジニアの本質|働く|操るエンジニア|インターン|の挑戦|探究心|追求|広報|リクルーター|Grandmaster"),
    ("event", r"参加報告|採択|展示|登壇|イベント|開催|ハッカソン|勉強会|ミートアップ|セミナー|もくもく会|JSAI|企画|参加して|交流会|レポート"),
    ("trust", r"安全|Safety|guard|ガードレール|盗用|フィンガープリント|Guard"),
    ("howto", r"してみた|使う|使って|使い|呼んでみた|利用した|を利用|実現例|監視|できるのか|書けるのか|動かす|クラスタリング|作った話"),
    ("model", r"ModernBERT|Sarashina[^ ]*\s?[:：]"),
    ("evaluation", r"ベンチマーク|評価|Bench|bench|JamC|MultiChallenge"),
    ("model", r"Sarashina|公開|紹介|モデル"),
]
# 名前がそのままでは一致しないもの（シリーズ名だけの記事など）
ALIASES = [
    (r"Sarashina2\.2-Instruct", ["sarashina2.2-0.5b-instruct", "sarashina2.2-1b-instruct", "sarashina2.2-3b-instruct"]),
    (r"Sarashina2\.2[:：]", ["sarashina2.2-base"]),
    (r"Sarashina2-Vision", ["sarashina2-vision-8b", "sarashina2-vision-14b"]),
]
TAG_LABEL = {"people": "人・インタビュー", "model": "モデル紹介", "trust": "安全・信頼", "evaluation": "評価・ベンチマーク",
             "howto": "使ってみた", "research": "研究", "event": "学会・イベント"}


def norm(s):
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[\s\-_:：・/()（）]", "", s)


def tag_of(title, source=None):
    for tag, pat in TAGS:
        if tag == "people" and source != "note":
            continue  # 人・インタビューは公式noteだけ（テックブログの「追求」などに引っかからないように）
        if re.search(pat, title):
            return tag
    return "research"


def models_of(title, models):
    """タイトルに出てくるモデルを、models.json の名前でさがす（長い名前を優先）。"""
    t = norm(title)
    ids = {m["id"] for m in models}
    for pat, alias_ids in ALIASES:
        if re.search(pat, title):
            return [i for i in alias_ids if i in ids][:4]
    hits = []
    for m in sorted(models, key=lambda m: -len(m["name"])):
        n = norm(m["name"])
        if len(n) >= 8 and n in t and not any(n in norm(h["name"]) for h in hits):
            hits.append(m)
    return [m["id"] for m in hits][:4]


CAT = re.compile(r'class="entry-category-link[^"]*"[^>]*>([^<]+)</a>')
BODY = re.compile(r'class="entry-content[^"]*"[^>]*>(.*)', re.S)
# 書き出しの「○○チームの△△です」「○○部に所属する△△です」から、部・チームを読む
TEAM = re.compile(r"([A-Za-z][A-Za-z0-9&＆・ .\-]*?|[ァ-ヶー一-龥A-Za-z0-9&・]+?)\s*(チーム|部|グループ|本部|室|ユニット)(?=に所属|の|で|、)")
NOT_TEAM = re.compile(r"^(全|一|本|内|外|上|下|前|後|細|大|小)$|^(SB ?Intuitions|弊社|当社|私たち|こんにちは)")


def team_of(text):
    """本文の最初の数文から、所属の部・チームを探す。見つからなければ None。"""
    head = re.sub(r"\s+", " ", text)[:600]
    head = re.sub(r"^.*?(SB ?Intuitions ?(株式会社)?の?)", "", head, count=1)
    for sent in re.split(r"(?<=[。！!])", head)[:4]:
        if "です" not in sent and "所属" not in sent:
            continue
        for m in TEAM.finditer(sent):
            name = (m.group(1).strip() + m.group(2)).strip(" 、。")
            core = m.group(1).strip()
            if core and not NOT_TEAM.search(core) and len(name) <= 40:
                return name
    return None


def details(url):
    """記事ページから、カテゴリと部・チームを読む。"""
    page = fetch(url)
    cats = [html.unescape(c).strip() for c in CAT.findall(page)]
    body = BODY.search(page)
    text = html.unescape(re.sub(r"<[^>]+>", " ", body.group(1)[:20000])) if body else ""
    return {"categories": list(dict.fromkeys(cats))[:6], "team": team_of(text)}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def crawl(max_pages=10):
    posts = {}
    for page in range(1, max_pages + 1):
        url = BASE + ("" if page == 1 else f"?page={page}")
        try:
            body = fetch(url)
        except Exception as e:
            print("取得できません:", url, e)
            break
        found = 0
        for m in ENTRY.finditer(body):
            attrs, link, y, mo, d, attrs2, inner = m.groups()
            text = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
            if not text:
                continue
            best = posts.get(link)
            title_link = "entry-title-link" in (attrs + attrs2)
            if best is None or title_link or (not best["_t"] and len(text) > len(best["title"])):
                posts[link] = {"url": link, "date": f"{y}-{mo}-{d}", "title": re.sub(r"\s+", " ", text), "_t": title_link}
                found += 1
        if not found or f"page={page + 1}" not in body:
            break
    for p in posts.values():
        p.pop("_t", None)
    return list(posts.values())


def feed_posts():
    """data/blog_sources.json の RSS（note など）から記事を取る。チームは設定の値をそのまま使う。"""
    if not SOURCES.exists():
        return []
    out = []
    for f in json.loads(SOURCES.read_text(encoding="utf-8")).get("feeds", []):
        if not str(f.get("rss", "")).startswith("https://"):
            continue
        try:
            body = fetch(f["rss"])
        except Exception as e:
            print("取得できません:", f["rss"], e)
            continue
        for item in re.findall(r"<item\b.*?</item>", body, re.S):
            def tag(name):
                m = re.search(rf"<{name}[^>]*>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{name}>", item, re.S)
                return html.unescape(m.group(1)).strip() if m else ""
            link, title = tag("link"), re.sub(r"\s+", " ", tag("title"))
            try:
                date = dt.datetime.strptime(tag("pubDate")[:25].strip(), "%a, %d %b %Y %H:%M:%S").date().isoformat()
            except ValueError:
                continue
            if link.startswith("https://") and title:
                # チームは題名で決める（例：「DevRel日記」→ DevRelチーム）。当てはまらなければ default_team
                team = f.get("default_team") or None
                for rule in f.get("team_rules", []):
                    if re.search(rule["pattern"], title):
                        team = rule["team"]
                        break
                out.append({"url": link.split("?")[0], "date": date, "title": title, "team": team,
                            "source": f.get("source") or "note", "categories": []})
    return out


def merge(old_posts, new_posts, models):
    by = {p["url"]: p for p in old_posts}
    for p in new_posts:
        cur = by.get(p["url"])
        if cur and cur.get("fixed"):
            continue
        base = cur or {}
        by[p["url"]] = {**base, **p, "tag": base.get("tag") if base.get("fixed") else tag_of(p["title"], p.get("source")),
                        "models": models_of(p["title"], models)}
    return sorted(by.values(), key=lambda p: (p["date"], p["url"]), reverse=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    models = json.loads(MODELS.read_text(encoding="utf-8"))["models"]
    found = crawl() + feed_posts()
    if not found:
        sys.exit("記事を1件も取れませんでした（ページの作りが変わったかもしれません）。")
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"posts": []}
    posts = merge(old.get("posts", []), found, models)
    # 部・チームとカテゴリは、まだ見ていない記事だけ読みに行く（1件ずつ間をあけて）
    todo = [p for p in posts if "team" not in p]
    for i, p in enumerate(todo):
        try:
            p.update(details(p["url"]))
        except Exception as e:
            print("記事を読めません:", p["url"], e)
            continue
        print(f"  {i + 1}/{len(todo)} {p['date']} {p.get('team') or '（チーム名なし）'}  {p['title'][:30]}")
        time.sleep(1.5)
    if a.dry_run:
        for p in posts:
            print(p["date"], TAG_LABEL[p["tag"]], p["title"], p["models"])
        print(len(posts), "件")
        return
    if posts == old.get("posts"):
        print("記事に変化はありません。")
        return
    doc = {"schema_version": 1, "updated_at": dt.date.today().isoformat(),
           "source": "https://www.sbintuitions.co.jp/blog/archive", "posts": posts}
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    added = len(posts) - len(old.get("posts", []))
    build = subprocess.run([sys.executable, "scripts/build.py"], cwd=ROOT, capture_output=True, text=True)
    if build.returncode != 0:
        subprocess.run(["git", "checkout", "--", "data", "docs"], cwd=ROOT)
        sys.exit("検証に失敗したので元に戻しました:\n" + build.stdout[-1000:])
    subprocess.run(["git", "add", "data/blog.json", "docs"], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-m", f"テックブログの一覧を更新（{added}件増）"], cwd=ROOT, check=True)
    subprocess.run(["git", "push"], cwd=ROOT, check=True)
    print(f"更新してpushしました（{added}件増）。")


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from lock import single_run
    with single_run():
        main()
