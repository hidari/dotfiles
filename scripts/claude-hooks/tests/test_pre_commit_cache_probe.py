"""guard_probes.probe_pre_commit_cache の仕様。

pre-commit は、hook のリポジトリを展開した先を SQLite の DB (db.db の repos 表) に記録する。
キャッシュの掃除が展開先だけを消して DB を残すと、pre-commit は DB を信じて存在しない
マニフェストを開き、InvalidManifestError でコミットを止める。2026-12-23 に掃除ツールが実際に
この状態を作り、以後のセッションは一時キャッシュで迂回したので、共有側は壊れたまま残った。

DB の形は pre-commit が決める。ここで作る DB の CREATE 文は pre-commit の store.py から写した
もので、本物の書き手が作る DB でも同じに読めることは末尾の契約テストが pin する。
"""

from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import guard_probes
import pytest
from conftest import HOOKS_DIR

# pre-commit 4.7.0 の store.py が DB を作るときの文
_CREATE_REPOS = (
    "CREATE TABLE repos ("
    "    repo TEXT NOT NULL,"
    "    ref TEXT NOT NULL,"
    "    path TEXT NOT NULL,"
    "    PRIMARY KEY (repo, ref)"
    ");"
)
_HOOKS_REPO = "https://github.com/pre-commit/pre-commit-hooks"


def _home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """置き場を決める環境変数を外し、HOME だけで決まる状態にする。"""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("PRE_COMMIT_HOME", raising=False)
    monkeypatch.delenv("XDG_CACHE_HOME", raising=False)
    return home


def _store(root: Path, rows: dict[str, bool]) -> Path:
    """ref ごとに展開先を作る (True) か作らない (False) かを指定して、DB を持つ置き場を作る。"""
    root.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(root / "db.db")) as db:
        db.execute(_CREATE_REPOS)
        for ref, present in rows.items():
            clone = root / f"repo{ref}"
            if present:
                clone.mkdir()
            db.execute("INSERT INTO repos VALUES (?, ?, ?)", (_HOOKS_REPO, ref, str(clone)))
        db.commit()
    return root


