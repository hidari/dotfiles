"""退避先に置いた単体スクリプトとセッション移動時の安全条件。"""

from __future__ import annotations

import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import move_sessions as move


def session(folder: Path) -> Path:
    (folder / "Capture").mkdir(parents=True)
    (folder / "Capture" / "image.raw").write_bytes(b"photo")
    (folder / "Empty").mkdir()
    (folder / "shoot.cosessiondb").write_bytes(b"database")
    (folder / ".hidden").write_bytes(b"sidecar")
    return folder


@pytest.fixture
def raw(tmp_path: Path) -> Path:
    folder = tmp_path / "External" / "_RAW"
    session(folder / "202501" / "A")
    session(folder / "202502" / "雪 の日")
    session(folder / "B")
    return folder


@pytest.fixture
def work(tmp_path: Path) -> Path:
    folder = tmp_path / "Mac" / "Pictures" / "_RAW"
    folder.mkdir(parents=True)
    return folder


def test_lists_only_session_roots(raw: Path) -> None:
    (raw / "202501" / "._shoot.cosessiondb").touch()
    (raw / "202501" / "shoot.cosessiondb.backup").touch()
    (raw / "202501" / "dir.cosessiondb").mkdir()
    (raw / "alias").symlink_to(raw / "B")
    (raw / "alias.cosessiondb").symlink_to(raw / "B" / "shoot.cosessiondb")
    session(raw / "B" / "Trash" / "nested")
    assert move.discover(raw) == [raw / "202501/A", raw / "202502/雪 の日", raw / "B"]


@pytest.fixture
def installed(raw: Path) -> Path:
    script = raw.parent / "move-sessions"
    subprocess.run(["install", "-m", "755", move.__file__, script], check=True)
    assert script.is_file() and not script.is_symlink() and os.access(script, os.X_OK)
    return script


def test_executable_requires_uv(installed: Path, work: Path) -> None:
    result = subprocess.run(
        [installed, "--list"], env={"PATH": str(work)}, capture_output=True, text=True, check=False
    )
    assert result.returncode == 127
    assert "uv" in result.stderr


def test_standalone_from_another_directory(raw: Path, work: Path, installed: Path) -> None:
    # 呼び出し元のプロジェクトにも、ディスク上の同名モジュールにも影響されない。
    (work.parent / "pyproject.toml").write_text("invalid = [")
    (raw.parent / "argparse.py").write_text("raise AssertionError('unexpected import')")

    def run(*args: str, answers: str = "") -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [installed, *args],
            cwd=work.parent,
            env={
                **os.environ,
                "HOME": str(work.parents[1]),
                "UV_PYTHON": sys.executable,
                "UV_OFFLINE": "1",
            },
            text=True,
            input=answers,
            capture_output=True,
            check=False,
        )

    listing = run("--list")
    assert listing.returncode == 0, listing.stderr
    assert listing.stdout.splitlines() == ["202501/A", "202502/雪 の日", "B"]
    args = ("_RAW/202501/A", str(raw / "202502/雪 の日"))
    preview = run("-n", *args)
    assert preview.returncode == 0, preview.stderr
    assert str(work / "A") in preview.stdout
    assert str(work / "雪 の日") in preview.stdout
    assert run("A", answers="n\n").returncode != 0
    assert run("A").returncode != 0
    assert run("--yes").returncode != 0
    assert list(work.iterdir()) == []
    assert len(move.discover(raw)) == 3

    done = run(*args, answers="y\n")
    assert done.returncode == 0, done.stderr
    assert move.discover(raw) == [raw / "B"]
    assert sorted(work.iterdir()) == [work / "A", work / "雪 の日"]
    for target in work.iterdir():
        assert (target / "Empty").is_dir()
        assert (target / ".hidden").read_bytes() == b"sidecar"
        assert (target / "Capture/image.raw").read_bytes() == b"photo"
        assert (target / "shoot.cosessiondb").read_bytes() == b"database"


