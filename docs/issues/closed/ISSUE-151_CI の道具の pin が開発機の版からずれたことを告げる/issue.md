---
status: closed
---

# feat: CI の道具の pin が開発機の版からずれたことを告げる

## クローズ理由 (2027-01-02)

ISSUE-101 へまとめた。固定した版の遅れを告げる同じ仕組みで、比べる相手が上流か開発機かだけが違う。残っていたタスクのうち引き継ぐものは、まとめ先のタスクへ移した。

## 背景

CI は検査の道具を版で固定していて、その版は「開発機と揃える」とコメントで宣言している。揃っていることを確かめる仕組みは無く、ずれても誰にも告げられない。

### 実例 (2027-01-01)

開発機で Homebrew の道具を更新したところ、開発機の shellcheck 0.12.0 が `bootstrap.sh` に SC2337 を報告した。CI の pin は 0.11.0 で、同じコードを通していた。このとき CI の pin を見直すと、ast-grep は 0.44.1 (開発機は 0.51.4)、mise は 2026.7.0 (開発機は 2026.12.23) まで離れていた。3つとも同じ PR で手で揃えた (PR #360)。気づいたのは、道具の更新を人が頼んだからである。

### 対象 (2027-01-02に数えた)

`.github/` で「開発機と揃える」と宣言している pin は6つある。2027-01-02の時点では、6つとも開発機の版と一致している。

- shellcheck: `.github/workflows/test.yml` の `shellcheck_version`
- Pester: 同じファイルの pester job の `$version`
- ast-grep: `.github/actions/setup-ast-grep/action.yml` の `ast_grep_version`
- mise: `.github/actions/setup-mise/action.yml` の `mise_version`
- gitleaks: `.github/actions/setup-gitleaks/action.yml` の `gitleaks_version`
- bats: `.github/actions/setup-bats/action.yml` の `bats_sha`。版ではなくコミットの SHA で固定していて、版はコメントにしか無い

数えるときは宣言のコメントで引く。`_version="…"` の形で引くと、SHA で固定した bats と PowerShell の変数で書いた Pester が落ちる。

### ずれ方は2通りある

- 開発機の側が浮いている5つ (shellcheck、ast-grep、mise、gitleaks、bats)。開発機の版は Homebrew が決め、`brew upgrade` のたびに動く。CI の側からは開発機の版が見えないので、比べられるのは開発機の上だけになる
- 両側が追跡ファイルで固定されている1つ (Pester)。開発機の側は `bootstrap.sh` の `install_pester` が版を持ち、互いを指すコメントで揃えている。こちらは追跡ファイルどうしの比較なので、CI でも検査できる

### 今ある仕組みが届かないところ

- `mise-update-check.yml` が週次で調べるのは `home/.config/mise/config.toml` の pin で、CI の道具の pin は見ていない

## タスク

- [ ] 検査をどこで走らせるかを決める。候補は、SessionStart の guard-health のプローブ、開発機だけで動く pre-commit の hook (禁止語リストの hook と同じく CI へは写さない)、CI が除外する開発機専用の bats のテスト。プローブにするなら、道具ごとに子プロセスを起動する待ち時間が積み上がり、告知は subagent へ届かないので、ISSUE-83 と ISSUE-71 が先に効く
- [ ] pin の値を検査からどう読むかを決める。値は YAML の中のシェル (Pester は PowerShell) の変数として書かれている。正規表現で拾わずに済むよう、値を両方が読めるデータの置き場へ出すかを含めて決める
- [ ] 開発機の版が CI の pin より新しいときと古いときで、告げる文面と直し方を分けるかを決める (新しいときは CI の pin と sha256 を上げる。古いときは開発機を上げる)
- [ ] Pester の2箇所の版が一致することを、追跡ファイルどうしの検査として足す
- [ ] 決めた形で検査を実装し、pin を1つずらした状態で告げることを確かめる

## 関連

- ISSUE-101: apm の pin が上流の最新から遅れたことを告げる件。pin の遅れを告げる点が同じで、比べる相手が上流か開発機かが違う
- Issue 37: ツール取得の一時障害で CI が落ちるのを減らす件。同じ取得の手順を扱う
- ISSUE-83 と ISSUE-71: SessionStart で告げる形を採るときの前提。プローブが逐次に走り待ち時間の上限が積み上がる件と、告知を subagent へ届ける件
- ISSUE-94: Brewfile の構文と記法を検査する件。開発機の道具の入れ方を扱う
