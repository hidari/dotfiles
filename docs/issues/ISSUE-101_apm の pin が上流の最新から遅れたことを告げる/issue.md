---
status: open
priority: medium
---

# feat: apm の pin が上流の最新から遅れたことを告げる

## 背景

ISSUE-97 のタスクと実例を切り出し、ISSUE-53 を待たずに進める (2026-09-17、ユーザーの裁定)。
担当の範囲は、ISSUE-53 が持つ横断スイープの報告項目の 1 つにあたる。

### 実例 (2026-09-17)

`home/apm.yml` の agentic-coding-tools の pin は v0.7.0 のままで、上流は 2026-09-16 に v0.8.0 を
出していた。v0.7.0 から v0.8.0 で変わった SKILL.md は 5 つあり、配布済みの 5 つはすべて v0.7.0 と
バイト単位で一致し、v0.8.0 とは一致しない。上流のセッションからの連絡で気づいた。

### 実例: 上流のパス配置が変わった (2026-10-19)

mizchi/skills は pin した d7999453 のあと、`testing/` `tooling/` `meta/` などの分類ディレクトリを畳んで skill を直下へ並べた。HEAD (2026-10-18の ab4eb2f7) では `testing/` が404を返す。`home/apm.yml` が pin しているパス (`mizchi/skills/tooling/justfile` など) は HEAD に存在しない。

