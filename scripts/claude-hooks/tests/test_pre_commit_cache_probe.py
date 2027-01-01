"""guard_probes.probe_pre_commit_cache の仕様。

pre-commit は、hook のリポジトリを展開した先を SQLite の DB (db.db の repos 表) に記録する。
キャッシュの掃除が展開先だけを消して DB を残すと、pre-commit は DB を信じて存在しない
マニフェストを開き、InvalidManifestError でコミットを止める。2026-12-23 に掃除ツールが実際に
この状態を作り、以後のセッションは一時キャッシュで迂回したので、共有側は壊れたまま残った。

DB の形は pre-commit が決める。ここで作る DB の CREATE 文は pre-commit の store.py から写した
もので、本物の書き手が作る DB でも同じに読めることは末尾の契約テストが pin する。
"""

from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import time
from contextlib import closing
from pathlib import Path

import guard_probes
import pytest
from conftest import run_guard_health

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


def _default_store(home: Path) -> Path:
    """環境変数が無いときに pre-commit が使う置き場。"""
    return home / ".cache" / "pre-commit"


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


@pytest.mark.parametrize("rows", [{"v5": True, "v6": True}, {}], ids=["all-present", "no-rows"])
def test_展開先を失った行が無ければ健全(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, rows: dict[str, bool]
) -> None:
    home = _home(tmp_path, monkeypatch)
    _store(_default_store(home), rows)

    assert guard_probes.probe_pre_commit_cache().healthy is True


