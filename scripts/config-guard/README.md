# config-guard

リポジトリ内の設定ファイルとドキュメントの構造逸脱を静的検出するツール。

検査項目の canonical は `src/config_guard/cli.py` の docstring。

```bash
uv run config-guard /path/to/repo-root
```

検出が1件以上あれば rc 1、引数がリポジトリのルートでなければ走査せずに rc 2 で終わる。CI（test.yml）と pre-commit から呼ばれる。

リンク検査は散文中のリンク記法を実リンクとして解決する。記法を例として書きたいときはインラインコードかバッククォートのコードフェンスで囲むこと（コード領域は検査対象外）。
