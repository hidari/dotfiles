"""rsync のオプション構築と実行。"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from backup_tool.excludes import FINDER_METADATA
from backup_tool.paths import source_directory_arg

RSYNC_COMMAND = "rsync"
_XATTRS = "--xattrs"


def build_options(
    *,
    excludes: Sequence[str],
    dry_run: bool,
    prune_finder_metadata: bool = False,
    preserve_xattrs: bool = False,
) -> list[str]:
    """rsync に渡すオプション列を組み立てる。

    `--delete-excluded` は付けない (理由は README「除外されるファイル」参照)。
    """
    options: list[str] = [
        "-avh",
        "--delete-before",
        "--progress",
        "--stats",
    ]
    if preserve_xattrs:
        # ファイル本体を転送しない属性だけの変更も dry-run で確認できるようにする。
        options.extend((_XATTRS, "--itemize-changes"))
        if sys.platform == "darwin":
            # 一時ファイルを同期先直下に置くと rsync は先頭にドットを足さない。
            # exFAT でも _photo などの一時名が AppleDouble (._*) と衝突しなくなる。
            options.append("--temp-dir=.")
            # 来歴とアプリのアクセス許可は各 Mac に管理を任せる。
            options.extend(("--filter=-x com.apple.provenance", "--filter=-x com.apple.macl"))
    for pattern in excludes:
        # perishable は削除対象のディレクトリ内でだけ保護を解除する。
        if prune_finder_metadata and pattern in FINDER_METADATA:
            options.append(f"--filter=-p {pattern}")
        else:
            options.append(f"--exclude={pattern}")
    if dry_run:
        options.append("--dry-run")
    return options


def _rsync_command(options: Sequence[str]) -> str:
    # 標準の openrsync は --xattrs 非対応。PATH 内の Homebrew 版を優先する。
    if sys.platform != "darwin" or _XATTRS not in options:
        return RSYNC_COMMAND
    first = shutil.which(RSYNC_COMMAND)
    if not first or Path(first) != Path("/usr/bin/rsync"):
        return RSYNC_COMMAND
    for directory in os.get_exec_path():
        if Path(directory) in (Path("/opt/homebrew/bin"), Path("/usr/local/bin")):
            executable = shutil.which(RSYNC_COMMAND, path=directory)
            if executable:
                return executable
    return RSYNC_COMMAND


def run(
    *,
    source: Path,
    destination: Path,
    options: Sequence[str],
    on_output: Callable[[str], None],
) -> int:
    """標準出力と標準エラーを1行ずつ渡し、rsync の終了コードを返す。"""
    argv = [
        _rsync_command(options),
        *options,
        source_directory_arg(source),
        str(destination.absolute()),
    ]

    with subprocess.Popen(
        argv,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        # ファイル名に UTF-8 でないバイトがあっても、その行だけを置換文字にして読み続ける
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    ) as process:
        assert process.stdout is not None
        for raw_line in process.stdout:
            on_output(raw_line.rstrip("\n"))
        return process.wait()
