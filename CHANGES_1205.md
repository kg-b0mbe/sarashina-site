# 12/3〜12/5 の変更まとめ

## 反映のしかた（Mac mini）

```
cd ~/sarashina-site && unzip -o ~/sarashina-1205.zip
zsh tools/apply_1205.sh
```

これだけで、下の「変わること」がすべて反映されます。

## 変わること

1. **リンクのカード（OGP）**：Xなどにリンクを貼ると、絵と説明つきのカードが出る（`assets/ogp.jpg`、`tools/make_ogp.py`）。
2. **モデル目録**：Sarashina3.2v nano thinking・Sarashina3.2 TTS・Sarashina3.2 ASR を追加。年譜に3.2v nano thinking の追加を記録。分類「音声認識」を新設。公開日は「2026-12」の仮置き。
3. **論文手帖**：JMT-Safety（日本語マルチターン安全性ベンチマーク）を追加。Sarashina3 guard の説明に公式ブログの結果（F1 68.1）を追記。
4. **テックブログ**：論文手帖に、SB Intuitions テックブログの記事一覧（種類・チームで絞り込み）。「どのチームが、どの分野を書いているか」の表（マスを押すとその記事に絞り込み）と、「いつ、どの分野の記事が出たか」の時系列の図つき。モデル目録から関連記事へリンク。毎朝自動で取り込み（`updater/blog_index.py`）。DevRelチームなどの note も、`data/blog_sources.json` に RSS を書けば同じ表と図に入る（noteの点は白抜き、一覧には「note」の印）。
5. **茶話**
   - 1時間ごと（毎時7分、1日24回）。深夜は静かな入り。
   - お便りコーナー（9・12・15・18・21時）。お便りがない日は1回だけ「番組からのお題」（届いたふりはしない）。
   - ページは▶を押すと最新の回から声で流れ、終わると前の回へ続く。ON AIRが点滅。
   - 見出しを28字以内に要約し、末尾の媒体名（（産経）（Nスタ）など）を外す。
   - よもやまから告知・中継案内を外し、天気の見出しから予報士名を外す（12/3分、反映済み）。

## 最後に、手でやること：お便りの受付を開く

ここまでで、お便りコーナーは「お題」で回り始めます。投稿欄は、次をやるまで出ません。

1. **ブラウザ**：Googleスプレッドシートを新しく作り、「拡張機能 → Apps Script」に `tools/mailbox_apps_script.gs` の中身を貼って保存。
2. **Mac mini**：合言葉を作る `python3 -c "import secrets;print(secrets.token_urlsafe(24))"`
3. **ブラウザ**：Apps Script の「プロジェクトの設定 → スクリプト プロパティ」に `TOKEN` = 2の合言葉。
4. **ブラウザ**：「デプロイ → 新しいデプロイ」→ 種類「ウェブアプリ」、実行ユーザー「自分」、アクセス「全員」。URLを控える。
5. **Mac mini**：`updater/.env` に `CHAT_MAIL_URL=（4のURL）` と `CHAT_MAIL_TOKEN=（2の合言葉）` を書き足す（合言葉はチャットやGitHubに貼らない）。
6. **Mac mini**：投稿欄を出す
   ```
   cd ~/sarashina-site
   printf '{\n  "post_url": "（4のURL）"\n}\n' > data/mailbox.json
   python3 scripts/build.py && git add data/mailbox.json docs && git commit -m "お便りの受付を開く" && git push
   ```
7. 自分でお便りを1通送り、次のお便りコーナー（9・12・15・18・21時）で読まれるか確かめる。

## note（DevRelチーム）を数に入れる

`data/blog_sources.json` の `"rss"` に、noteのアカウントのRSS（`https://note.com/アカウント名/rss`。マガジンなら `https://note.com/アカウント名/m/マガジンID/rss`）を書いてから、
```
python3 updater/blog_index.py
```
を実行する。noteの記事はチーム名を「DevRelチーム」として数える。

## 気になったら

- 音声リポジトリが重いと感じたら、`updater/.env` に `CHAT_AUDIO_KEEP_DAYS=3`。
- テックブログのチーム名や分類が違っていたら、`data/blog.json` のその記事を直して `"fixed": true`。
- Xのカードが古いままなら、URLの最後に `?v=2` を付けて貼る。
