# dotfiles

自分の Mac の設定ファイルとスクリプトを管理するリポジトリ。

## セットアップ

クローンした場所で実行する。

```bash
./bootstrap.sh
```

オプションは `./bootstrap.sh --help` が示す。何を入れて何を張るかは、実行前の確認表示に出る。

`home/.gitconfig.private.example` は `~/.gitconfig.private` へ複製される (既にあれば触らない)。値は手で埋める。

ホームディレクトリに張る symlink の canonical は `bootstrap.sh` の `symlink_pairs_for` と、そこが読む配列。一覧を README に再掲すると必ず drift するので載せない。

## Claude Code の設定

`home/.claude/settings.json` は `~/.claude/settings.json` から symlink されており、リポジトリ内のファイルがそのまま live 設定になる。普通のファイルとして編集してコミットする。

Claude Code は起動中に settings.json を書き換えることがある (承認した MCP サーバの記録など)。意図しない差分はコミットせず `git checkout -- home/.claude/settings.json` で戻す。committed に置けないものの canonical は `scripts/config-guard/src/config_guard/settings_invariants.py`。

漏洩は gitleaks (検出集合は `.gitleaks.toml`) が、構造の逸脱は config-guard (検査項目は `scripts/config-guard/src/config_guard/cli.py` の docstring) が、pre-commit と CI の両方で検出する。

## apm による skill と plugin の配信

Claude Code の skill と plugin は apm (Agent Package Manager) で配る。宣言は `home/apm.yml`、解決した commit と content hash の pin は `home/apm.lock.yaml`。

- 依存は commit SHA で pin して再現性を担保する。pin の形は config-guard が検査する
- `bootstrap.sh` が `home/` で `apm install --frozen` を実行する
- 展開先と fetch キャッシュは再生成物なので `home/.gitignore` で除外する
- 展開物の整合性は `home/` で `apm audit --ci` を手で回して確かめる。CI と pre-commit では回していない

## テスト

検査はコミット時の pre-commit と、main への push と PR で走る CI の2段で回す。

- pre-commit の hook は `bootstrap.sh` が `pre-commit install` で入れ (`--dotfiles-only` では入れない)、必要なツールは `home/.Brewfile` が入れる。何が走るかの canonical は `.pre-commit-config.yaml`。手元で全件を回すときは `pre-commit run --all-files`
- CI の canonical は `.github/workflows/test.yml`。pre-commit の検査の多くを `--no-verify` に対する backstop としてミラーする。開発機でしか成り立たない hook (禁止語リストなど) はミラーしない。理由は各 hook のコメントが持つ
- bats のスイート (`scripts/tests/`) は pre-commit に載っておらず、CI だけが回す。手元で CI と同じ条件にするときは `CI=true scripts/ci/run-bats.sh scripts/tests/` を使う (前提の不在による skip を失敗として扱う)
