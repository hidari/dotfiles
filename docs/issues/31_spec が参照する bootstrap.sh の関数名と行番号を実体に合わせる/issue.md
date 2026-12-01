---
status: open
---

# docs: spec が参照する bootstrap.sh の関数名と行番号を実体に合わせる

## 背景

ISSUE-25 の Phase 4 でマージ前ゲートが検出した。25-spec.md が 2 箇所で `install_apm_skills()`
という関数を参照しているが、`bootstrap.sh` にこの名前の関数は存在しない。実測した内容は次のとおり。

- spec が参照する名前: `install_apm_skills()` (2 箇所)
- `bootstrap.sh` の実体: `install_apm()` と `install_apm_packages()`
- spec が併記する行番号 `bootstrap.sh:330` は、現在まったく別の位置を指す

同じ spec の別の箇所は `install_apm_packages()` という実在する名前を使っており、
文書内で不一致がある。

行番号による参照は編集のたびに rot する。関数名だけで足りるなら行番号は落とすのが、
CLAUDE.md の「機械検証可能な制約を散文に literal で書かない」に沿う。

## タスク

- [ ] `bootstrap.sh` の実体を読み、spec が指したかった関数を特定する
- [ ] spec の 2 箇所を実在する名前へ直す
- [ ] 行番号による参照を落とすか、落とせない場合の扱いを決める
  - 2026-12-01に、扱いは文書全体の仕組みとして ISSUE-148 で決めることにした。ここはその決定に従う
- [ ] 同種の rot が他の文書に無いか確認する (関数名・行番号の参照を洗う)
  - 2026-12-01に、他の文書の洗い出しは ISSUE-148 が扱うことにした。ここは spec の参照に限る

## 関連

- Issue 25 (closed): 検出元で、修正対象の 25-spec.md を持つ
- ISSUE-148: 行番号で指す参照の扱いと、他の文書の洗い出しを決める側
