---
status: in_progress
priority: low
---

# refactor: Claude Code フックの共通基盤を集約する

## 背景

ISSUE-25 Phase 3a (PR #91) のレビューで、フック周りの共通部分が 3 箇所に分散していることが分かった。
いずれも単体では動くが、片方だけ変えたときに沈黙した失敗になる形の重複である。
Phase 3a のスコープを大きく超えるため別 Issue に分けた。

### 1. PreToolUse プロトコル層の重複

`home/.claude/hooks/tirith-check.py` と `home/.claude/hooks/apm-install-guard.py` で、次の約 40 行が写経になっている。

- stdin から JSON を読む
- フィールドを snake_case と camelCase の両方で引くヘルパ
- deny の `hookSpecificOutput` JSON を組み立てる
- `PreToolUse` かつ `Bash` かを判定して抜けるゲート
- `tool_input.command` の型と空文字の検査

既に drift が発生している。
`handoff-sentinel.py` だけが `ensure_ascii=False` で出力しており、他 2 つは既定のままだった (`apm-install-guard.py` は PR #91 で揃えたが、揃えるという判断を毎回 3 箇所で繰り返す構造は残っている)。

共通モジュールを `home/.claude/hooks/` に置けば symlink 経由の配布に乗る。
ただし `scripts/tirith-hook` と `scripts/apm-install-guard` という独立した uv プロジェクト 2 本の lint / 型検査の対象と `.pre-commit-config.yaml` の `files:` 正規表現の両方へ追加が要る。
この追加コストは項目 2 を先に片付けると消える。

### 2. uv ハーネスの分散

`scripts/tirith-hook` / `scripts/handoff-sentinel` / `scripts/apm-install-guard` の `pyproject.toml` は、名前と説明を除いてほぼ同一である (ruff / mypy / pytest の設定、zero runtime deps、`package = false` まで一致)。その結果:

- CI job が 3 本。1 本あたり実作業 2 秒に対して job セットアップが 100 秒以上
- lockfile が 3 本。`.venv` が 3 つで計 300MB
- `.pre-commit-config.yaml` のエントリが 12 個

しかも lockfile が食い違っている。
`apm-install-guard` は ruff 0.16.1 / mypy 2.3.0、`tirith-hook` と `handoff-sentinel` は ruff 0.15.20 / mypy 2.1.0。同じ `home/.claude/hooks/` ディレクトリのファイルが別バージョンで lint されている状態。

`scripts/claude-hooks/` のような 1 プロジェクトへ集約し、`tests/test_<hook>.py` を並べる形にすれば CI job 1 本 / lockfile 1 本 / venv 1 つ / pre-commit 4 エントリになる。

### 3. 必須フック検査がイベント固定

`scripts/config-guard/src/config_guard/settings_invariants.py` の `_REQUIRED_PRETOOLUSE_HOOKS` と `_pretooluse_commands` は `PreToolUse` 1 イベントに固定されている。
`SessionStart` 系 (`handoff-sentinel.py` は session-handoff skill の発動経路そのもので、配線が外れると skill が沈黙する) を pin したくなった時点で、兄弟関数の複製を要求する形になっている。

データ形を `{イベント名: (フック名, ...)}` にしてコレクタをイベント引数付きの 1 関数へまとめれば、実装コストはほぼ変わらずに一般化できる。
`handoff-sentinel` を必須に入れるかは別判断 (個人ツールであり security guard ではない) として据え置いてよい。

## タスク

- [x] 3 つの uv ハーネスを `scripts/claude-hooks/` へ集約する (CI job / lockfile / venv / pre-commit エントリを 1 系統にまとめ、ruff と mypy のバージョンを揃える)
      集約と同時に観測フックを 4 本目として入れた。検査対象は `home/.claude/hooks/` を
      ディレクトリごと渡す形にしたので、フック名の列挙は pre-commit にも CI にも残っていない。
      バージョンは新しい側 (ruff 0.16.3 / mypy 2.3.1) へ揃えた。古い側へ揃えると
      apm-install-guard が通っていた検査より緩くなるため
- [x] PreToolUse プロトコル層を共有モジュールへ切り出し、`tirith-check.py` と `apm-install-guard.py` から使う
      `home/.claude/hooks/pretooluse.py` へ純関数だけを置く形にした。fail ポリシーは共有しない。
      tirith は環境変数の逃げ道つき fail-closed、apm は無条件 deny で、同じ関数へ潰すと倒れ方が
      静かに変わるためである。異常は problem 付きの例外で返し、文面と倒し方は各フックが持つ。
      print と `sys.exit` も持たせていないので、共有層だけを直接テストできる
- [x] 共通化後に `tirith-check.py` の変異注入を再実施する (security guard なので、共通化で pin が死んでいないことを確かめる)
      共有層 8 件 + フック側 4 件の計 12 件を 1 件ずつ隔離して適用し、全件で期待したテストが
      赤くなることを確認した。この過程で「入力の壊れ方ごとの理由文」が dead pin だったことが
      分かった。どの problem でも結果は deny なので、判定だけを見る assert では区別できない。
      両フックの入力異常テストを理由文まで見る形へ強化して塞いだ。
      あわせて symlink 経由 + PATH の `python3` (3.14.6) で live smoke を通した。pytest は
      `sys.executable` (3.12) で実パス起動するため、本番の起動形を覆っていない
- [x] `settings_invariants` の必須フック検査をイベント軸で一般化する (PR #186 で実装済み。`_REQUIRED_HOOKS` がイベントごとの dict になっている)
- [ ] 全フックの JSON 出力の `ensure_ascii` 方針を 1 箇所で決める
      値としては 4 フックすべてが `ensure_ascii=False` で揃った (PreToolUse の 2 本は共有層
      経由、`handoff-sentinel` と `instructions-loaded-log` は元から)。ただし canonical はまだ
      1 つではなく、PreToolUse 以外は各フックが独立に書いている。判定 JSON の形自体が違うので
      `pretooluse.py` への相乗りでは解けない
- [ ] 観測フックの allowlist を廃して除外集合だけにする。9 個のフィールド名を列挙しているが、
      載っていない値も `_unknown_fields` が拾うので選別を一つも行っていない。実際に効いているのは
      `transcript_path` / `prompt_id` の除外 2 件だけで、9 個の literal はバイナリ側の schema の
      再掲にあたる。JSONL の形が変わりテストの書き換えを伴うので独立させる
- [ ] pre-commit の同一 `files:` を YAML anchor へ畳む。claude-hooks の 4 エントリだけでなく
      backup-tool / config-guard / node-security-notifier にも同じ形があるので一斉に行う。
      anchor が既定値へ化けずに解決されることは実測済み (一致する正規表現なら発火し、
      非一致なら Skipped になる両方向を確認)
- [ ] フックが user スコープへ作る状態とログの寿命を決める。現在どのフックも削除機構を
      持たず、単調に増える (2026-08-28 の実測)
      - `handoff-sentinel` の state ディレクトリに 272 ファイル (`notified` 236 /
        `blocked` 28 / `provenance` 8)。最古は 7 月 3 日。`notified` と `blocked` は
        セッション単位の使い捨てフラグで、session_id は再利用されないため二度と参照されない
      - `instructions-loaded-log` の JSONL が 301KB / 724 行。上限もローテーションも無い
      - どちらも実害は現時点でディスク使用のみだが、フック自身が消す形にするか、
        別の掃除経路を持つかを 1 箇所で決める (フックごとに別々の寿命規則を持たせない)
      - ISSUE-67 の state ファイルの後始末をここへ寄せた (2026-10-02の裁定で、消す契機を作ると決めた)。2026-10-02に測ると state ディレクトリは579ファイルだった
      - 2026-10-19の実測では、`instructions-loaded-log` の JSONL が8.4MB / 13415行、`handoff-sentinel` の state ディレクトリが693ファイル (2.7MB) だった
      - `instructions-loaded-log` の hook を `"async": true` にする案は、寿命と一緒に決める。このログは headless のプローブの測定器を兼ねるので、短い `claude -p` の終了までに書き終わらず末尾が落ちると「0件」に見える。切り替える前に headless で記録の欠けを測る

## 関連

- [ISSUE-25: skill と plugin を新規 PUBLIC リポジトリへ集約し apm 配布へ移行する](../closed/25_skill%20と%20plugin%20を新規%20PUBLIC%20リポジトリへ集約し%20apm%20配布へ移行する/issue.md)
- PR #91 のレビューで検出 (Reuse / Efficiency / Altitude の 3 観点から独立に同じ箇所が挙がった)
- [ISSUE-36: refactor: CLAUDE.md を rules と skill へ分割し常時ロード量を減らす](../closed/36_CLAUDE.md%20を%20rules%20と%20skill%20へ分割し常時ロード量を減らす/issue.md)。
  - 観測フック `home/.claude/hooks/instructions-loaded-log.py` は ISSUE-36 で常設と決まり、集約と同時に
    `scripts/claude-hooks/` の 4 本目として取り込んだ
- ISSUE-58 が `handoff-sentinel` の位置づけ (security guard として扱うか) の判断を扱った。2026-10-02の裁定で、security guard としては扱わず (本 Issue の据え置きを維持)、SessionStart の配線は必須フック検査で pin すると決めた (タスクは ISSUE-84 が持つ)。必須フック検査のイベント軸への一般化は PR #186 で済んでいる
- ISSUE-67: コンテキスト閾値の通知の state ファイルの後始末を、本 Issue の寿命のタスクへ寄せた
- ISSUE-55 と ISSUE-56 (どちらも closed) が PreToolUse の 2 フックそれぞれの穴を扱った。どちらも共有層
  (`pretooluse.py`) ではなくフック固有の判定にあったため、本 Issue の集約とは独立して直した
- ISSUE-115 で tirith の PreToolUse フックを撤去し、利用者が apm-install-guard.py だけになった
  共有層 `pretooluse.py` を apm-install-guard.py へ畳んだ。上の「PreToolUse プロトコル層を共有モジュールへ
  切り出し」タスクの成果は、共有の理由が消えたため撤去後は残っていない
- ISSUE-57 (closed) が `home/.claude/hooks/herdr-agent-state.sh` の埋め込み Python の構文検査を扱っていた。
  同ファイルは `scripts/claude-hooks/` の対象 (Python フック 4 本) に入っておらず、
  取り込むかどうかは本 Issue の範囲と重なる
  (2026-10-30 に ISSUE-139 で同ファイルを撤去したので、取り込むかの問いは無くなった)
