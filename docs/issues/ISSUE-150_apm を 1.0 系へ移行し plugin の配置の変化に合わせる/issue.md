---
status: open
priority: high
---

# depends: apm を 1.0 系へ移行し plugin の配置の変化に合わせる

## 背景

Homebrew の apm は 1.0.2 まで進んでいるが、dotfiles は 0.34.0 のまま使っている。2027-01-01に Homebrew をまとめて更新したとき、apm だけは先に隔離したコピーで 1.0.2 を試し、そのままでは上げられないと分かったので据え置いた。1.0 系は plugin の配り方と lock の形式が変わっていて、版を上げるだけでは済まず、配置に依存している箇所の設計を伴う。

据え置きは開発機の `brew pin microsoft/apm/apm` で行っている。これはマシンの状態で、`home/.Brewfile` には表れない。新しいマシンで bootstrap を流すと最新の apm が入る。

## 隔離したコピーでの実測 (2027-01-01、apm 1.0.2)

`home/apm.yml` と `home/apm.lock.yaml` を scratchpad へ写し、`uvx --from apm-cli==1.0.2 apm` で回した。live の展開先 (`home/.claude/`) には触れていない。

- 今の lock のまま、展開先が空の状態で `apm install --frozen` を打つと rc 1 で失敗する。`Cannot switch hidari/agentic-coding-tools/plugins/dev-workflow to a native plugin` と出て、lock が記録する69ファイルを「この版はもう配らない」と告げる。新しいマシンの bootstrap はこの状態にあたるので、apm が 1.0 系で入ると `install_apm_packages` が止まる見込みがある (bootstrap そのものは流していない)
- 0.34.0 が展開したファイルを写した状態で `apm install` を打つと、`no trustworthy local deployment baseline` が49件出て rc 1 で失敗する。トランザクションなので何も書き換えない。既存の展開物の上には入れられず、どかしてから入れ直す必要がある
- lock も展開物も無い状態で `apm install` を打つと rc 0 で通り、配置が次のように変わる
  - plugin の3つ (dev-workflow、security-blue-red-team、web-monkey-qa) は `.claude/skills/<名前>/` ではなく `.agents/plugins/<名前>/` へ native plugin として入り、`.claude/settings.json` に宣言が書かれる。`.github/copilot/settings.json` にも無効化の設定が書かれる
  - 単体の skill の13個は従来どおり `.claude/skills/<名前>/` へ入る。`.claude/agents/` と `.claude/commands/` は作られない
  - hook が呼ぶスクリプトの場所が変わる。`issue-id.py` は `.agents/plugins/dev-workflow/skills/in-repo-issue/scripts/` へ、`check-leak-guard-denylist.py` は `.agents/plugins/dev-workflow/skills/commit-and-pr-message/scripts/` へ移る
  - lock は `lockfile_version: '4'` になる。`.gitattributes` に展開物を生成物として印を付ける行が足され、`.apm-local/` が作られる
- apm 自身が、native plugin の読み込みについて次を警告する。プロジェクトのルートで始めたセッションでしか読まれず、サブディレクトリで始めたセッションでは読まれない。git worktree と、非対話の `claude -p` では読まれないと報告されている

## dotfiles の作りとぶつかる点

- dotfiles は `home/` を apm のプロジェクトにして、`~/.claude/skills` を `home/.claude/skills` への symlink にすることで user スコープの skill として配っている。native plugin が「プロジェクトのルートで始めたセッション」を条件にするなら、この作りでは plugin が user スコープへ届かない。届くかどうかは試していない
- `.claude/settings.json` に宣言が書かれる。dotfiles の `home/.claude/settings.json` は追跡下にあり、両アカウントの live の設定でもあるので、apm が書き換えると追跡ファイルが変わる
- pre-commit の hook (`.pre-commit-config.yaml` と `scripts/leak-guard/denylist-check.sh`) と bats が、`home/.claude/skills/dev-workflow/…` のパスを直接指している。config-guard は `home/.claude/skills/*/SKILL.md` を走査している。Codex が読む `~/.agents/skills` も `home/.claude/skills` への symlink で、plugin の分はそこから外れる
- Issue 40 が扱っていた二重登録は、0.34.0 が plugin を2経路 (丸ごとのコピーと平たい分解) で展開することが原因だった。1.0 系はこの展開をやめるので、移行すれば原因ごと変わる。Issue 40 はこの Issue へまとめた

## 見送ったこと

- mizchi/skills の apm-usage は上流で書き換わっている。1.0 系に合わせた内容の可能性が高く、0.34.0 を使う間に上げると説明と実物が食い違うので、今回は pin を上げなかった。中身は読んでいない

## タスク

- [ ] native plugin が、`home/` を symlink で user スコープにする今の作りで読み込まれるかを、隔離した設定ディレクトリで確かめる
- [ ] 読み込まれない場合の配り方を決める (plugin を単体の skill として pin し直す、Claude Code の marketplace 経由へ移す、apm を 0.34.0 に留める、のどれか)
- [ ] apm が `.claude/settings.json` と `.gitattributes` を書き換えることへの扱いを決める
- [ ] hook、bats、config-guard が指す展開先のパスを、決めた配置に合わせる。apm-install-guard の許可するサブコマンドの一覧も 1.0 系の一覧と突き合わせる
- [ ] 既存の展開物をどかして入れ直す手順を bootstrap に持たせるかを決め、新しいマシンの bootstrap が通ることを確かめる
- [ ] 移行が済むまでのあいだ、新しいマシンで apm が 1.0 系で入る経路を塞ぐかを決める
- [ ] 移行のあとで mizchi/skills の apm-usage の pin を上げる
- [ ] 移行のあと、新しいセッションで command、agent、nested skills (`.claude/skills/<component>`) の登録が1経路になったことを実測する。平たく展開された側が残るなら、消す後始末を入れる (Issue 40 から。調査の結果は Issue 40 が持つ)
- [ ] 移行後の `apm_modules` 配下と展開先に、常時読み込まれる指示ファイル (`CLAUDE.md` / `AGENTS.md` / `GEMINI.md`) が入っていないことを確かめる (ISSUE-90 から)

## 関連

- Issue 40: skill バンドルの command と agent の二重登録。原因が apm の2経路の展開で、移行と同じ設計判断になる。この Issue へまとめた
- ISSUE-128: user スコープの apm パッケージを project スコープへ重ねて入れない件。配置が変わると重なり方も変わる
- ISSUE-101: apm の pin が上流の最新から遅れたことを告げる件。apm 本体の版の遅れは対象にしていない
- ISSUE-114: security-audit の採用。pin の更新は 0.34.0 のまま行った
