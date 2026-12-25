#!/usr/bin/env -S -u PYTHONPATH PYTHONSAFEPATH=1 uv run --no-config --script
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""外付けディスクの _RAW から Capture One セッションを Mac に戻す単体 CLI。"""

from __future__ import annotations

import argparse
import ctypes
import fcntl
import os
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import unicodedata
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple


def discover(root: Path) -> list[Path]:
    """セッションの内側（Trash や Capture を含む）は候補として探索しない。"""
    found: list[Path] = []

    def visit(folder: Path) -> None:
        children: list[Path] = []
        with os.scandir(folder) as entries:
            for entry in entries:
                if entry.name.startswith("."):
                    continue
                if entry.is_dir(follow_symlinks=False):
                    children.append(Path(entry.path))
                elif (
                    folder != root
                    and entry.name.lower().endswith(".cosessiondb")
                    and entry.is_file(follow_symlinks=False)
                ):
                    found.append(folder)
                    return
        for child in children:
            visit(child)

    visit(root)
    return sorted(found)


def select(root: Path, candidates: list[Path], names: list[str]) -> list[Path]:
    if not names:
        for index, path in enumerate(candidates, 1):
            print(f"{index:3}  {path.relative_to(root)}")
        numbers = input("Session numbers (space separated): ").split()
        if not numbers or any(
            not n.isdecimal() or not 1 <= int(n) <= len(candidates) for n in numbers
        ):
            raise ValueError("Invalid selection")
        return [candidates[int(n) - 1] for n in numbers]

    selected = []
    for name in names:
        arg = Path(name)
        matches = [
            p
            for p in candidates
            if arg in (p, p.relative_to(root), p.relative_to(root.parent), Path(p.name))
        ]
        if len(matches) != 1:
            raise ValueError(f"Unknown or ambiguous session: {name!r}. Use --list.")
        selected.append(matches[0])
    return selected


class Stamp(NamedTuple):
    device: int
    inode: int
    mode: int
    size: int
    modified: int
    changed: int


def stamp(path: Path) -> Stamp:
    info = path.lstat()
    # 一方のリンクを削除すると他方の ctime も変わり、削除途中で検証に失敗する。
    if stat.S_ISREG(info.st_mode) and info.st_nlink > 1:
        raise ValueError(f"Hard-linked file: {path}")
    return Stamp(
        info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns
    )


def directory_id(folder: Path) -> tuple[Path, int, int]:
    info = folder.lstat()
    if not stat.S_ISDIR(info.st_mode):
        raise ValueError(f"Expected a directory: {folder}")
    return folder.resolve(strict=True), info.st_dev, info.st_ino


def check_appledouble(path: Path, size: int) -> None:
    # ditto は exFAT の AppleDouble を拡張属性に戻す。孤立・切り詰めを見逃さない。
    with path.open("rb") as stream:
        header = stream.read(26)
        count = int.from_bytes(header[24:], "big")
        end = 26 + count * 12
        if (
            header[:8] != bytes.fromhex("0005160700020000")
            or not count
            or end > size
            or not path.with_name(path.name[2:]).exists()
        ):
            raise ValueError(f"Unpaired or invalid AppleDouble file: {path}")
        table = stream.read(count * 12)
        if len(table) != count * 12:
            raise ValueError(f"Incomplete AppleDouble file: {path}")
        for _, offset, length in struct.iter_unpack(">III", table):
            if offset < end or offset + length > size:
                raise ValueError(f"Invalid AppleDouble entry: {path}")


def snapshot(folder: Path) -> dict[Path, Stamp]:
    """検証後に列挙し直した別のファイルを消さないよう相対パスと属性を記録する。"""
    entries: dict[Path, Stamp] = {}
    device = folder.lstat().st_dev

    def visit(path: Path) -> None:
        info = stamp(path)
        entries[path.relative_to(folder)] = info
        if info.device != device or not (stat.S_ISDIR(info.mode) or stat.S_ISREG(info.mode)):
            raise ValueError(f"Link, mount or special file: {path}")
        if path.name.startswith("._"):
            if not stat.S_ISREG(info.mode):
                raise ValueError(f"Expected an AppleDouble file: {path}")
            check_appledouble(path, info.size)
        elif stat.S_ISDIR(info.mode):
            for child in path.iterdir():
                visit(child)
        elif path.name.lower().endswith(
            (".cosessiondb-wal", ".cosessiondb-shm", ".cosessiondb-journal", ".cosessiondb.lock")
        ):
            raise ValueError(f"Close Capture One and check: {path}")

    visit(folder)
    if not any(
        len(p.parts) == 1
        and not p.name.startswith(".")
        and p.suffix.lower() == ".cosessiondb"
        and stat.S_ISREG(info.mode)
        for p, info in entries.items()
    ):
        raise ValueError(f"Missing session database: {folder}")
    return entries


def copy_session(source: Path, target: Path) -> None:
    if sys.platform == "darwin":
        subprocess.run(["/usr/bin/ditto", "--rsrc", "--extattr", source, target], check=True)
    else:
        shutil.copytree(source, target, symlinks=True)


def verify(source: Path, target: Path, entries: dict[Path, Stamp]) -> dict[Path, Stamp]:
    verified = {}
    for relative, info in entries.items():
        copied = target / relative
        if stat.S_ISDIR(info.mode):
            if not stat.S_ISDIR(copied.lstat().st_mode):
                raise ValueError(f"Missing directory: {copied}")
            continue
        # ditto は拡張属性に戻せなかった AppleDouble も省略する。元のバイト列も保持する。
        if relative.name.startswith("._") and not os.path.lexists(copied):
            with (source / relative).open("rb") as metadata, copied.open("xb") as output:
                shutil.copyfileobj(metadata, output)
        verified[relative] = stamp(copied)
        if not stat.S_ISREG(verified[relative].mode):
            raise ValueError(f"Expected a regular file: {copied}")
        with (source / relative).open("rb") as original, copied.open("rb") as result:
            while block := original.read(1024 * 1024):
                if block != result.read(len(block)):
                    raise ValueError(f"Content mismatch: {relative}")
            if result.tell() != info.size or result.read(1):
                raise ValueError(f"Size mismatch: {relative}")
            os.fsync(result.fileno())
    return verified


def publish(staged: Path, target: Path) -> None:
    # 通常の rename は直前に別プロセスが作った空ディレクトリを上書きできる。
    libc = ctypes.CDLL(None, use_errno=True)
    src, dst = os.fsencode(staged), os.fsencode(target)
    if sys.platform == "darwin":
        result = libc.renamex_np(src, dst, 0x00000004)  # RENAME_EXCL
    else:
        result = libc.renameat2(-100, src, -100, dst, 1)  # Linux: AT_FDCWD, RENAME_NOREPLACE
    if result != 0:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err), str(target))
    # 検証済みのデータと移動先の名前を永続化してから移動元の削除に進む。
    fd = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        if sys.platform == "darwin":
            fcntl.fcntl(fd, fcntl.F_FULLFSYNC)
        else:
            os.fsync(fd)
    finally:
        os.close(fd)


def transfer(
    source: Path, target: Path, entries: dict[Path, Stamp], work_id: tuple[Path, int, int]
) -> None:
    if directory_id(target.parent) != work_id or stamp(source) != entries[Path()]:
        raise ValueError("Source or destination changed before transfer")
    print(f"Copying {source.name} ...", flush=True)
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".move-") as temp:
        staged = Path(temp) / source.name
        copy_session(source, staged)
        print(f"Verifying {source.name} ...", flush=True)
        verified = verify(source, staged, entries)
        if snapshot(source) != entries:
            raise ValueError(f"Source changed during transfer: {source}")
        if directory_id(target.parent) != work_id:
            raise ValueError("Destination changed during transfer")
        publish(staged, target)

    if directory_id(target.parent) != work_id or snapshot(source) != entries:
        raise ValueError("Source or destination changed before cleanup")
    if any(stamp(target / path) != info for path, info in verified.items()):
        raise ValueError(f"Published files changed: {target}")

    # 追加されたファイルを巻き込まない。exFAT の ._ は本体と同時に消える場合がある。
    print(f"Verified {target}. Removing the source ...", flush=True)
    for relative, previous in reversed(entries.items()):
        path = source / relative
        if stat.S_ISDIR(previous.mode):
            path.rmdir()
        elif not relative.name.startswith("._") or os.path.lexists(path):
            if stamp(path) != previous or stamp(target / relative) != verified[relative]:
                raise ValueError(f"File changed, stopping cleanup: {relative}")
            path.unlink()
    print(f"Moved {source.name}")


def main(argv: Sequence[str], root: Path, work: Path) -> int:
    parser = argparse.ArgumentParser(
        description="Move Capture One sessions from the adjacent _RAW to ~/Pictures/_RAW."
    )
    parser.add_argument("sessions", nargs="*", help="Session folders (default: select by number)")
    parser.add_argument("-l", "--list", action="store_true", help="List available sessions")
    parser.add_argument("-n", "--dry-run", action="store_true", help="Preview without moving")
    parser.add_argument("-y", "--yes", action="store_true", help="Confirm explicit folders")
    args = parser.parse_args(argv)
    try:
        if root.is_symlink() or not root.is_dir():
            raise ValueError(f"Expected a source directory: {root}")
        candidates = discover(root)
        if args.list:
            for path in candidates:
                print(path.relative_to(root))
            return 0
        if not candidates:
            raise ValueError(f"No sessions found under {root}")
        if args.yes and not args.sessions:
            raise ValueError("--yes requires explicit session folders")
        if work.is_symlink() or not work.is_dir() or not os.access(work, os.W_OK):
            raise ValueError(f"Expected a writable destination directory: {work}")
        work_id = directory_id(work)
        if root.resolve().is_relative_to(work_id[0]) or work_id[0].is_relative_to(root.resolve()):
            raise ValueError("Source and destination overlap")

        observed = {path: stamp(path) for path in candidates}
        selected = select(root, candidates, args.sessions)
        names: set[str] = set()
        plan = []
        total = 0
        for source in selected:
            if source.resolve(strict=True) != root.resolve() / source.relative_to(root) or (
                stamp(source) != observed[source]
            ):
                raise ValueError(f"Session changed during selection: {source}")
            target = work / source.name
            key = unicodedata.normalize("NFC", source.name).casefold()
            if key in names or os.path.lexists(target):
                raise ValueError(f"Duplicate or existing destination: {target}")
            names.add(key)
            entries = snapshot(source)
            size = sum(info.size for info in entries.values() if stat.S_ISREG(info.mode))
            total += size
            print(f"{source.relative_to(root)} -> {target}  ({size / 2**30:.2f} GiB)")
            plan.append((source, target, entries))

        free = shutil.disk_usage(work).free
        print(f"{len(plan)} session(s), {total / 2**30:.2f} GiB, {free / 2**30:.2f} GiB free")
        if total > free:
            raise ValueError("Insufficient free space")
        if args.dry_run:
            return 0
        if not args.yes:
            answer = input(
                "Close Capture One. Move and remove originals after verification? [y/N] "
            )
            if answer.strip().lower() != "y":
                return 1
        for source, target, entries in plan:
            transfer(source, target, entries, work_id)
        return 0
    except (EOFError, KeyboardInterrupt):
        print("Cancelled.", file=sys.stderr)
        return 1
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(
        main(sys.argv[1:], Path(__file__).resolve().parent / "_RAW", Path.home() / "Pictures/_RAW")
    )