def test_number_selection_moves_only_selected_sessions(
    raw: Path, work: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    answers = iter(["1 3", "y"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    assert move.main([], raw, work) == 0
    assert sorted(work.iterdir()) == [work / "A", work / "B"]
    assert move.discover(raw) == [raw / "202502/雪 の日"]


@pytest.mark.parametrize("choice", ["", "0", "4", "1 a", "1 1"])
def test_invalid_selection_never_moves(
    raw: Path, work: Path, monkeypatch: pytest.MonkeyPatch, choice: str
) -> None:
    answers = iter([choice, "y"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    assert move.main([], raw, work) != 0
    assert len(move.discover(raw)) == 3
    assert list(work.iterdir()) == []


@pytest.mark.parametrize("bad", ["..", "../External/_RAW/B", "202501", "missing", "A", "B"])
def test_rejects_entire_batch_before_moving(raw: Path, work: Path, bad: str) -> None:
    (work / "B").mkdir()
    assert move.main(["--yes", "202501/A", bad], raw, work) != 0
    assert move.discover(raw) == [raw / "202501/A", raw / "202502/雪 の日", raw / "B"]
    assert list(work.iterdir()) == [work / "B"]


def test_rejects_ambiguous_names_and_colliding_targets(raw: Path, work: Path) -> None:
    session(raw / "202503/A")
    session(raw / "202504/a")
    assert move.main(["--yes", "A"], raw, work) != 0
    assert move.main(["--yes", "202501/A", "202504/a"], raw, work) != 0
    assert list(work.iterdir()) == []
    assert move.main(["--yes", "202501/A"], raw, work) == 0
    assert (work / "A/shoot.cosessiondb").read_bytes() == b"database"
    assert (raw / "202503/A/shoot.cosessiondb").read_bytes() == b"database"


@pytest.mark.parametrize("problem", ["link", "dangling", "busy", "orphan", "special", "work-link"])
def test_unsafe_entries_abort(raw: Path, work: Path, problem: str) -> None:
    if problem == "link":
        (raw / "B/Capture/link").symlink_to(raw / "202501")
    elif problem == "dangling":
        (work / "B").symlink_to(work / "missing")
    elif problem == "busy":
        (raw / "B/shoot.cosessiondb-wal").touch()
    elif problem == "orphan":
        (raw / "B/._unknown").write_bytes(b"private")
    elif problem == "special":
        os.mkfifo(raw / "B/pipe")
    else:
        real = work.rename(work.with_name("real"))
        work.symlink_to(real)
    assert move.main(["--yes", "B"], raw, work) != 0
    assert (raw / "B/Capture/image.raw").read_bytes() == b"photo"
    assert not (work / "B/shoot.cosessiondb").exists()


def test_hard_links_are_rejected_before_moving_any_session(raw: Path, work: Path) -> None:
    original = raw / "B/Capture/image.raw"
    alias = original.with_name("second.raw")
    alias.hardlink_to(original)
    assert move.main(["--yes", "A", "B"], raw, work) != 0
    assert list(work.iterdir()) == []
    assert original.samefile(alias)
    assert len(move.discover(raw)) == 3


def test_checks_combined_size_before_first_move(
    raw: Path, work: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(shutil, "disk_usage", lambda _: SimpleNamespace(free=25))
    assert move.main(["--yes", "A", "B"], raw, work) != 0
    assert len(move.discover(raw)) == 3
    assert list(work.iterdir()) == []


@pytest.mark.parametrize("change", ["no-db", "parent-link", "replaced"])
def test_rechecks_candidates_after_selection(
    raw: Path, work: Path, monkeypatch: pytest.MonkeyPatch, change: str
) -> None:
    def answer(prompt: str) -> str:
        if "numbers" not in prompt:
            return "y"
        if change == "no-db":
            (raw / "202501/A/shoot.cosessiondb").unlink()
        elif change == "parent-link":
            other = (raw / "202501").rename(raw.parent / "outside")
            (raw / "202501").symlink_to(other)
        else:
            (raw / "202501/A").rename(raw.parent / "moved")
            session(raw / "202501/A")
        return "1"

    monkeypatch.setattr("builtins.input", answer)
    assert move.main([], raw, work) != 0
    assert (raw / "202501/A/Capture/image.raw").read_bytes() == b"photo"
    assert list(work.iterdir()) == []


@pytest.mark.parametrize("trailer", [b"", bytes(18), bytes(16) + b"\x00\x01" + b"\xff" * 12])
def test_rejects_truncated_appledouble(raw: Path, work: Path, trailer: bytes) -> None:
    data = bytes.fromhex("0005160700020000") + trailer
    metadata = raw / "B/._shoot.cosessiondb"
    metadata.write_bytes(data)
    assert move.main(["--yes", "B"], raw, work) != 0
    assert metadata.read_bytes() == data
    assert list(work.iterdir()) == []


def test_preserves_appledouble_bytes_even_if_the_copier_drops_them(
    raw: Path, work: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data = (
        bytes.fromhex("0005160700020000")
        + b"Mac OS X        "
        + struct.pack(">HIII", 1, 2, 38, 4)
        + b"fork"
    )
    metadata = Path("Capture/._image.raw")
    (raw / "B" / metadata).write_bytes(data)

    def without_metadata(source: Path, target: Path) -> None:
        shutil.copytree(source, target, ignore=shutil.ignore_patterns("._*"))

    monkeypatch.setattr(move, "copy_session", without_metadata)
    assert move.main(["--yes", "B"], raw, work) == 0
    assert (work / "B" / metadata).read_bytes() == data
    assert not (raw / "B").exists()


@pytest.mark.parametrize("parent_link", [True, False])
def test_rechecks_work_directory_after_confirmation(
    raw: Path, work: Path, monkeypatch: pytest.MonkeyPatch, parent_link: bool
) -> None:
    def replace_work(prompt: str) -> str:
        if parent_link:
            work.parent.rename(work.parent.with_name("previous"))
            other = work.parents[1] / "other"
            (other / "_RAW").mkdir(parents=True)
            work.parent.symlink_to(other)
        else:
            work.rename(work.with_name("previous"))
            work.mkdir()
        return "y"

    monkeypatch.setattr("builtins.input", replace_work)
    assert move.main(["B"], raw, work) != 0
    assert list(work.iterdir()) == []
    assert (raw / "B/Capture/image.raw").read_bytes() == b"photo"


@pytest.mark.parametrize("failure", ["copy", "corrupt", "missing", "changed", "collision"])
def test_failure_keeps_original_and_cleans_staging(
    raw: Path, work: Path, monkeypatch: pytest.MonkeyPatch, failure: str
) -> None:
    def damaged_copy(source: Path, target: Path) -> None:
        shutil.copytree(source, target)
        if failure == "copy":
            raise OSError("disk full")
        if failure == "corrupt":
            (target / "Capture/image.raw").write_bytes(b"other")
        elif failure == "missing":
            (target / "Empty").rmdir()
        elif failure == "changed":
            (source / "Capture/late.raw").write_bytes(b"new")
        else:
            (work / "B").mkdir()

    monkeypatch.setattr(move, "copy_session", damaged_copy)
    assert move.main(["--yes", "B"], raw, work) != 0
    assert (raw / "B/Capture/image.raw").read_bytes() == b"photo"
    if failure == "collision":
        assert list(work.iterdir()) == [work / "B"]
        assert list((work / "B").iterdir()) == []
    else:
        assert list(work.iterdir()) == []


@pytest.mark.parametrize("side", ["original", "published"])
@pytest.mark.parametrize("replacement", [b"replacement", b"other"])
def test_cleanup_never_removes_a_changed_file_or_its_only_copy(
    raw: Path, work: Path, monkeypatch: pytest.MonkeyPatch, side: str, replacement: bytes
) -> None:
    publish = move.publish

    def edit_after_publish(staged: Path, target: Path) -> None:
        publish(staged, target)
        changed = raw / "B" if side == "original" else target
        image = changed / "Capture/image.raw"
        before = image.stat()
        image.write_bytes(replacement)
        os.utime(image, ns=(before.st_atime_ns, before.st_mtime_ns))

    monkeypatch.setattr(move, "publish", edit_after_publish)
    assert move.main(["--yes", "B"], raw, work) != 0
    original, copied = (replacement, b"photo") if side == "original" else (b"photo", replacement)
    assert (raw / "B/Capture/image.raw").read_bytes() == original
    assert (work / "B/Capture/image.raw").read_bytes() == copied
