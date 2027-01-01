# AGENTS.md

## プロジェクト概要

dotfiles はユーザーが自身のMacの設定ファイルなどを管理するためのリポジトリで、プロダクトではありません。
リポジトリはGitHub上で Public で、第三者と共有可能な内容のみを含みます。

## 基本原則

- ボーイスカウトルールに必ず従う（定義は user スコープの `~/.claude/CLAUDE.md` が canonical で、ここでは再定義しない）
- マシンを健全な状態に保つことに重点を置く
- マイルストーンで計画しない。Issue は優先度で並べる。優先度は issue.md の frontmatter の `priority` に書き、起票のときに値を選ぶ（in-repo-issue の skill が定める frontmatter に、このリポジトリが足している項目）
  - `high`: 放置すると作業が止まる、秘密や個人情報が露出する、マシンを組み直せなくなる
  - `medium`: 放置すると気づかないまま劣化する（検査が無音で効かない、更新の遅れに気づけない）
  - `low`: 不便が残るだけ。数が増えてきたら閉じる候補にする
- リポジトリも Issue も太らせない
  - 古くなった Issue と、些細で影響度の低い Issue は閉じる。まとめられるものはまとめる
  - 起票の前に、マシンの健全性に効くかを確かめる。効かないものは起票しない

## [MUST] このリポジトリでの作業規約

- superpowers の spec / plan は Issue ディレクトリ配下へ `<ID>-spec.md` / `<ID>-plan.md` として置く（規約と手順の canonical は `dev-workflow:issue-scoped-artifacts` skill）
- ブランチのpush後は `gh pr list --head $(git branch --show-current) --base main` で Pull Request の有無を確かめ、無ければ `gh pr create --assignee @me --base main --fill` で作成する
- PRの作成前とマージ前には `dev-workflow:pre-merge-quality-gate` を通すこと（simplify とコードレビューを含む）
- 本リポジトリでの言語は次のとおり確定させる（`~/.claude/CLAUDE.md` が「プロジェクトごとに確定させる」ことを求めている）
  - ログメッセージはシステム内部ログを日本語、フロント側など外部に見えるものを英語にする
  - コード内のコメントは日本語で書く
- 規模が小さいため、後方互換性の破壊はためらわず、最も堅牢で合理的、シンプル（NOT EASY）なコードを記述しコードベースをきれいに維持すること
- シェルスクリプトに他言語（AppleScript 等）を埋め込むときは、埋め込み側の構文検査をテストで pin すること（手本は `home/.config/raycast/scripts/toggle-reference-mode.sh` と `scripts/tests/raycast-reference-mode.bats`）
  - AppleScript では `path` / `round` を変数名に使わない。予約語と衝突して -1700 / -2741 で落ちる

## 注意

1. リポジトリルートに存在する以下のファイルはこのリポジトリの管理のためのファイルです
   - `.gitignore`
   - `AGENTS.md`（`CLAUDE.md` はその symlink。Claude Code と Codex で同じ指示を読ませる）
   - `LICENSE`
   - `README.md`
2. 上記以外のファイル、ディレクトリはMac上にて使用するものです
