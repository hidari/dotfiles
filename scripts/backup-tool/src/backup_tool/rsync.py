"""rsync 起動・オプション構築・出力フィルタリング。

純粋関数 (build_options / is_suppressible_error / summarize_filtered_errors) と
副作用境界 (run) を明示的に分けている。
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

from backup_tool.excludes import FINDER_METADATA

RSYNC_COMMAND = "rsync"
_XATTRS = "--xattrs"

# macOS が保護しているシステムディレクトリへのアクセス/削除エラーを抑制する。
_SUPPRESSIBLE_PATTERN = re.compile(
    r"\.(Trashes|Spotlight-V100|fseventsd|TemporaryItems).*failed: Operation not permitted"
    r"|IO error encountered -- skipping file deletion"
    r"|rsync error:.*some files/attrs were not transferred.*code 23"
)

_TRACKED_DIRS: tuple[str, ...] = (
    ".Trashes",
    ".Spotlight-V100",
    ".fseventsd",
    ".TemporaryItems",
)


@dataclass(frozen=True, slots=True)
class RsyncResult:
    exit_code: int
    filtered_errors: tuple[str, ...]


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


def is_suppressible_error(line: str) -> bool:
    """行が「抑制して良い既知の無害エラー」にマッチするかを判定する。"""
    if not line:
        return False
    return _SUPPRESSIBLE_PATTERN.search(line) is not None


def summarize_filtered_errors(lines: Iterable[str]) -> dict[str, int]:
    """抑制したエラーをディレクトリ単位でカウントして返す。"""
    counts: dict[str, int] = {}
    for line in lines:
        for directory in _TRACKED_DIRS:
            if directory in line:
                counts[directory] = counts.get(directory, 0) + 1
    return counts


def _rsync_command(options: Sequence[str]) -> str:
    # 標準の openrsync は --xattrs 非対応。PATH 内の Homebrew 版を優先する。
    if sys.platform != "darwin" or _XATTRS not in options:
        return RSYNC_COMMAND
    if shutil.which(RSYNC_COMMAND) != "/usr/bin/rsync":
        return RSYNC_COMMAND
    for directory in os.get_exec_path():
        if directory in {"/opt/homebrew/bin", "/usr/local/bin"}:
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
) -> RsyncResult:
    """rsync をサブプロセスで起動し、1 行ごとに on_output に渡す。

    抑制対象の行は画面には出さず、RsyncResult.filtered_errors に蓄積する。
    それ以外の行は on_output で上位レイヤーに渡し、標準出力/ログに流す。
    """
    source_arg = f"{str(source).rstrip('/')}/"
    destination_arg = str(destination).rstrip("/")

    argv = [_rsync_command(options), *options, source_arg, destination_arg]

    filtered: list[str] = []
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
            line = raw_line.rstrip("\n")
            if is_suppressible_error(line):
                filtered.append(line)
            else:
                on_output(line)
        process.wait()
        exit_code = process.returncode

    return RsyncResult(exit_code=exit_code, filtered_errors=tuple(filtered))