def test_展開先を失った行があれば件数と直し方を添えて沈黙(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = _home(tmp_path, monkeypatch)
    store = _store(_default_store(home), {"v4": False, "v5": True, "v6": False})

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
    _store(_default_store(home), {"v5": False})

    detail = guard_probes.probe_pre_commit_cache().detail

    assert "PRE_COMMIT_HOME" in detail
    assert "迂回しない" in detail


def test_展開先が通常ファイルに置き換わっていても沈黙(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = _home(tmp_path, monkeypatch)
    store = _store(_default_store(home), {"v5": False})
    (store / "repov5").write_text("", encoding="utf-8")

    assert guard_probes.probe_pre_commit_cache().healthy is False


def test_展開先が文字列でない行も欠落として数える(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """SQLite は列の型を強制しないので、TEXT の列にも BLOB が入る。パスとして扱えない値は欠落。"""
    home = _home(tmp_path, monkeypatch)
    store = _store(_default_store(home), {"v5": True})
    with closing(sqlite3.connect(store / "db.db")) as db:
        db.execute("INSERT INTO repos VALUES (?, 'v6', X'00FF')", (_HOOKS_REPO,))
        db.commit()

    result = guard_probes.probe_pre_commit_cache()

    assert result.healthy is False
    assert "2 行のうち 1 行" in result.detail


@pytest.mark.parametrize(
    ("variable", "value", "store"),
    [("PRE_COMMIT_HOME", "elsewhere", "elsewhere"), ("XDG_CACHE_HOME", "xdg", "xdg/pre-commit")],
)
def test_置き場は_pre_commit_と同じ環境変数で決まる(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, variable: str, value: str, store: str
) -> None:
    """既定の置き場が健全でも、pre-commit が実際に使う置き場が壊れていれば沈黙する。"""
    home = _home(tmp_path, monkeypatch)
    _store(_default_store(home), {"v5": True})
    _store(tmp_path / store, {"v5": False})
    monkeypatch.setenv(variable, str(tmp_path / value))

    result = guard_probes.probe_pre_commit_cache()

    assert result.healthy is False
    assert str(tmp_path / store / "db.db") in result.detail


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
    _store(_default_store(home), {"v5": False})
    monkeypatch.setenv("PRE_COMMIT_HOME", "")
    monkeypatch.setenv("XDG_CACHE_HOME", "")

    assert guard_probes.probe_pre_commit_cache().healthy is False


def test_置き場のパスに_URI_の区切り文字があっても同じ_DB_を開く(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """DB は URI で開く。`?` `#` `%` を素通しにすると、別のパスとして解釈される。

    壊れた行の件数まで見るのは、開けなかったときも沈黙にはなるため。件数が合っていれば、
    意図した DB を読めている。
    """
    _home(tmp_path, monkeypatch)
    store = _store(tmp_path / "a b#c?d%41e", {"v4": True, "v5": False})
    monkeypatch.setenv("PRE_COMMIT_HOME", str(store))

    result = guard_probes.probe_pre_commit_cache()

    assert result.healthy is False
    assert "2 行のうち 1 行" in result.detail


@pytest.mark.parametrize(
    ("content", "reason"),
    [(b"not a sqlite database" * 64, "SQLITE_NOTADB"), (b"", "SQLITE_ERROR")],
    ids=["not-a-database", "no-repos-table"],
)
def test_読めない_DB_は理由の名前を添えて沈黙(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: bytes, reason: str
) -> None:
    """空のファイルは SQLite として開けるが、pre-commit は表を作り直さないので止まる。"""
    home = _home(tmp_path, monkeypatch)
    store = _default_store(home)
    store.mkdir(parents=True)
    (store / "db.db").write_bytes(content)

    result = guard_probes.probe_pre_commit_cache()

    assert result.healthy is False
    assert f"読めない ({reason})" in result.detail


def test_読めない理由に_DB_の中身を載せない(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """列が UTF-8 として読めないとき、例外の文面は列の値をそのまま含む。

    沈黙の文面はセッションの文脈へ入るので、DB を書ける者が文面を決められる経路になる。
    理由は種類の名前だけを載せる。
    """
    home = _home(tmp_path, monkeypatch)
    store = _store(_default_store(home), {"v5": True})
    with closing(sqlite3.connect(store / "db.db")) as db:
        # "/injected" の後ろに、UTF-8 として不正な 1 バイトを置く
        db.execute(
            "INSERT INTO repos VALUES (?, 'v6', CAST(X'2F696E6A6563746564FF' AS TEXT))",
            (_HOOKS_REPO,),
        )
        db.commit()

    result = guard_probes.probe_pre_commit_cache()

    assert result.healthy is False
    assert "読めない (OperationalError)" in result.detail
    assert "injected" not in result.detail


def test_書き込み中で読めない_DB_は健全として扱う(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """排他ロックは pre-commit が DB を使っている合図で、壊れている証拠ではない。

    読めないことを沈黙にすると、使用中の健全な DB を消すよう勧めることになる。ロックが外れた
    あとのセッションが測り直すので、ここでは判定を見送る。待つ時間も短く切る。SQLite の既定は
    5 秒で、フックに許された時間の半分を使う。
    """
    home = _home(tmp_path, monkeypatch)
    store = _store(_default_store(home), {"v5": False})

    with closing(sqlite3.connect(store / "db.db", isolation_level=None)) as writer:
        writer.execute("BEGIN EXCLUSIVE")
        started = time.monotonic()
        locked = guard_probes.probe_pre_commit_cache()
        waited = time.monotonic() - started
        writer.execute("ROLLBACK")

    assert locked.healthy is True
    assert waited < 3
    # ロックが外れれば、同じ DB の欠落を告げる (上の健全が欠落の見落としではないことの対照)
    assert guard_probes.probe_pre_commit_cache().healthy is False


def test_プローブは読めた_DB_を書き換えない(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """告げるだけの層なので、壊れた DB を見つけても直さない。journal も残さない。"""
    home = _home(tmp_path, monkeypatch)
    store = _store(_default_store(home), {"v5": False})
    before = (store / "db.db").read_bytes()

    guard_probes.probe_pre_commit_cache()

    assert (store / "db.db").read_bytes() == before
    assert sorted(p.name for p in store.iterdir()) == ["db.db"]


def test_guard_health_を別プロセスで起動すると展開先の欠落を告げる(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """実際の消費者 (SessionStart のフック) の側から見る。直したあとは告げない。"""
    home = _home(tmp_path, monkeypatch)
    store = _store(_default_store(home), {"v5": False})

    broken = json.loads(run_guard_health(home))
    assert "[pre-commit-cache]" in broken["systemMessage"]
    assert "[pre-commit-cache]" in broken["hookSpecificOutput"]["additionalContext"]

    (store / "repov5").mkdir()
    assert "[pre-commit-cache]" not in run_guard_health(home)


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
