---
status: open
priority: low
---

# fix: agentic-coding-tools の skill へ渡す修正をまとめる

## 背景

dotfiles で使っていて見つけた、上流 (agentic-coding-tools) の skill と、それが包む道具の不具合や古い記述をまとめる。どれもこのマシンを壊さないが、直す先がこのリポジトリの外なので、1つの委譲として持つ。再現と実測は、出所の Issue が持つ。

## タスク

- [ ] in-repo-issue: `Closes` 行の抽出が、キーワードと識別子のあいだの空白や装飾で0件になるか、別の塊を拾う。抽出の2段 (grep と sed) を同時に直す (ISSUE-52 から)
- [ ] in-repo-issue: 「検索手順」節と Red flags の表が `status: open` を固定で前提にしていて、in_progress の Issue を落とす (ISSUE-74 から)
- [ ] jev-lint: review が非 ASCII のパスを引用付きのまま ast-grep へ渡し、そのファイルを黙って検査から落とす。原因は第三者の上流 (jev-lint) にあり、それを包む jev-lint-curated は関与しない。上流で直してもらうか、jev-lint-curated の側で回避するかを決める (ISSUE-113 から)
- [ ] commit-and-pr-message と pre-merge-quality-gate: 撤去済みの Tirith フックを前提にした説明を外す (ISSUE-116 から)
- [ ] 直した版のタグへ `home/apm.yml` の pin を揃える
