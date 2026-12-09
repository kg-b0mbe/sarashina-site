"""茶話のニュースの取り先を確かめる。各フィードの新しい記事を1本ずつ開き、本文が取れるかを表示する。
使い方：python3 tools/check_sources.py    （公開はしない。数分かかる）"""
import pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "updater"))
import chat  # noqa: E402

feeds = []
for shelf, rows in chat.FEEDS.items():
    feeds += [(shelf, f) for f, _ in rows]
for theme, rows in chat.LIGHT_THEMES.items():
    feeds += [("よもやま:" + theme, f) for f, _ in rows]
done = set()
for shelf, feed in feeds:
    if feed in done:
        continue
    done.add(feed)
    items = chat.items_of(feed)
    if not items:
        print(f"✕ {shelf:12} 記事が0件  {feed}")
        continue
    it = items[0]
    body = chat.article_text(it["link"])
    mark = "○" if len(body) >= 200 else "✕"
    print(f"{mark} {shelf:12} {len(items):3}件 本文{len(body):5}字  {it['title'][:30]}  {feed}")
    if len(body) >= 200:
        print("      本文の頭：", body[:120])
    time.sleep(1)
