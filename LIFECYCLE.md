# データの持ちかた（ライフサイクル）

Mac mini のディスクを埋めないための決まり。毎日 4:37 に `tools/housekeeping.py --apply` が片づける。
`python3 tools/housekeeping.py`（`--apply` なし）で、いま何がどれだけあるかを見られる。

| もの | 置き場所 | 残す期間・量 | 片づけ方 |
|---|---|---|---|
| 茶話の回（季節・天気） | data/chat.json | 7日 | chat.py が毎回 |
| 茶話の回（よもやま） | data/chat.json | 14日 | chat.py が毎回 |
| 茶話の回（お便り）※1205以降 | data/chat.json | 30日 | chat.py が毎回 |
| 茶話の回（AI・論文） | data/chat.json | ずっと（全体で3000回まで） | chat.py が毎回 |
| 茶話の音声 | sarashina-audio（GitHub Pages） | 7日（`CHAT_AUDIO_KEEP_DAYS`） | chat_audio.py が毎回上書き |
| 音声の古い控え | ~/sarashina-audio/.git | 残さない | 音声を送るたびに git gc |
| お便り（届いたもの）※1205以降 | Googleスプレッドシート | 運営者が決める | 手で |
| お便り（判定の控え） | 手元の state | 読んだ・読まない分は直近50件だけ。読んだ本文は消す | chat.py が毎回 |
| ログ | /tmp/sarashina-*.log | 20MBを超えたら最後の5MBだけ | housekeeping 毎日 |
| 聞き比べの出力 | ~/sarashina-compare | 30日 | housekeeping 毎日 |
| 試し聞きの音声 | ~/sarashina-tts-sample | 7日 | housekeeping 毎日 |
| サイトの git 履歴 | ~/sarashina-site/.git | 消さない（まとめ直すだけ） | housekeeping 毎日 git gc |
| モデル（GGUF） | ~/models など | 消さない | 手で |

空きが 20GB を切ると、housekeeping のログに ⚠ が出る。
茶話を1時間ごとにする前（sarashina-1205 を反映する前）に、この仕組みを入れておく。
