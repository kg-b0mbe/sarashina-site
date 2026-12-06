#!/usr/bin/env python3
"""Mac mini の「たまっていくもの」を見張って、決めた期間を過ぎたものを片づける（LIFECYCLE.md の決まりどおり）。

  python3 tools/housekeeping.py            # 見るだけ（何がどれだけあるか、片づけたら何が減るかを表示）
  python3 tools/housekeeping.py --apply    # 決まりどおりに片づける（毎日 4:37 に launchd が実行）

消すのは「作り直せるもの」と「期限を過ぎた一時ファイル」だけ。
モデル（GGUF）・.env・data/ の中身・git に記録済みの履歴は消さない。
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HOME = Path.home()
SITE = Path(__file__).resolve().parent.parent
AUDIO = Path(os.path.expanduser(os.environ.get("CHAT_AUDIO_DIR", "~/sarashina-audio")))
LOGS = sorted(Path("/tmp").glob("sarashina-*.log"))
LOG_MAX = 20 * 1024 * 1024      # ログはこれを超えたら
LOG_KEEP = 5 * 1024 * 1024      # 最後のこれだけ残す
TEMP_DIRS = [(HOME / "sarashina-compare", 30), (HOME / "sarashina-tts-sample", 7)]  # (場所, 残す日数)
DISK_WARN_GB = 20


def size(p):
    p = Path(p)
    if not p.exists():
        return 0
    if p.is_file():
        return p.stat().st_size
    total = 0
    for root, _, files in os.walk(p, onerror=lambda e: None):
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return total


def gb(n):
    return f"{n / 1024 ** 3:.2f} GB" if n >= 1024 ** 3 else f"{n / 1024 ** 2:.1f} MB"


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)


def trim_log(p, apply):
    s = p.stat().st_size
    if s <= LOG_MAX:
        return 0
    if apply:
        with open(p, "rb") as f:
            f.seek(-LOG_KEEP, os.SEEK_END)
            tail = f.read()
        with open(p, "wb") as f:  # 書き込み中のプロセスがいても壊れないよう、同じファイルを短くする
            f.write(b"...(housekeeping: older lines removed)...\n" + tail)
    return s - LOG_KEEP


def old_files(d, days):
    if not d.exists():
        return []
    cut = time.time() - days * 86400
    return [p for p in d.rglob("*") if p.is_file() and p.stat().st_mtime < cut]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    act = "片づけ" if a.apply else "片づけると"
    freed = 0

    st = shutil.disk_usage("/")
    print(f"ディスク：空き {gb(st.free)} / 全体 {gb(st.total)}")

    print("\n[ログ] /tmp/sarashina-*.log（20MBを超えたら、最後の5MBだけ残す）")
    for p in LOGS:
        n = trim_log(p, a.apply)
        freed += n
        print(f"  {p.name}: {gb(p.stat().st_size)}" + (f"  → {act} {gb(n)} 減" if n else ""))

    print("\n[音声リポジトリ] 上書きで要らなくなった古い音声（git の手元の控え）を消す")
    if (AUDIO / ".git").exists():
        before = size(AUDIO / ".git")
        if a.apply:
            git(AUDIO, "reflog", "expire", "--expire=now", "--all")
            git(AUDIO, "gc", "--prune=now", "--quiet")
            after = size(AUDIO / ".git")
            freed += before - after
            print(f"  .git: {gb(before)} → {gb(after)}")
        else:
            print(f"  .git: {gb(before)}（公開中の音声は {gb(size(AUDIO) - before)}。差の多くが片づけで減る）")
    else:
        print("  （まだありません）")

    print("\n[サイトのリポジトリ] 履歴は消さず、まとめ直して小さくする（git gc）")
    before = size(SITE / ".git")
    if a.apply:
        git(SITE, "gc", "--quiet")
        after = size(SITE / ".git")
        freed += max(0, before - after)
        print(f"  .git: {gb(before)} → {gb(after)}")
    else:
        print(f"  .git: {gb(before)}")

    print("\n[一時ファイル] 聞き比べ・試し聞きの出力（決めた日数を過ぎたら消す）")
    for d, days in TEMP_DIRS:
        olds = old_files(d, days)
        n = sum(p.stat().st_size for p in olds)
        if a.apply:
            for p in olds:
                p.unlink()
        freed += n
        print(f"  {d.name}（{days}日）: 全体 {gb(size(d))}" + (f"  → {act} {len(olds)}件・{gb(n)} 減" if olds else ""))

    print("\n[見るだけ] ホームの大きいもの（上位12。ここは自動では消さない）")
    items = []
    for p in HOME.iterdir():
        if p.name in (".Trash",) or p.is_symlink():
            continue
        items.append((size(p), p.name))
    for n, name in sorted(items, reverse=True)[:12]:
        print(f"  {gb(n):>10}  {name}")

    print(f"\n{'片づけで' if a.apply else '片づけると'} 約 {gb(freed)} 空きます。")
    if shutil.disk_usage("/").free < DISK_WARN_GB * 1024 ** 3:
        print(f"⚠ 空きが {DISK_WARN_GB}GB を切っています。上の「見るだけ」の大きいものを確かめてください。")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
