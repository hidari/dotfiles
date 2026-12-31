# ストレージバックアップツール

macOS で `rsync` を使って外付けストレージにバックアップする Python CLI です。

## 特徴

- rsync の `--delete-before` で転送前に不要ファイルを削除してから同期
- バックアップペアを TOML で宣言的に定義
- macOS システムファイル (`.DS_Store`、`._*` など) は自動で除外
- rsync のエラーは原因を追えるようにそのまま記録
- 容量不足・未マウント・権限不足を事前にチェック
- `--log-format=json` で構造化ログに切り替え可能
- 通常実行の開始時に古いログを削除し、実行時刻をファイル名にして記録
- Dry-run モードで実行内容を事前確認可能

## 必要要件

- macOS: Catalina 10.15 以降を推奨
- `uv`: Python 実行環境と依存関係の管理 ([インストール方法](https://docs.astral.sh/uv/))
- `rsync`: Homebrew 版 3.0.0 以降 (macOS デフォルトの openrsync は `--delete-before` の挙動が異なり既知のバグがある)

```bash
brew install uv rsync
```

## セットアップ

### 1. 依存関係のインストール

```bash
cd ~/Develop/dotfiles/scripts/backup-tool
uv sync
```

これで `.venv/` に Python 本体と必要パッケージが入ります。

### 2. PATH に通す

```bash
mkdir -p ~/.local/bin
ln -sf ~/Develop/dotfiles/scripts/backup-tool/backup ~/.local/bin/backup
```

`~/.local/bin` が PATH に含まれていることを確認してください。

### 3. 設定ファイルの作成

テンプレートをコピーして自分の環境に合わせて編集します。

```bash
cd ~/Develop/dotfiles/scripts/backup-tool
cp backup.example.toml backup.toml
$EDITOR backup.toml
```

主な設定項目を以下に示します。

| キー | 型 | 必須 | 説明 |
| --- | --- | --- | --- |
| `minimum_free_space_gb` | int | yes | 容量チェックで使用する全ペア共通のマージン (GB) |
| `log_retention_days` | int | yes | ログファイルの保持日数 |
| `log_base_dir` | string | no | ログ出力先 (未指定時は設定ファイル隣の `.backup_logs/`) |
| `error_behavior` | `"continue"` \| `"stop"` | no | ペアが失敗・中断したときの挙動 (デフォルト `continue`)。`stop` は最初に失敗・中断したペアで止め、残りのペアを実行しない |
| `additional_excludes` | string 配列 | no | 全ペア共通で追加する除外パターン |
| `[[backup_pairs]]` | テーブル配列 | yes | 1 ペア以上のバックアップ対象 |

`backup_pairs` の各要素には `name` / `source` / `destination` を指定します。
ペア固有の除外パターンは `excludes`、削除対象のフォルダに残る Finder の管理ファイルの扱いは `prune_finder_metadata` で設定できます。

### 同容量のディスクをミラーする場合

容量チェックでは、同期元の使用量にマージンを加えた値と、同期先の総容量を比較します。
ペア内で `minimum_free_space_gb` を指定すると、そのペアだけ共通値を上書きできます。

```toml
[[backup_pairs]]
name = "Mirror"
source = "/Volumes/Primary"
destination = "/Volumes/Secondary"
minimum_free_space_gb = 0
preserve_xattrs = true
```

この例では、同期元の使用量が同期先の総容量を超えると同期を中断します。
どちらかの容量を取得できなかった場合は、警告を記録して容量チェックを省略し、同期を続行します。
容量チェックを通っても、同期先に残る除外ファイルや更新時の一時ファイルで空き容量が不足することがあります。

### Finder タグやリソースフォークを同期する

必要なペアに `preserve_xattrs = true` を指定すると、rsync の `--xattrs` でファイルとフォルダの拡張属性を同期します。既定は無効です。
macOS では[拡張属性のフィルターに対応した rsync 3.1.3 以降](https://download.samba.org/pub/rsync/NEWS)が必要です。標準の openrsync が先に見つかる場合、このペアでは PATH にある Homebrew 版を優先します。
ファイルの来歴 (`com.apple.provenance`) とアプリのアクセス許可 (`com.apple.macl`) は macOS に管理を任せ、同期から除外します。

同期先にだけ付けたタグなどは上書きや削除の対象になります。初回は `backup --dry-run --pair Mirror` のように対象を絞って確認してください。
属性だけの更新はハードリンクで同じファイルを参照する別の世代にも反映されます。世代間でハードリンクを共有する同期先では、拡張属性の同期を有効にしないでください。
ログの `.f........x` はファイル本体の転送を伴わない拡張属性の変更を示します。
exFAT では macOS が属性の保存に AppleDouble ファイル (`._*`) を使います。ツールはこれを直接コピーする対象から除外します。Windows で見えても削除しないでください。
macOS で拡張属性を同期するときは、`_` で始まるファイルの一時名が AppleDouble と衝突しないよう、rsync が同期先の直下に一時ファイルを作ります。

## 使い方

### 通常実行

```bash
backup
```

設定内容の確認プロンプトが表示され、`y` で実行を開始します。
非 TTY 環境 (cron など) および `--log-format=json` 指定時は確認プロンプトをスキップします。

### Dry-run (事前確認)

```bash
backup --dry-run
# または
backup -n
```

初めて使うとき、または `--delete-before` の影響が気になるときは必ず dry-run で動作を確認してください。

### 撮影データを同期する

Mac の作業用フォルダと外付けディスクの退避用フォルダを、バックアップ先の別々のディレクトリに対応させます。
同期元と同期先はあらかじめ作成してください。同期先がいずれかの同期元や他の同期先と同じか、入れ子になっている設定は拒否します。
別のディスクは削除同期が及ばないように同期先の外にマウントし、必要に応じて別のペアに指定してください。

次の例では `Pictures` が Mac の写真フォルダ全体、`Archive` が退避用の `_RAW` を指します。
`--pair` を繰り返すと指定したペアだけを設定順に実行し、省略すると全ペアを実行します。
名前が見つからない場合や設定内で重複している場合は同期を開始しません。

```bash
backup -n --pair Pictures --pair Archive
```

撮影データを移動すると、移動元の次回同期で以前のバックアップが削除されます。
データ移動中は同期を避け、外付けディスクから Mac に戻した後は次の順で実行してください。

1. 上の dry-run で転送と削除の対象を確認します。
2. `backup --pair Pictures` を実行し、ログが完全な成功を示し、移動した写真がバックアップ先にあることを確認します。
3. 確認できた場合だけ `backup --pair Archive` を実行します。

Mac から退避したときは順序を逆にします。一括実行では、既定で失敗後も次のペアに進みます。

### JSON ログ

バックアップのログを 1 行 1 JSON オブジェクトで出力します。
cron 運用やログ集約システムへの投入に便利です。

```bash
backup --log-format=json
```

### 設定ファイルを明示する

```bash
backup --config /path/to/custom.toml
```

## 除外されるファイル

macOS の `.DS_Store` や Windows の `Thumbs.db` などは自動的に除外されます。
パターンの一覧は [excludes.py の DEFAULT_EXCLUDES](src/backup_tool/excludes.py) を参照してください。

個別に除外を追加したい場合は `backup.toml` の `additional_excludes` (全ペア共通) か `[[backup_pairs]].excludes` (ペア固有) を編集します。

既定では除外対象をバックアップ先でも保護し、macOS の保護ディレクトリへの削除試行を防ぎます。
`prune_finder_metadata = true` を設定したペアでは、元から消えたフォルダの削除を妨げないよう、その中の `.DS_Store` と `._*` も一緒に削除します。
元に残っているフォルダではこれらも引き続き保護します。

## ログ

ログは既定で `.backup_logs/backup_YYYYMMDD_HHMMSS.log` として保存されます。
`log_base_dir` を設定すれば出力先を変更できます。

保持期間を超えた古いログは実行時に自動削除されます。

## 終了コード

| コード | 意味 |
| --- | --- |
| 0 | 全ペアが成功 |
| 1 | 設定不備 (引数の誤り・実行に要る外部コマンドが PATH に無い場合を含む。無いコマンドの名前はエラーに出る)・ユーザー中止 |
| 2 | 成功したペアと、失敗・中断したペアがある |
| 3 | 成功したペアが無い (`error_behavior = "stop"` で未実行になったペアがあっても) |

## 開発者向け

### 依存関係

開発用パッケージ (`pytest`, `pytest-cov`, `ruff`, `mypy`) は `uv sync` で自動的にインストールされます。統合テストでは一時ディレクトリ上で実際の `rsync` を使います。

### テスト

```bash
uv run pytest
uv run pytest --cov=backup_tool --cov-report=term-missing
```

### 静的検査

```bash
uv run ruff check src tests
uv run ruff format src tests
uv run mypy src tests
```

## トラブルシューティング

### 設定ファイルが見つかりません

`backup.toml` が存在しない状態でコマンドを実行すると表示されます。
`backup.example.toml` をコピーして作成してください。

### マウントされていません

指定したボリュームがマウントされていないか、パスが間違っている可能性があります。

```bash
ls /Volumes/
```

### 総容量が不足しています

ログの「必要容量」で、そのペアに適用されたマージンを確認してください。
マージンの分だけ不足している場合は、[ペアごとの設定](#同容量のディスクをミラーする場合)を見直してください。
同期元の使用量だけで同期先の総容量を超える場合は、より大きなストレージが必要です。

### Operation not permitted

`.Spotlight-V100` や `.Trashes` は既定の除外対象です。アクセス拒否が記録されたら、ログのパスと対象ファイルの権限を確認してください。

### 一部のファイルや属性を転送できない (rsync code 23)

拡張属性の設定にかかわらず、そのペアは失敗になります。`error_behavior = "stop"` の場合は後続のペアを実行しません。
ログで転送できなかったファイルや属性、削除のスキップを確認し、原因を解消してから対象のペアを再実行してください。

## 注意事項

- このツールは `rsync --delete-before` を使用します。
  バックアップ元にないファイルはバックアップ先から削除されます。
  初めて使うときは必ず dry-run で確認してください。
- 設定ファイルの source / destination を取り違えるとデータが失われます。
  設定を保存する前に必ず見直してください。
- cron / launchd で定期実行する場合は `--log-format=json` とログの定期的な監視をセットで設定することを推奨します。
