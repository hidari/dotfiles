# move-sessions

外付けディスクの `_RAW` から Mac の `~/Pictures/_RAW/` へ Capture One の撮影セッションを移動します。
実行ファイルの隣の `_RAW` を探すので、ターミナルの作業ディレクトリは問いません。

## 配置と更新

外付けディスクの名前を以下の例では `Archive` としています。ディスクを接続し、実際の名前に合わせて配置してください。

```bash
cd ~/Develop/dotfiles/scripts/move-sessions
install -m 755 src/move_sessions.py /Volumes/Archive/move-sessions
/Volumes/Archive/move-sessions --list
```

ディスクに置くのは拡張子のない `move-sessions` だけです。Mac 側で `uv` が PATH に通っていることを確認してください。
起動すると `uv run --script` がファイル冒頭の要件に合う Python を選びます。初回に Python のダウンロードが必要な場合があります。
転送には macOS の `/usr/bin/ditto` を使います。実行時にリポジトリや開発用の仮想環境は不要です。

## 使い方

Capture One を閉じ、作業先の `~/Pictures/_RAW/` があることを確認します。

```bash
cd /Volumes/Archive
./move-sessions
```

一覧から移動したい番号を `1 3` のように空白で区切って入力します。移動先と合計容量を確認し、`y` と答えると移動します。
たとえば `_RAW/202501/雪 の日` に `*.cosessiondb` があれば、セッション全体が `~/Pictures/_RAW/雪 の日` に入ります。年月フォルダは外付けディスクに残ります。

フォルダを直接指定する場合は、`--list` に表示された相対パス、絶対パス、一意のフォルダ名が使えます。

```bash
./move-sessions --list
./move-sessions -n "202501/雪 の日" "202502/海"
./move-sessions "202501/雪 の日" "202502/海"
```

`-n` は移動予定の確認だけを行います。`--yes` はフォルダを直接指定した場合に確認を省略します。

## 中断した場合

全件の容量と同名の移動先を事前に確認し、セッションごとに Mac の一時領域へ転送します。
シンボリックリンクやハードリンクを含むセッションがある場合は、転送を始める前に停止します。
通常ファイルの内容を元と照合して移動先を確定した後、そのセッションの元データを削除します。
外付けディスクで拡張属性を保存する `._` で始まる AppleDouble ファイルも、内容を照合して Mac に残します。
移動が終わるまで両方のフォルダを変更しないでください。
途中で止まった場合、完了済みのセッションは Mac に残ります。元データの削除中に止まった場合は両方のフォルダを確認してください。

## 開発

このディレクトリで次のコマンドを実行します。テストでは一時ディレクトリに実行ファイルを配置し、合成したセッションで移動を検証します。

```bash
uv sync --locked
uv run --locked ruff check src tests
uv run --locked ruff format --check src tests
uv run --locked mypy src tests
uv run --locked pytest
```