def test_DB_が無ければ健全(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """pre-commit を一度も走らせていないマシンでは置き場ごと無い。それは壊れていない。"""
    _home(tmp_path, monkeypatch)

    result = guard_probes.probe_pre_commit_cache()

    assert result.healthy is True
    assert result.detail == ""


def test_全行の展開先が在れば健全(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    home = _home(tmp_path, monkeypatch)
    _store(home / ".cache" / "pre-commit", {"v5": True, "v6": True})

    assert guard_probes.probe_pre_commit_cache().healthy is True


def test_行が無ければ健全(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    home = _home(tmp_path, monkeypatch)
    _store(home / ".cache" / "pre-commit", {})

    assert guard_probes.probe_pre_commit_cache().healthy is True


def test_展開先を失った行があれば件数と直し方を添えて沈黙(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = _home(tmp_path, monkeypatch)
    store = _store(home / ".cache" / "pre-commit", {"v4": False, "v5": True, "v6": False})

    result = guard_probes.probe_pre_commit_cache()

    assert result.healthy is False
    assert "3 行のうち 2 行" in result.detail
    assert str(store / "db.db") in result.detail
    assert "InvalidManifestError" in result.detail


def test_沈黙の文面は一時キャッシュでの迂回を止める(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """迂回はコミットを通すが、共有のキャッシュを壊れたまま残す。

    実際に 3 回のセッションが PRE_COMMIT_HOME を一時ディレクトリへ向けて通し、4 回目の
    セッションが同じ場所で止まった。直し方だけを書くと、迂回のほうが手数が少ないので選ばれる。
    """
    home = _home(tmp_path, monkeypatch)
    _store(home / ".cache" / "pre-commit", {"v5": False})

    detail = guard_probes.probe_pre_commit_cache().detail

    assert "PRE_COMMIT_HOME" in detail
    assert "迂回しない" in detail


def test_展開先が通常ファイルに置き換わっていても沈黙(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = _home(tmp_path, monkeypatch)
    store = _store(home / ".cache" / "pre-commit", {"v5": False})
    (store / "repov5").write_text("", encoding="utf-8")

    assert guard_probes.probe_pre_commit_cache().healthy is False


@pytest.mark.parametrize(
    ("variable", "relative"),
    [("PRE_COMMIT_HOME", "elsewhere"), ("XDG_CACHE_HOME", "xdg/pre-commit")],
)
def test_置き場は_pre_commit_と同じ環境変数で決まる(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, variable: str, relative: str
) -> None:
    """既定の置き場が健全でも、pre-commit が実際に使う置き場が壊れていれば沈黙する。"""
    home = _home(tmp_path, monkeypatch)
    _store(home / ".cache" / "pre-commit", {"v5": True})
    store = _store(tmp_path / relative, {"v5": False})
    monkeypatch.setenv(variable, str(tmp_path / relative.split("/")[0]))

    result = guard_probes.probe_pre_commit_cache()

    assert result.healthy is False
    assert str(store / "db.db") in result.detail


def test_PRE_COMMIT_HOME_は_XDG_CACHE_HOME_より優先される(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _home(tmp_path, monkeypatch)
    _store(tmp_path / "xdg" / "pre-commit", {"v5": False})
    _store(tmp_path / "override", {"v5": True})
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "xdg"))
    monkeypatch.setenv("PRE_COMMIT_HOME", str(tmp_path / "override"))

    assert guard_probes.probe_pre_commit_cache().healthy is True


def test_空の環境変数は未設定として扱う(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """pre-commit は `or` で畳むので、空文字列は既定の置き場へ落ちる。"""
    home = _home(tmp_path, monkeypatch)
    _store(home / ".cache" / "pre-commit", {"v5": False})
    monkeypatch.setenv("PRE_COMMIT_HOME", "")
    monkeypatch.setenv("XDG_CACHE_HOME", "")

    assert guard_probes.probe_pre_commit_cache().healthy is False


def test_DB_として読めなければ沈黙(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    home = _home(tmp_path, monkeypatch)
    store = home / ".cache" / "pre-commit"
    store.mkdir(parents=True)
    (store / "db.db").write_bytes(b"not a sqlite database" * 64)

    result = guard_probes.probe_pre_commit_cache()

    assert result.healthy is False
    assert "読めない" in result.detail


def test_repos_表が無ければ沈黙(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """空のファイルは SQLite として開けるが、pre-commit は表を作り直さないので止まる。"""
    home = _home(tmp_path, monkeypatch)
    store = home / ".cache" / "pre-commit"
    store.mkdir(parents=True)
    (store / "db.db").touch()

    result = guard_probes.probe_pre_commit_cache()

    assert result.healthy is False
    assert "読めない" in result.detail


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_プローブは置き場を書き換えない(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """告げるだけの層なので、壊れた DB を見つけても直さない。journal も残さない。"""
    home = _home(tmp_path, monkeypatch)
    store = _store(home / ".cache" / "pre-commit", {"v5": False})
    before = _digest(store / "db.db")

    guard_probes.probe_pre_commit_cache()

    assert _digest(store / "db.db") == before
    assert sorted(p.name for p in store.iterdir()) == ["db.db"]


def test_guard_health_を別プロセスで起動すると展開先の欠落を告げる(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """実際の消費者 (SessionStart のフック) の側から見る。直したあとは告げない。"""
    home = _home(tmp_path, monkeypatch)
    store = _store(home / ".cache" / "pre-commit", {"v5": False})

    def run() -> str:
        return subprocess.run(
            [sys.executable, str(HOOKS_DIR / "guard-health.py")],
            input="{}",
            capture_output=True,
            text=True,
            env={"HOME": str(home), "PATH": "/usr/bin:/bin"},
            check=True,
            timeout=60,
        ).stdout

    broken = json.loads(run())
    assert "[pre-commit-cache]" in broken["systemMessage"]
    assert "[pre-commit-cache]" in broken["hookSpecificOutput"]["additionalContext"]

    (store / "repov5").mkdir()
    assert "[pre-commit-cache]" not in run()


@pytest.mark.skipif(shutil.which("pre-commit") is None, reason="pre-commit が PATH に無い")
def test_本物の_pre_commit_が作った_DB_でも同じに読める(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """契約テスト。pre-commit が表や列の名前を変えたら、上の fixture ではなくここが落ちる。

    `pre-commit gc` は置き場が無ければ DB を作ってから走る。通信はしない。
    """
    _home(tmp_path, monkeypatch)
    store = tmp_path / "real"
    monkeypatch.setenv("PRE_COMMIT_HOME", str(store))
    subprocess.run(
        ["pre-commit", "gc"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=True,
        timeout=120,
    )
    assert guard_probes.probe_pre_commit_cache().healthy is True

    with closing(sqlite3.connect(store / "db.db")) as db:
        db.execute(
            "INSERT INTO repos VALUES (?, ?, ?)", (_HOOKS_REPO, "v5", str(store / "repo-gone"))
        )
        db.commit()

    result = guard_probes.probe_pre_commit_cache()

    assert result.healthy is False
    assert "1 行のうち 1 行" in result.detail
