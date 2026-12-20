# ISSUE-87 の採否 (2026-11-16 に判断の保存先から写した)

この表は採否台帳のツール (scripts/knowledge-ledger の `knowledge_ledger.records`) が判断の保存先から生成した、その時点の写しである。ツールは2026-12-20に ISSUE-149 で撤去したので、この表は再生成しない。記号の意味は closed の ISSUE-146 の ISSUE-146-spec.md の判定表が持ち、理由の文面は判断の保存先が持つ。

| 件 | 箇条の冒頭 | 採否 | 判断した側 | 記号 | 反映先 |
| --- | --- | --- | --- | --- | --- |
| K87-001 | コミットの作者の縛りは `git config user.email` ではなく… | 保留 | Claude | H3 |  |
| K87-002 | 報告者の提案は、作者の縛りの検査は `git var GIT_*_IDENT` … | 保留 | Claude | M | K87-001 に統合 |
