#!/bin/zsh
# 12/3〜12/5 の変更をまとめて反映する（Mac mini で、~/sarashina-site の中で実行）。
#   cd ~/sarashina-site && unzip -o ~/sarashina-1205.zip && zsh tools/apply_1205.sh
# 何度実行しても同じ結果になる。途中で止まったら、表示を見て直してから、もう一度実行すればよい。
set -e
cd "$(dirname "$0")/.."
REPO="$PWD"
LA="$HOME/Library/LaunchAgents"

echo "== 1/6 茶話の自動実行をいったん止める（反映中に動かないように）"
launchctl unload "$LA/jp.sarashina-site.chat.plist" 2>/dev/null || true

echo "== 2/6 モデル目録・論文手帖への追加（3.2v nano thinking・TTS・ASR、JMT-Safety、guardの結果）"
python3 tools/add_202612_models.py
python3 tools/add_jmt_safety.py

echo "== 3/6 公開済みの茶話の見出しから、媒体名を外す"
python3 tools/fix_chat_titles.py | tail -3

echo "== 4/6 ビルドして、commit・push"
python3 scripts/build.py
git add assets scripts templates tools updater/*.py updater/*.plist updater/.env.example README.md data docs
git commit -m "12/3〜12/5の変更：OGP、モデル追加、テックブログ一覧、茶話を1時間ごと・お便りコーナー・▶で流れるラジオに、見出しを短く" || echo "（新しい変更はありませんでした）"
git push

echo "== 5/6 テックブログの一覧を取り込む（記事を1本ずつ読むので、はじめは2〜3分）"
python3 updater/blog_index.py

echo "== 6/6 自動実行を入れ直す（茶話は毎時7分、毎朝の更新にテックブログを追加）"
for name in chat update; do
  launchctl unload "$LA/jp.sarashina-site.$name.plist" 2>/dev/null || true
  sed "s|REPO_PATH|$REPO|" "updater/jp.sarashina-site.$name.plist" > "$LA/jp.sarashina-site.$name.plist"
  launchctl load "$LA/jp.sarashina-site.$name.plist"
done
launchctl list | grep sarashina-site || true

echo ""
echo "反映できました。お便りの受付を開く手順は CHANGES_1205.md の「最後に、手でやること」を見てください。"
