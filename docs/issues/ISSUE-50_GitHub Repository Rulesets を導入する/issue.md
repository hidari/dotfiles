---
status: open
priority: low
---

# feat: GitHub Repository Rulesets を導入する

## 背景

`main` を常に動く状態に保ち、変更を必ず PR 経由にするためのガードレールを Repository Rulesets
で敷く。目的・採用するルール・見送る項目・未確認事項は同ディレクトリの
[github-rulesets-design.md](github-rulesets-design.md) が canonical で、本文では再掲しない。

本 Issue は dotfiles で実施する分と、そこから他リポジトリへ展開する分を追う。

## dotfiles の現況 (2026-08-27 実測)

設計文書は新規導入を前提に書かれているが、dotfiles には既に ruleset `protect-main` が active で
動いている (2026-08-12 作成)。作業になるのは差分だけで、設計文書が求める項目の過半は充足済み。

| 設計文書が求めるもの | dotfiles の現況 |
| --- | --- |
| 直接 push の禁止 (PR 必須) | 充足。直近 40 コミットに直 push は無い |
| force push のブロック | 充足 |
| ブランチ削除の禁止 | 充足 |
| 必要な承認数 0 | 充足 |
| linear history 必須 | 未設定。`allow_merge_commit` も true のままで、履歴にも merge commit が 2 件ある (2026-08-28 実測。起票時は「許可されたマージ方式が squash のみ」と書いていたが誤り) |
| 必須ステータスチェック | 未設定 |
| bypass list は原則空 | 未充足。User 1 名が always で入っている |
| 集約ジョブ | 存在しない。`test.yml` の 10 ジョブはすべて独立で `needs` を持たない |
| 適用タスクの置き場 | 設計文書が指名する `justfile` が dotfiles に無い |

classic の branch protection API は 404 を返す。ruleset は別系統で classic に出ないため、
classic だけで判定すると「保護なし」と誤読する。

展開先の候補として 2026-08-27 に実測した agentic-coding-tools は、ruleset が空で classic も
404 だった。あちらは差分ではなく新規導入になる。

2026-09-01 に測り直したところ、この記述は既に古い。classic は今も 404 (rc 1) だが、
`rules/branches/main` は `deletion` / `non_fast_forward` / `pull_request` /
`required_status_checks` の 4 rule を返す。あちら側の作業で `protect-main` が入ったためで、
下のタスク「agentic-coding-tools へ展開する」は展開ではなく既に入っているものの確認になる。
classic だけを見ると今も 404 なので、上の判定手順を使わないと「まだ空」に見える点も同じ形で
ある。

## 着手前に確認すること

- 必須ステータスチェックを入れると、CI の不安定さがそのままマージのブロックになる。
  Issue 37 が未着手なので、どちらを先にやるかを決める
- `require_extra_approval_for_unattributed_changes` が true で入っている。承認数 0 の運用と
  どう噛み合うかを確認する。追加承認を要求する条件に当たると、承認できないまま詰む
- bypass list を空にしたときに詰む経路が無いか。`dev-workflow:in-repo-issue` の Phase C/D は
  既定で main へ直接 commit してクローズする設計で、skill 側に feature PR へ同梱する代替経路が
  ある。dotfiles は既に代替経路で運用できているが、展開先では経路の確認が要る
- 2026-11-13に仕分けた分で、別のリポジトリから届いた。必須のステータスチェックを integration_id (Actions のアプリ) に結び付けておくと、PAT で名前だけを合わせた偽の success は通らない。ただしワークフローの中の GITHUB_TOKEN で出したステータスは同じアプリから来るので、これは防げない (ドキュメントのみ)。仕分けたセッションの解釈: 下のタスクにある `protect-main` へ必須ステータスチェックを足すとき、チェックの出し手をどう縛るかの材料になる
- 2026-11-15に仕分けた分で、別のリポジトリから届いた。下敷きにしたリポジトリの main の ruleset に pull_request の rule が無く、dev-workflow の skill は「PR 必須でない」と読む状態だった (実測。報告元はそちらを直していない)。仕分けたセッションの解釈: ruleset を展開した先で pull_request の rule の有無を確かめる段が要る
- 2026-11-24に仕分けた分で、別のリポジトリから届いた。ruleset の required_status_checks が check の名前だけで照合していると、checks: write を持つ App が同名の check を作れる。integration_id で固定したくても、fine-grained のトークンに checks の読み取りの権限が無いと発行元の id を読めず、取り違えると全 PR の merge が止まるので推測で入れられない (実測: check-runs の API が403)。同じまとめの報告者の提案: ruleset の integration_id の値は classic の資格情報か画面で読む手順を残す (ドキュメントのみ)。仕分けたセッションの解釈: 2026-11-13の項 (integration_id に結び付けると、名前だけを合わせた偽の success は通らない) を入れるときに、id をどこから読むかの制約にあたる。fine-grained のトークンに Checks の権限が無い件は ISSUE-147 にある

## タスク

- [ ] 設計文書の未確認事項を検証し、ラベルを更新する
- [ ] 集約ジョブ名の規約を決める。置き場を skill / rules / スクリプトのどれにするかも決める
- [ ] dotfiles の `test.yml` に集約ジョブを追加する
- [ ] dotfiles の `protect-main` に必須ステータスチェックと linear history を足す
- [ ] リポジトリ設定の「Allow merge commits」を OFF にする
- [ ] bypass list の扱いを決める。空にするか、逃げ道として残すか
- [ ] タグ用 ruleset を作る。着手前に ISSUE-133 の作業の規範の節にある、別のリポジトリでの実測 (2026-10-22着) を読む。作成を止めない形なら bypass が空でも GitHub Actions のタグの push が通ること、pattern に当たる探針のタグは二度と消せないこと、効き目を読み直すエンドポイントが無いことが書いてある
- [ ] ruleset の JSON をエクスポートし、汎用定義として dotfiles へ配置する。対象リポジトリの
      一覧は実行時に取得し、JSON へ列挙しない
- [ ] 適用タスクの置き場を決める。`justfile` を新規に入れるか、既存のスクリプト群へ寄せるか
- [ ] agentic-coding-tools へ展開する
- [ ] 残りのリポジトリへ展開する
- [ ] 既存の行の多くが文の途中で改行している (markdown-practices.md の「書式」節に反する)。段落と箇条を1行につなげる。2026-11-24の仕分けのゲートで見つかった

## 関連

- Issue 37。必須ステータスチェックを入れると、ツール取得の一時障害がそのままマージのブロックに
  なる。着手順に影響する
- ISSUE-54 が gitleaks の検出網の穴を扱う。うち 1 件は merge commit の内容が CI の走査から
  漏れる問題で、本 Issue の「Allow merge commits を OFF にする」が入口を塞ぐのに対し、
  そちらは検査側の層を足す。両方あって多層になるので、どちらかで代替しない
- ISSUE-98: Python 系の job を matrix でまとめる案が job 名を変える。どちらが先でもよく、
  後から着手する側が名前を合わせる (影響の範囲はあちらが持つ)
- agentic-coding-tools の ISSUE-48: 保護ブランチの判定手順が in-repo-issue skill の
  ライフサイクル節の内側にあり、Issue を扱っていない文脈からは到達しない。この Issue が
  ruleset を足すほど classic API だけの判定は外れるので、手順へ入る辺はあちらが作る
- ISSUE-133: 全リポジトリ向けの規範の候補。作業の規範の節にタグ用 ruleset の実測を持ち、タグの ruleset のタスクから参照した
