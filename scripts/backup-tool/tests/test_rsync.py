"""rsync のオプションと外部コマンドの出力・終了コードの扱いを検証する。"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from backup_tool.rsync import build_options, run

if TYPE_CHECKING:
    from tests.conftest import FakeCommand


class TestBuildOptions:
    def test_default_mirror_protects_excludes_in_order(self) -> None:
        options = build_options(excludes=(".DS_Store", "._*", "cache/"), dry_run=False)
        assert options == [
            "-avh",
            "--delete-before",
            "--progress",
            "--stats",
            "--exclude=.DS_Store",
            "--exclude=._*",
            "--exclude=cache/",
        ]

    @pytest.mark.parametrize("platform", ["darwin", "linux"])
    @pytest.mark.parametrize("dry_run", [False, True])
    def test_xattrs_preserves_appledouble_exclusion(
        self, monkeypatch: pytest.MonkeyPatch, platform: str, dry_run: bool
    ) -> None:
        monkeypatch.setattr(sys, "platform", platform)
        options = build_options(excludes=("._*",), dry_run=dry_run, preserve_xattrs=True)
        assert options.count("--xattrs") == 1
        assert "--itemize-changes" in options
        assert "--exclude=._*" in options
        # macOS では _ で始まるファイルの一時名が AppleDouble の ._* と衝突する。
        temp_dirs = [opt for opt in options if opt.startswith("--temp-dir=")]
        assert temp_dirs == (["--temp-dir=."] if platform == "darwin" else [])
        # x フィルターを付けると rsync 既定の名前空間保護が外れるので macOS に限定する。
        filters = [opt for opt in options if opt.startswith("--filter=")]
        if platform == "darwin":
            assert filters == [
                "--filter=-x com.apple.provenance",
                "--filter=-x com.apple.macl",
            ]
        else:
            assert filters == []
        assert "--delete-excluded" not in options
        assert ("--dry-run" in options) is dry_run

    def test_only_finder_metadata_can_expire_with_a_directory(self) -> None:
        options = build_options(
            excludes=(".DS_Store", "._*", ".Trashes", "keep"),
            dry_run=True,
            prune_finder_metadata=True,
        )
        assert options[-5:] == [
            "--filter=-p .DS_Store",
            "--filter=-p ._*",
            "--exclude=.Trashes",
            "--exclude=keep",
            "--dry-run",
        ]


class TestRun:
    def test_relative_paths_are_local_even_with_a_leading_dash_or_colon(
        self, fake_command: FakeCommand, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        fake_command("rsync", "printf '%s\\n' \"$@\"")
        args: list[str] = []
        result = run(
            source=Path("-source"),
            destination=Path("local:backup 1"),
            options=["--dry-run"],
            on_output=args.append,
        )

        assert result == 0
        assert args == ["--dry-run", f"{Path.cwd()}/-source/", f"{Path.cwd()}/local:backup 1"]

    def test_propagates_nonzero_exit_code_with_stderr_lines(
        self, fake_command: FakeCommand, tmp_path: Path
    ) -> None:
        # 失敗の理由は stderr に出るので、stdout と同じ経路で上位へ渡ることまで確かめる
        fake_command(
            "rsync",
            "printf '%s\\n' 'sending incremental file list'\n"
            "printf '%s\\n' 'rsync: connection unexpectedly closed' >&2\n"
            "exit 12",
        )
        lines: list[str] = []

        result = run(
            source=tmp_path / "src",
            destination=tmp_path / "dst",
            options=[],
            on_output=lines.append,
        )

        assert result == 12
        assert lines == [
            "sending incremental file list",
            "rsync: connection unexpectedly closed",
        ]

    def test_replaces_undecodable_bytes_and_keeps_reading(
        self, fake_command: FakeCommand, tmp_path: Path
    ) -> None:
        # ファイル名などに UTF-8 でないバイトが混じっても、1行を壊すだけで実行は続ける
        fake_command(
            "rsync",
            "printf 'bad \\377 name\\n'\nprintf '%s\\n' 'next line'\nexit 0",
        )
        lines: list[str] = []

        result = run(
            source=tmp_path / "src",
            destination=tmp_path / "dst",
            options=[],
            on_output=lines.append,
        )

        assert result == 0
        assert lines == ["bad \ufffd name", "next line"]

    @pytest.mark.usefixtures("empty_path")
    def test_raises_when_rsync_is_missing(self, tmp_path: Path) -> None:
        # rsync が無いことは終了コードに畳まず、FileNotFoundError として呼び出し元へ渡す
        lines: list[str] = []
        with pytest.raises(FileNotFoundError):
            run(
                source=tmp_path / "src",
                destination=tmp_path / "dst",
                options=[],
                on_output=lines.append,
            )
        assert lines == []