この形は版の差ではなく、pin したパスが上流の最新に無いという遅れ方になる。2026-11-10に4本 (empirical-prompt-tuning / ast-grep-practice / apm-usage / justfile) のパスを直下の配置へ書き換え、ab4eb2f7 へ揃えた (PR #300)。この実例の遅れは解消したが、気づいたのは仕分けの途中で人が上流を見たからで、タスクの1つ目の問い (apm outdated / apm update が報告できるか) は残る。`apm outdated` / `apm update` がこれを報告できるかは、タスクの1つ目で確かめる。pin を上げるときは、パスを新しい配置へ書き換えてから SHA を揃える。

GitHub の compare API で距離を測るときは、`files` が300件で切られる。切られた一覧を「変わったファイルが無い」と読まないこと。

### 今ある経路と、足りなかった理由

- 上流の release 手順は、release を切ったら消費側 (dotfiles の `home/apm.yml`) の pin を揃えるよう
  促す段を持つ。今回気づけたのはこの経路で、release を切ったセッションが連絡を送るかに依存する
- README の「apm による skill 配信」節は「upstream 追従は `apm outdated` / `apm update` で確認・
  更新する」と書くが、誰も起動しない
  - 2026-12-05の README の見直しで、確かめていない手順なのでこの文を消した。タスクの1つ目で確かめた結果は、README へ戻すかを含めて置き場から決める
- config-guard の `apm_pins` は、pin が上流の最新かを「覆わない」と docstring に明記している
- guard-health の登録済みプローブ (`guard_probes.PROBES`) にも鮮度を見るものは無い。`apm` の
  プローブが見るのは apm ガードの shim の位置である
- 追跡下で `apm outdated` を呼ぶ配線は無い

上流 ISSUE-32 の設計表は、層 0 に「消費側 pin の鮮度」を置き、担当を両リポジトリとしている。
一方で spec は、層 3 (横断スイープ) の報告項目にも「pin と上流 main の距離」を置いている。

### GitHub Actions の pin (2026-09-29に射程へ足した)

ワークフローと composite action が SHA で pin した GitHub Actions も、同じく上流から黙って遅れる。ユーザーの判断で、この Issue の射程を広げた。

- 実例: actions/checkout は v7.0.1 が2026-07-20に出ていたのに、v7.0.0 の pin のまま約2か月気づかなかった。気づいたのは別の変更のレビューでの偶然で、PR #239 で上げた。同じ日の時点で、setup-uv の composite は v8.3.1 を pin しているが、上流の最新は v10.2.0 (2026-09-21公開) でメジャー版が2つ進んでいる
- dotfiles の Actions の pin は Dependabot で扱うと決めた (ユーザーの判断)。`.github/dependabot.yml` が github-actions の更新を週次で PR にし、SHA と行末の版の注記を一緒に上げる。外部 action を使う場所をすべて覆うことは `scripts/tests/ci-wiring.bats` が pin する。Dependabot の PR ごとに CI が回るので、minor と patch はディレクトリごとに1本の PR へまとめている (groups はディレクトリをまたがない)
- Dependabot が上げるのは uses で参照した action だけである。.github/actions の composite のうち、ツールを curl で取得して版と sha256 をシェル変数で固定しているもの (2026-09-29時点で ast-grep、neovim、mise、bats、gitleaks の5つ) は Dependabot の外にあり、鮮度を知らせる経路が無いまま残る
- Dependabot の cooldown (公開直後の版を提案しない) は、github-actions では使えない (公式ドキュメントの対応表)。改ざんされた版がすぐに PR になりうるので、Dependabot の PR も中身を読んでからマージする
- 2026-10-31の仕分けで届いた。別のリポジトリからの報告で、Dependabot は、SHA pin の行末の注記が曖昧な tag (`# v4`) だと注記を書き換えない。v6.4.0の SHA に `# v4` が付いていて、マージ後も v7.1.0の SHA に `# v4` が残った (実測)。報告者の提案: 注記は正確な版で書き、規範か lint に入れる

### 切り出した理由

ISSUE-53 は、配布先の母数の定義から始まる。この Issue が見るのは dotfiles の manifest なので、
母数の問いを要しない。

### 前例

- `mise-update-check.yml` は、exact pin したツールの更新を週次で調べ、単一の GitHub Issue を
  更新し続ける。報告するかは互換範囲の更新だけで決め、メジャー越えは単独では黙る。常時開いた
  通知はやがて見られなくなるため (`scripts/mise-update-notifier/README.md`)
- 同じ README は、exact pin こそが素の `mise outdated` を無力化すると記録している。SHA で pin した
  apm の manifest でも同じことが起きうる
- `scripts/node-security-notifier` は、LaunchAgent で日次に起動するローカルの定期経路である。ISSUE-131 で macOS への通知をやめ、日次の取得結果を状態ファイルへ書いて SessionStart のプローブ (guard_probes) が pin と比べて告げる形にした。この Issue と同じ「告げる経路はあるが誰も見ない」への手当てなので、apm の pin でも同じ形が採れる

### 上流の版が CalVer へ移る (2026-10-23の連絡)

2026-10-31の仕分けで届いた。agentic-coding-tools のセッションから受け箱経由で届いた連絡。

- agentic-coding-tools は次の release から版を CalVer (`vYYYY.M.N`) に移すと決めた (agentic-coding-tools の ISSUE-96)。canonical は上流の release skill の「バージョン規則」節 (実測)
- `home/apm.yml` の pin の行末の注記は `# v0.20.0` から `# v2026.10.0` の形に変わり、pin の機構は SHA のまま変わらない。報告者が git grep した範囲では、dotfiles に注記を正規表現で読むコードは見つからなかった (実測)
- 下の「鳴る条件と黙る条件」は0.xで毎回 minor が上がる前提で書いてある。CalVer では v0.20.0から v2026.10.0への上げが major の差に見え、以後は月替わりで minor、同じ月の中で patch が上がるので、前例の互換範囲の規則を写すと鳴り方が変わる (推測)。報告者の提案: CalVer を前提に決める

### 2026-10-30 の変化

ISSUE-139 で nvim を撤去し、`.github/actions/setup-neovim` も消えた。curl で取得して版をシェル変数で固定している composite は、ast-grep、mise、bats、gitleaks の4つになる。背景の一覧は5つとも sha256 で固定しているように書いているが、bats は commit SHA で固定していて sha256 の検証を持たない (2026-10-30 に setup-bats/action.yml を読んで確かめた)。

## 決めること

- 対象の範囲。manifest は agentic-coding-tools のほかに、第三者の上流 (mizchi/skills と
  yusukebe/ax) も SHA で pin している。mizchi/skills は別製品の接頭辞付き tag しか持たないので、
  tag の差では距離を表せない。GitHub Actions の pin は、dotfiles では Dependabot で扱うと決めた。開発環境のベースを配る先のリポジトリ (ISSUE-53) も Dependabot に揃えるか、CI の費用に合わせて別の経路にするかは未決
- 基準点。上流 main か、最新の release か。spec の報告項目は main との距離で、release を
  切った直後以外は両者が分かれる。決めた方へ、ISSUE-53 の記述も揃える
- 鳴る条件と黙る条件。agentic-coding-tools の release は 0.x で、毎回 minor が上がる。前例の
  互換範囲の規則をそのまま写すと、v0.7.0 から v0.8.0 は単独では黙る。release ごとに鳴らすと、
  pin を上げるまで通知が開く。前例も更新を取り込めば閉じるので、常時開くのは pin を意図して
  上げない場合に限る。黙らせる軸は、前例と同じく閉じる条件が成り立つかで選ぶ
- pin の版の読み方。pin の行末の tag 注記は手書きで、上流の agentic-coding-tools の ISSUE-36 は同じ形の注記が実体と
  食い違っていた記録を持つ。版は SHA から導出し、注記を判定に使わない形にするか。注記を
  残すなら、SHA との食い違いの検出もこの Issue が持つ
- 告げる経路と、上流との分担。
  - 上流の release 手順に役割を持たせるか、dotfiles 側の pull だけで持つか。pull だけで持つなら、
    上流 ISSUE-32 の層 0 のこの行を引き取ったことを上流へ伝えるかも決める
  - pull の候補は、週次の CI、LaunchAgent、SessionStart のプローブ
  - 週次の CI なら、前例の Issue 更新の step を 2 本目の workflow へ写さず、共有する形を決める
  - SessionStart なら、告知は subagent へ届かない。上流への問い合わせが要るので、待ち時間の
    上限と、オフラインを「見ていない」として出す形も決める
  - ここで決めた経路を、ISSUE-53 の写しの告知も使えるか
- 添える中身。中身を添えない警報は、中身を見ないまま更新を促す装置になる。上流の release
  手順は、release note に配布物の変更一覧と前回 tag からの commit range を必ず入れると定めている
  ので、pin の tag から最新 tag までの release note を引ける。自前で commit range と touched paths
  の要約を作るなら、ISSUE-53 の「由来 SHA が古い」の報告と共有し、先に作った側の形をもう一方が使う

## タスク

- [ ] SHA で pin した manifest に対して `apm outdated` が何を報告するかを確かめ、結果に合わせて
      README の「apm による skill 配信」節を直す
  - CalVer の tag でも確かめる。tag の形式を変えたあとの apm の振る舞いは、まだ誰も測っていない (推測)
- [x] dotfiles の GitHub Actions の pin に Dependabot を入れる
- [ ] 対象の範囲、基準点、鳴る条件と黙る条件を決める
- [ ] 告げる経路と上流との分担を決める
- [ ] 実装し、鳴る側と鳴らない側の対照で確かめる。上流はどちらも v0.8.0 に固定する。鳴る側は
      pin を c80627f の `home/apm.yml` のまま、鳴らない側は pin を v0.8.0 が指す commit
      (ac85917。tag オブジェクトの SHA ではない) にした組で再現する。第三者の上流は、決めた
      範囲に合わせて除くか固定する
- [ ] CI が「開発機と揃える」と宣言して固定している道具の版が、開発機からずれたことも同じ仕組みで告げる。対象の6つと、値の読み方、走らせる場所の候補は ISSUE-151 が持つ (ISSUE-151 から)
- [ ] Pester の版は `bootstrap.sh` と `test.yml` の2箇所が追跡ファイルで持つので、一致を追跡ファイルどうしの検査で確かめる (ISSUE-151 から)
- [ ] `.node-version` で版が切り替わるリポジトリの版を、security リリースと比べる対象に入れるかを決める (ISSUE-136 から)

## 関連

- ISSUE-97: 開発環境のベースを配る構想。この Issue のタスクと実例の出所
- ISSUE-53: 横断スイープ (層 3) の担当。報告項目のうち pin と上流 main の距離はこの Issue が持つ
- agentic-coding-tools の ISSUE-32: 層 0 と層 3 の両方に pin の鮮度を置いている
- agentic-coding-tools の ISSUE-36: 型 6 (配布層自体) の 1 回目の実例を持つ
- ISSUE-139 (closed): nvim を撤去した。setup-neovim の composite はそこで消えた
