# ストレージバックアップツール

macOS で `rsync` を使って外付けストレージにバックアップする Python CLI です。

## 特徴

- rsync の `--delete-before` で転送前に不要ファイルを削除してから同期
- バックアップペアを TOML で宣言的に定義
- macOS システムファイル (`.DS_Store`、`._*` など) は自動で除外
- 既知の無害なエラー (`.Spotlight-V100` の削除失敗など) は自動抑制
- 容量不足・未マウント・権限不足を事前にチェック
- `--log-format=json` で構造化ログに切り替え可能
- ログファイルは日次ローテーションされ、古いものは自動削除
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
| `minimum_free_space_gb` | int | yes | 確保しておきたいマージン (GB) |
| `log_retention_days` | int | yes | ログファイルの保持日数 |
| `log_base_dir` | string | no | ログ出力先 (未指定時は設定ファイル隣の `.backup_logs/`) |
| `error_behavior` | `"continue"` \| `"stop"` | no | ペアが失敗・中断したときの挙動 (デフォルト `continue`)。`stop` は最初に失敗・中断したペアで止め、残りのペアを実行しない。rsync code 23 は失敗に数えない |
| `additional_excludes` | string 配列 | no | 全ペア共通で追加する除外パターン |
| `[[backup_pairs]]` | テーブル配列 | yes | 1 ペア以上のバックアップ対象 |

`backup_pairs` の各要素には `name` / `source` / `destination` を指定します。
ペア固有の除外パターンは `excludes`、削除対象のフォルダに残る Finder の管理ファイルの扱いは `prune_finder_metadata` で設定できます。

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
同期元と同期先はあらかじめ作成し、一方の同期先を別の同期先の中に入れないでください。

次の例では `Pictures` が Mac の写真フォルダ全体、`Archive` が退避用の `_RAW` を指します。
`--pair` を繰り返すと指定したペアだけを設定順に実行し、省略すると全ペアを実行します。
名前が見つからない場合や設定内で重複している場合は同期を開始しません。

```bash
backup -n --pair Pictures --pair Archive
backup --pair Pictures --pair Archive
```

撮影データを移動すると、次の同期で移動前の場所に対応するバックアップが削除されます。
データ移動とバックアップは同時に実行せず、移動先のバックアップが完了してから移動元を同期すると、転送に失敗した場合も元のバックアップが残ります。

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

以下のファイル・ディレクトリはバックアップから自動的に除外されます。詳細は `src/backup_tool/excludes.py` を参照してください。

### macOS システムファイル

- `.DS_Store` / `._*` / `.localized` / `.VolumeIcon.icns`
- `.Spotlight-V100` / `.metadata_never_index*`
- `.Trashes` / `.TemporaryItems`
- `.fseventsd` / `.DocumentRevisions-V100`
- `.ql_*` / `.apdisk`
- `.PKInstallSandboxManager*`
- `.AppleDB` / `.AppleDesktop`

### Windows システムファイル

- `Thumbs.db` / `desktop.ini`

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
| 0 | 全ペアが完了 (完了は成功か、rsync code 23 の部分的成功) |
| 1 | 設定不備 (引数の誤り・実行に要る外部コマンドが PATH に無い場合を含む。無いコマンドの名前はエラーに出る)・ユーザー中止 |
| 2 | 完了したペアと、失敗・中断したペアがある |
| 3 | 完了したペアが無い (`error_behavior = "stop"` で未実行になったペアがあっても) |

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

バックアップ先の総容量がソースデータ + マージンに満たない場合に表示されます。

1. `backup.toml` の `minimum_free_space_gb` を小さくする (最低 50 GB 程度を推奨)
2. より大きなストレージに変更する

### Operation not permitted

`.Spotlight-V100` や `.Trashes` へのアクセス拒否エラーは macOS の保護機能による正常動作で、ログ上は「抑制されたシステムエラー」として集計のみ表示されます。
実データには影響しません。

### 部分的成功 (rsync code 23)

rsync が一部のファイルや属性を転送できなかったことを示します。ログを確認し、必要なファイルが転送されたことを確かめてください。

## 注意事項

- このツールは `rsync --delete-before` を使用します。
  バックアップ元にないファイルはバックアップ先から削除されます。
  初めて使うときは必ず dry-run で確認してください。
- 設定ファイルの source / destination を取り違えるとデータが失われます。
  設定を保存する前に必ず見直してください。
- cron / launchd で定期実行する場合は `--log-format=json` とログの定期的な監視をセットで設定することを推奨します。
