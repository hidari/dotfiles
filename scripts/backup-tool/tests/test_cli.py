"""cli モジュールのテスト。

純粋ヘルパーに加え、main を偽の du / rsync だけを置いた PATH で通して、
事前検査と終了コードを確かめる。
"""

from __future__ import annotations

import logging
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from backup_tool.cli import (
    _default_base_dir,
    _missing_config_message,
    _prepare_log_file,
    _resolve_config_path,
    _resolve_log_dir,
    _should_prompt,
    main,
)
from backup_tool.logging_setup import LogFormat
from tests.conftest import count_lines, du_prints, install_rsync, rsync_calls_path

if TYPE_CHECKING:
    from tests.conftest import FakeCommand, FakeDiskUsage

_REQUIRED = ("du", "rsync")
_MISSING_PREFIX = "エラー: 必要なコマンドが見つかりません: "


@pytest.fixture(autouse=True)
def _reset_backup_tool_logger() -> Iterator[None]:
    """main が足した handler を外す。残すと閉じた capsys のストリームへ書き続ける。"""
    yield
    backup_logger = logging.getLogger("backup_tool")
    for handler in backup_logger.handlers[:]:
        handler.close()
        backup_logger.removeHandler(handler)


class TestResolveConfigPath:
    def test_uses_explicit_path_when_given(self, tmp_path: Path) -> None:
        explicit = tmp_path / "mine.toml"
        assert _resolve_config_path(explicit) == explicit

    def test_falls_back_to_base_dir(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("BACKUP_TOOL_BASE_DIR", str(tmp_path))
        assert _resolve_config_path(None) == tmp_path / "backup.toml"


class TestDefaultBaseDir:
    def test_uses_env_var_when_set(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("BACKUP_TOOL_BASE_DIR", str(tmp_path))
        assert _default_base_dir() == tmp_path

    def test_falls_back_to_cwd_when_unset(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.delenv("BACKUP_TOOL_BASE_DIR", raising=False)
        monkeypatch.chdir(tmp_path)
        assert _default_base_dir() == tmp_path


class TestResolveLogDir:
    def test_uses_config_value_when_present(self, tmp_path: Path) -> None:
        config_path = tmp_path / "backup.toml"
        result = _resolve_log_dir(config_path, "/explicit/log/dir")
        assert result == Path("/explicit/log/dir")

    def test_falls_back_to_sibling_directory(self, tmp_path: Path) -> None:
        config_path = tmp_path / "backup.toml"
        assert _resolve_log_dir(config_path, None) == tmp_path / ".backup_logs"


class TestPrepareLogFile:
    def test_dry_run_returns_none(self, tmp_path: Path) -> None:
        assert _prepare_log_file(tmp_path, dry_run=True) is None

    def test_non_dry_run_creates_dir_and_returns_timestamped_file(self, tmp_path: Path) -> None:
        log_dir = tmp_path / "logs"
        result = _prepare_log_file(log_dir, dry_run=False)
        assert result is not None
        assert log_dir.is_dir()
        assert result.parent == log_dir
        assert result.name.startswith("backup_")
        assert result.name.endswith(".log")


class TestShouldPrompt:
    def test_dry_run_skips_prompt(self) -> None:
        assert _should_prompt(log_format=LogFormat.TEXT, dry_run=True) is False

    def test_json_format_skips_prompt(self) -> None:
        assert _should_prompt(log_format=LogFormat.JSON, dry_run=False) is False


class TestMissingConfigMessage:
    def test_guides_copying_the_example(self, tmp_path: Path) -> None:
        path = tmp_path / "backup.toml"
        message = _missing_config_message(path)
        assert f"設定ファイル: {path}" in message
        assert "backup.example.toml をコピーして backup.toml を作成してください" in message


def _write_config(tmp_path: Path) -> Path:
    """tmp_path 配下のローカルディレクトリ同士のペアを1つ持つ設定を書く。"""
    source = tmp_path / "src"
    destination = tmp_path / "dst"
    source.mkdir()
    destination.mkdir()
    config_path = tmp_path / "backup.toml"
    config_path.write_text(
        "minimum_free_space_gb = 1\n"
        "log_retention_days = 90\n"
        "[[backup_pairs]]\n"
        'name = "local"\n'
        f'source = "{source}"\n'
        f'destination = "{destination}"\n',
        encoding="utf-8",
    )
    return config_path


@pytest.mark.parametrize(
    ("margin", "total_bytes", "copied_to", "expected_exit"),
    [
        pytest.param(0, 2**30, {"dst"}, 2, id="zero-fits-exactly"),
        pytest.param(0, 2**30 - 1024, set(), 3, id="zero-still-checks-source"),
        pytest.param(2, 2 * 2**30, {"other"}, 2, id="stricter-than-default"),
        pytest.param(2, 3 * 2**30, {"dst", "other"}, 0, id="replaces-not-adds"),
    ],
)
def test_pair_margin_only_affects_its_own_mirror(
    tmp_path: Path,
    fake_command: FakeCommand,
    fake_disk_usage: FakeDiskUsage,
    margin: int,
    total_bytes: int,
    copied_to: set[str],
    expected_exit: int,
) -> None:
    # 同じ 1 GB のデータを、個別指定と共通設定の 2 か所へ同期する。
    config = _write_config(tmp_path)
    (tmp_path / "src/file").write_bytes(b"data")
    (tmp_path / "other").mkdir()
    with config.open("a", encoding="utf-8") as stream:
        stream.write(
            f"minimum_free_space_gb = {margin}\n"
            "[[backup_pairs]]\n"
            'name = "default"\n'
            f'source = "{tmp_path / "src"}"\n'
            f'destination = "{tmp_path / "other"}"\n'
        )
    fake_command("du", du_prints(1024 * 1024))
    fake_disk_usage(total_bytes)

    assert main(["--config", str(config), "--log-format=json"]) == expected_exit
    assert {d for d in ("dst", "other") if (tmp_path / d / "file").is_file()} == copied_to


def _write_xattr(path: Path, value: bytes) -> None:
    if sys.platform == "darwin":
        subprocess.run(["xattr", "-wx", "com.apple.ResourceFork", value.hex(), path], check=True)
    else:
        os.setxattr(path, "user.backup_test", value)


def _read_xattr(path: Path) -> bytes:
    if sys.platform == "darwin":
        data = subprocess.check_output(["xattr", "-px", "com.apple.ResourceFork", path])
        return bytes.fromhex(data.decode("ascii"))
    return os.getxattr(path, "user.backup_test")


def test_syncs_attributes_only_for_enabled_pair_with_real_rsync(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    if sys.platform == "darwin":
        # 標準の openrsync が先頭にあり、Homebrew のパスに末尾の / が付く場合。
        monkeypatch.setenv("PATH", "/usr/bin:/bin:/opt/homebrew/bin/:/usr/local/bin/")
    config = _write_config(tmp_path)
    other = tmp_path / "other"
    other.mkdir()
    with config.open("a", encoding="utf-8") as stream:
        stream.write(
            "preserve_xattrs = true\n"
            "[[backup_pairs]]\n"
            'name = "default"\n'
            f'source = "{tmp_path / "src"}"\n'
            f'destination = "{other}"\n'
        )
    # exFAT で一時ファイル名が ._photo... になると属性の転送に失敗する。
    photo = Path("shoot/_photo.raw")
    source = tmp_path / "src" / photo
    source.parent.mkdir()
    source.write_bytes(b"image")
    before, after = b"A" * 512, b"B" * 512
    _write_xattr(source, before)
    os.utime(source, (1_700_000_000, 1_700_000_000))
    (tmp_path / "src/._ignored").write_bytes(b"excluded")
    target = tmp_path / "dst" / photo
    args = ["--config", str(config), "--log-format=json"]
    assert main(args) == 0
    assert target.read_bytes() == b"image"
    assert _read_xattr(target) == before
    assert not (tmp_path / "dst/._ignored").exists()
    capsys.readouterr()

    # 本体のサイズと更新時刻は変えずに、両ペアで属性だけが異なる状態を作る。
    _write_xattr(other / photo, b"C" * 512)
    _write_xattr(source, after)
    for path in (source, other / photo):
        os.utime(path, ns=(target.stat().st_atime_ns, target.stat().st_mtime_ns))
    inode = target.stat().st_ino
    assert main([*args, "--dry-run"]) == 0
    preview = capsys.readouterr().err
    assert preview.count("拡張属性を同期") == 1
    assert ".f........x shoot/_photo.raw" in preview
    assert _read_xattr(target) == before
    assert main(args) == 0
    assert _read_xattr(target) == after
    assert _read_xattr(other / photo) == b"C" * 512
    assert target.stat().st_ino == inode
    assert target.read_bytes() == b"image"


@pytest.mark.parametrize("preserve_xattrs", [False, True])
def test_incomplete_transfer_fails_and_keeps_rsync_diagnostics(
    tmp_path: Path,
    fake_command: FakeCommand,
    capsys: pytest.CaptureFixture[str],
    preserve_xattrs: bool,
) -> None:
    config = _write_config(tmp_path)
    if preserve_xattrs:
        with config.open("a", encoding="utf-8") as stream:
            stream.write("preserve_xattrs = true\n")
    fake_command(
        "rsync",
        "printf '%s\\n' 'rsync: [sender] readdir(.Trashes-old) failed: Operation not permitted (1)'"
        " 'IO error encountered -- skipping file deletion'"
        " 'rsync error: some files/attrs were not transferred (see previous errors) (code 23)'"
        " >&2\nexit 23",
    )
    assert main(["--config", str(config), "--log-format=json"]) == 3
    (log,) = (tmp_path / ".backup_logs").glob("backup_*.log")
    for output in (capsys.readouterr().err, log.read_text()):
        assert "readdir(.Trashes-old) failed: Operation not permitted (1)" in output
        assert "IO error encountered -- skipping file deletion" in output
        assert "some files/attrs were not transferred" in output
        assert "[local] 失敗 (rsync code 23)" in output


def _install_present(fake_command: FakeCommand, tmp_path: Path, *, missing: set[str]) -> Path:
    """missing 以外の必要なコマンドの偽物を置き、rsync の呼び出しを記録するファイルを返す。"""
    if "du" not in missing:
        fake_command("du", du_prints(1))
    if "rsync" not in missing:
        install_rsync(fake_command, tmp_path)
    return rsync_calls_path(tmp_path)


def _reported_missing(err: str) -> set[str]:
    lines = [line for line in err.splitlines() if line.startswith(_MISSING_PREFIX)]
    assert len(lines) == 1, err
    return set(lines[0].removeprefix(_MISSING_PREFIX).split(", "))


class TestMainPreflight:
    @pytest.mark.parametrize("missing", [{"du"}, {"rsync"}, {"du", "rsync"}])
    def test_reports_exactly_the_missing_commands(
        self,
        empty_path: None,
        fake_command: FakeCommand,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
        missing: set[str],
    ) -> None:
        calls = _install_present(fake_command, tmp_path, missing=missing)

        exit_code = main(["--dry-run", "--config", str(_write_config(tmp_path))])

        assert exit_code == 1
        err = capsys.readouterr().err
        assert _reported_missing(err) == missing
        for name in set(_REQUIRED) - missing:
            assert name not in err
        assert count_lines(calls) == 0

    def test_runs_the_backup_when_every_command_is_present(
        self,
        empty_path: None,
        fake_command: FakeCommand,
        tmp_path: Path,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        # 上の不在ケースの対照。偽物だけの PATH で main が最後まで通ることを確かめる
        calls = _install_present(fake_command, tmp_path, missing=set())

        exit_code = main(["--dry-run", "--config", str(_write_config(tmp_path))])

        assert exit_code == 0
        assert _MISSING_PREFIX not in capsys.readouterr().err
        assert count_lines(calls) == 1

    def test_stops_before_logging_setup_and_prompt(
        self,
        empty_path: None,
        fake_command: FakeCommand,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        # dry-run ではログファイルもプロンプトも無く順序が見えないので、通常の実行で確かめる
        _install_present(fake_command, tmp_path, missing={"rsync"})
        monkeypatch.setattr(sys.stdin, "isatty", lambda: True)

        def refuse_prompt(_prompt: str = "") -> str:
            raise AssertionError("確認プロンプトに到達した")

        monkeypatch.setattr("builtins.input", refuse_prompt)
        config_path = _write_config(tmp_path)

        exit_code = main(["--config", str(config_path)])

        assert exit_code == 1
        assert _reported_missing(capsys.readouterr().err) == {"rsync"}
        assert not (config_path.parent / ".backup_logs").exists()


class TestMainUsageErrors:
    @pytest.mark.parametrize("argv", [["--no-such-option"], ["--log-format", "xml"]])
    def test_usage_error_exits_with_config_error_code(
        self, argv: list[str], capsys: pytest.CaptureFixture[str]
    ) -> None:
        # 2は「一部のペアが失敗」なので、引数の誤りは設定不備と同じ1にする
        with pytest.raises(SystemExit) as excinfo:
            main(argv)
        assert excinfo.value.code == 1
        assert "usage:" in capsys.readouterr().err

    def test_help_exits_zero(self, capsys: pytest.CaptureFixture[str]) -> None:
        with pytest.raises(SystemExit) as excinfo:
            main(["--help"])
        assert excinfo.value.code == 0
        assert "usage:" in capsys.readouterr().out


def _photo_config(tmp_path: Path) -> Path:
    config = _write_config(tmp_path)
    for name in ("Pictures", "Archive"):
        (tmp_path / name / "_RAW").mkdir(parents=True)
        (tmp_path / "Backup" / name / "_RAW").mkdir(parents=True)
        with config.open("a", encoding="utf-8") as stream:
            stream.write(
                "[[backup_pairs]]\n"
                f'name = "{name}"\n'
                f'source = "{tmp_path / name / "_RAW"}"\n'
                f'destination = "{tmp_path / "Backup" / name / "_RAW"}"\n'
                "prune_finder_metadata = true\n"
            )
    return config


def test_zero_retention_keeps_this_runs_log(tmp_path: Path) -> None:
    config = _write_config(tmp_path)
    config.write_text(
        config.read_text().replace("log_retention_days = 90", "log_retention_days = 0")
    )
    old = tmp_path / ".backup_logs/backup_previous.log"
    old.parent.mkdir()
    old.touch()
    assert main(["--config", str(config), "--log-format=json"]) == 0
    assert not old.exists()
    (current,) = old.parent.glob("backup_*.log")
    assert "exit=0" in current.read_text()


@pytest.mark.parametrize("overlap", ["same", "ancestor", "child", "link", "other", "destination"])
def test_refuses_overlapping_mirrors_before_any_rsync(
    tmp_path: Path, fake_command: FakeCommand, overlap: str
) -> None:
    config = _photo_config(tmp_path)
    source = tmp_path / "src"
    target = tmp_path / "dst"
    if overlap == "same":
        target = source
    elif overlap == "ancestor":
        source = target / "shoot"
        source.mkdir()
    elif overlap == "child":
        target = source / "backup"
        target.mkdir()
    elif overlap == "link":
        target = tmp_path / "alias"
        target.symlink_to(source)
    elif overlap == "other":
        target = tmp_path / "Archive"
    else:
        target = tmp_path / "Backup"
    config.write_text(
        config.read_text()
        .replace(str(tmp_path / "src"), str(source))
        .replace(str(tmp_path / "dst"), str(target))
    )
    calls = _install_present(fake_command, tmp_path, missing=set())
    assert main(["--config", str(config), "--pair", "local", "--dry-run"]) != 0
    assert count_lines(calls) == 0


@pytest.mark.parametrize("swap", ["source", "destination", "unselected", "directory"])
def test_rechecks_paths_after_confirmation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, swap: str
) -> None:
    config = _photo_config(tmp_path)
    archive = tmp_path / "Archive/_RAW"
    target = tmp_path / "dst"
    photo = archive / "photo.raw"
    photo.write_bytes(b"original")
    (tmp_path / "src/new.raw").write_bytes(b"new")

    def confirm(prompt: str) -> str:
        if swap == "unselected":
            archive.rename(target / "moved")
            archive.symlink_to(target / "moved")
        else:
            path = tmp_path / "src" if swap == "source" else target
            path.rename(tmp_path / "previous")
            if swap == "directory":
                path.mkdir()
            else:
                path.symlink_to(archive)
        return "y"

    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", confirm)
    assert main(["--config", str(config), "--pair", "local"]) == 3
    assert photo.read_bytes() == b"original"
    assert not (target / "new.raw").exists()


class TestPairSelection:
    def test_mirrors_only_selected_pairs_with_real_rsync(self, tmp_path: Path) -> None:
        config = _photo_config(tmp_path)
        other = tmp_path / "dst/unrelated"
        other.write_bytes(b"untouched")
        for name in ("Pictures", "Archive"):
            source = tmp_path / name / "_RAW"
            target = tmp_path / "Backup" / name / "_RAW"
            (source / "month/shoot").mkdir(parents=True)
            (source / "month/shoot/test.cosessiondb").write_bytes(name.encode())
            (target / "old/Capture").mkdir(parents=True)
            (target / "old/Capture/image.raw").write_bytes(b"obsolete")
            (target / "month").mkdir()
            for metadata in (".DS_Store", "._photo"):
                (source / "month" / metadata).write_bytes(b"new")
                (target / "month" / metadata).write_bytes(b"keep")
                (target / "old/Capture" / metadata).write_bytes(b"obsolete")

        args = [
            "--config",
            str(config),
            "--pair",
            "Archive",
            "--pair",
            "Pictures",
            "--log-format=json",
        ]
        assert main([*args, "--dry-run"]) == 0
        for name in ("Pictures", "Archive"):
            assert sorted(p.name for p in (tmp_path / "Backup" / name / "_RAW").iterdir()) == [
                "month",
                "old",
            ]
        assert main(args) == 0
        for name in ("Pictures", "Archive"):
            target = tmp_path / "Backup" / name / "_RAW"
            assert sorted(p.name for p in target.iterdir()) == ["month"]
            assert (target / "month/shoot/test.cosessiondb").read_bytes() == name.encode()
            assert (target / "month/.DS_Store").read_bytes() == b"keep"
            assert (target / "month/._photo").read_bytes() == b"keep"
            assert (
                tmp_path / name / "_RAW/month/shoot/test.cosessiondb"
            ).read_bytes() == name.encode()
        assert other.read_bytes() == b"untouched"

    @pytest.mark.parametrize("bad", ["missing", "duplicate"])
    def test_invalid_name_stops_before_any_sync(
        self,
        tmp_path: Path,
        fake_command: FakeCommand,
        bad: str,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        config = _photo_config(tmp_path)
        if bad == "duplicate":
            config.write_text(config.read_text().replace('name = "local"', 'name = "Archive"'))
        calls = _install_present(fake_command, tmp_path, missing=set())
        name = "missing" if bad == "missing" else "Archive"
        assert main(["--config", str(config), "--pair", "Pictures", "--pair", name]) == 1
        assert name in capsys.readouterr().err
        assert count_lines(calls) == 0
