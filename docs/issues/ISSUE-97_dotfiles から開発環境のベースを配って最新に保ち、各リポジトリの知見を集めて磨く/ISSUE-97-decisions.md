# ISSUE-97 の採否 (2026-11-16 に判断の保存先から写した)

この表は採否台帳のツール (scripts/knowledge-ledger の `knowledge_ledger.records`) が判断の保存先から生成した、その時点の写しである。ツールは2026-12-20に ISSUE-149 で撤去したので、この表は再生成しない。記号の意味は closed の ISSUE-146 の ISSUE-146-spec.md の判定表が持ち、理由の文面は判断の保存先が持つ。

| 件 | 箇条の冒頭 | 採否 | 判断した側 | 記号 | 反映先 |
| --- | --- | --- | --- | --- | --- |
| K97-001 | zsh が未クォートの変数を単語分割しないこと、`cmd \| tail; ech… | 採る | 人 |  |  |
| K97-002 | 2026-11-15の仕分けで、`grep -c` が出現数ではなく行数を数える… | 採る | Claude | D | ~/.claude/references/observation.md の「Bash コマンドの沈黙経路」の「後続が飛ぶ」の grep -c の項 |
