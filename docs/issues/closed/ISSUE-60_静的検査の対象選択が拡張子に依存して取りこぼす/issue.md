---
status: closed
---

# fix(ci): 静的検査の対象選択が拡張子に依存して取りこぼす

## クローズ理由 (2027-01-02)

残っていた未検査のスクリプト (`scripts/backup-tool/backup`) を、閉じるのと同じ変更で shellcheck の対象へ足した。対象の選び方の作り替えは行わない。CI の側の写しは外し、対象の列挙を pre-commit の1箇所にした。追跡下のシェルスクリプトがすべて対象に入ることは、config-guard のテストが pin する。

## 背景

shellcheck の対象選択は pre-commit も CI も拡張子で行っている。拡張子を持てないファイルは
「エラー」ではなく無検査として黙って外れる。PR #183 のレビューで発見した。

発端は `scripts/apm-guard/apm` である。PATH を横取りする shim なので `apm` という名前で
なければならず、拡張子を付けられない。新規の security guard が無検査のまま main へ入る
ところだった。

PR #183 では触ったファイル 2 件だけを網へ入れ、選択を literal のパスで列挙する形にした。
残りと、選択の仕組みそのものはこの Issue が持つ。

### 実測 (2026-08-28)

追跡下でシェバンがシェルのファイルのうち、当時 `\.sh$` に一致しなかったもの。

| ファイル | PR #183 での扱い | shellcheck の結果 |
| --- | --- | --- |
| `scripts/apm-guard/apm` | 網へ入れた (触ったファイル) | 警告なし |
| `scripts/tests/test_helper.bash` | 網へ入れた (触ったファイル) | 警告なし |
| `scripts/backup-tool/backup` | 未対応 | 警告なし |
| `home/.config/herdr/scripts/herdr-unread` | 未対応 | SC1010 (`for status in blocked done` の `done` に引用が要る) |

SC1010 は挙動としては偽陽性で、bash は `blocked` と `done` の 2 回を正しく回す (対照実験で
確認)。読みやすさの警告なので、網へ入れるなら引用を足すだけで済む。

### 選択が 2 箇所にある

`.pre-commit-config.yaml` の `files:` と `.github/workflows/test.yml` の `git ls-files` の
pathspec が同じ集合を独立に表現している。設定のコメントは「CI でもミラーする」と宣言して
いるが、一致を見る検査は無く、手で維持されている。PR #183 ではまさにこのミラーが黙って
drift した (新規 shim が両方から漏れた)。

2件目の実例がある。PR #194 が pre-commit の `files:` へ `scripts/repo-wiring/repo-wiring` を足したとき、CI の pathspec には足されず、CI の shellcheck はこのファイルを見ないまま緑を返していた。2026-09-29にマージ前のレビューで見つけて CI 側へ足し、両方の選択が同じ14件になることを突き合わせて確かめた。

## 決めること

拡張子の列挙を増やす形は、次に拡張子を持てないファイルが増えたときにまた黙って落ちる。
選択の規則そのものを変えるかどうかを決める。

- 案 1: シェバンで選ぶ。追跡下の全ファイルの 1 行目を見る。将来のファイルが自動で入るが、
  pre-commit の `files:` は正規表現なので探索を持てない。両方から呼ぶ 1 つのスクリプトへ
  寄せることになる
- 案 2: literal のパスを列挙し続ける。今の形。drift はするが、pre-commit と CI の
  ミラーを pin するテストを足せば黙らなくなる
- 案 3: 選択を 1 箇所に置き、pre-commit と CI の両方がそこを読む

案 1 と案 3 は同じところへ着地する可能性がある。

## 2026-10-30 の変化

ISSUE-139 で `home/.config/herdr/scripts/herdr-unread` を撤去した。実測の表にある未対応の 2 件のうち、残るのは `scripts/backup-tool/backup` だけになる。タスク 2 の SC1010 の引用も対象ごと消えた。

## タスク

- [ ] 3 案を、将来のファイルが自動で入るか / pre-commit の制約に載るか / 取り付けを pin
      できるかで比較する
- [ ] 決めた形で `scripts/backup-tool/backup` と `home/.config/herdr/scripts/herdr-unread`
      を網へ入れる。後者は SC1010 の引用を足す
- [ ] 「シェバンがシェルの追跡ファイルは必ず shellcheck の対象」を検査で pin する。
      この Issue の発端は宣言だけがあって検査が無かったことなので、宣言を足して終わりに
      しない
- [ ] 変異注入は 3 種を当てる。特に取り付けを外す変異 (対象選択を拡張子ベースへ戻す) で
      欠陥が素通りすることを確認する。PR #183 で同じ形を実測している
- [ ] 他の linter が同じ形の穴を持たないか数える。ruff / ast-grep / Pester の対象選択も
      拡張子や glob に依存している

## 関連

- ISSUE-57: スクリプトと設定に埋め込んだ他言語を構文検査する。同じ「静的検査が届かない面」
  の族だが、あちらは埋め込まれたコードが対象で、こちらは対象ファイルの選択が対象。手当ても
  別 (抽出して検査する / 選択の規則を変える)
- Issue 30: Markdown 内のシェルスニペットを構文検査する。同じ族の 3 つ目
- ISSUE-53: 配布先の加入状況と写しの drift を見る層が無い。「取り付けが外れていることを
  見る層」という点で同型
- ISSUE-139: 旧 herdr を撤去した。`herdr-unread` はそこで消えた
