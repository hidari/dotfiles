"""pre-commit hook の配線テスト。

CI ミラーを持たない hook や、健全時の出力が「何も見ていない」と区別できない hook は、
配線が外れても誰も気づかない。ここで構造として縛る。

YAML は safe_load で構造として読む (規範は home/.claude/rules/testing-practices.md。
行パースの前例は scripts/tests/ast-grep-wiring-probe.py の docstring にある通り
false pass / false fail の両方を起こした)。
"""

from __future__ import annotations

import re
from typing import Any

import yaml

from config_guard.git_run import tracked_files
from config_guard.tool_provisioning import PRECOMMIT_CONFIG_PATH
from tests.conftest import REPO_ROOT

_PRECOMMIT_CONFIG_PATH = REPO_ROOT / PRECOMMIT_CONFIG_PATH


def _precommit_config() -> dict[str, Any]:
    with _PRECOMMIT_CONFIG_PATH.open(encoding="utf-8") as handle:
        data: dict[str, Any] = yaml.safe_load(handle)
    return data


def _single_hook(hook_id: str) -> dict[str, Any]:
    """id で hook を 1 つ取り出す。消えた場合も複製された場合もここで落とす。

    0 件を空リストで返すと、後続の assert が 1 つも実行されないまま緑になる。
    """
    hooks: list[dict[str, Any]] = [
        hook
        for repo in _precommit_config().get("repos", [])
        for hook in repo.get("hooks", [])
        if hook.get("id") == hook_id
    ]
    assert len(hooks) == 1
    return hooks[0]


def test_precommit_config_has_no_top_level_key_that_narrows_every_hook() -> None:
    # トップレベルの exclude / files / default_stages / default_install_hook_types は、hook を
    # 1 つも書き換えずに全 hook の対象や取り付けを変える。名前を並べて禁じると新しいキーが
    # 抜けるので、今あるキーの集合を固定する
    assert set(_precommit_config()) == {"repos"}


def test_precommit_scan_hook_always_runs() -> None:
    # 発火条件を持つ限り「入力ファイルの編集で発火しない検査」が構造的に作れてしまう。
    # always_run: true はその集合を空にする唯一の閉じた形なので、値そのものを pin する。
    # files 方式へ戻ると、検査追加のたびに scan() への配線と files への追記が独立した
    # 手作業になり、追記漏れが silent に起きる (mise で実際に起きた)
    assert _single_hook("config-guard-scan").get("always_run") is True


def test_issue_ref_notation_hook_checks_the_diff_only() -> None:
    # 入口の選択と CI ミラーを張らない理由は .pre-commit-config.yaml の hook 直上が持つ。
    # ここで縛るのは、その設計が壊れる 3 つの形だけ。
    hook = _single_hook("issue-ref-notation")
    entry = hook["entry"]
    assert "issue-id.py" in entry
    # 全走査の入口へ変わると既存違反で常時赤になり、hook ごと外される
    assert "--check-diff" in entry
    # 差分は引数で渡らないので pre-commit がファイル名を渡す形にしない。
    # always_run が外れると「Issue を触らないコミットでは走らない」に化ける
    assert hook.get("pass_filenames") is False
    assert hook.get("always_run") is True
    # パスの実在は縛れない。検査器は apm の deploy 先に在り fresh clone と CI には
    # 存在しないので、実在を assert すると CI が赤くなる。不在時に無音で素通りしない
    # ことは python3 自身の exit 2 が担保するため、ここは entry の形だけを見る


def test_issue_scoped_artifacts_hook_matches_upstream_default_paths_only() -> None:
    # issue-scoped-artifacts hook の健全時の出力は常に "(no files to check)Skipped"
    # である。移行で docs/superpowers/{plans,specs}/ が消えたため、通常のコミットでも
    # --all-files でも永久に 1 件もマッチしない。そのため「files の正規表現が正しく
    # 効いている」状態と「typo が入った」「hook ブロックごと消えた/複製された」
    # 「exclude や types が事故で付いた」状態がすべて同一の出力になり、hook の出力からは
    # 壊れたことに気づけない。
    # 正規表現の literal はここに再掲せず .pre-commit-config.yaml から読んでコンパイルする
    pattern = re.compile(_single_hook("issue-scoped-artifacts")["files"])

    # positive: 上流 superpowers (brainstorming / writing-plans) の既定パス
    assert pattern.search("docs/superpowers/plans/2026-08-02-example.md")
    assert pattern.search("docs/superpowers/specs/2026-08-02-example-design.md")

    # negative: マッチしてはいけない経路。無いと「何をしても落ちる hook」と区別できない
    assert not pattern.search("docs/superpowers/archive/2026-07-03-session-handoff-design.md")
    assert not pattern.search("docs/issues/16_example/16-spec.md")
    assert not pattern.search("docs/issues/closed/15_example/15-plan.md")


def test_leak_guard_denylist_hook_runs_the_fail_closed_entry_on_every_commit() -> None:
    # CI ミラーを持たない hook (リストは開発機にしか無い) なので、配線が外れても誰も気づかない。
    # fail-closed の理由は scripts/leak-guard/denylist-check.sh、always_run の理由は
    # .pre-commit-config.yaml の hook 直上が持つ。ここは checker の直接呼び出しへ戻す変異と、
    # always_run を files に替える変異を落とす
    hook = _single_hook("leak-guard-denylist")
    assert hook["entry"] == "bash scripts/leak-guard/denylist-check.sh"
    assert hook.get("pass_filenames") is False
    assert hook.get("always_run") is True


# shellcheck が読む方言 (sh / bash / dash / ksh) を指す shebang。zsh は読めないので含めない
_SHELL_SHEBANG = re.compile(rb"#!.*\b(ba|da|k)?sh\b")


def _tracked_shell_scripts() -> list[str]:
    """追跡下のファイルのうち、1 行目が `_SHELL_SHEBANG` に合うもの。"""
    scripts = []
    for path in tracked_files(str(REPO_ROOT), "."):
        target = REPO_ROOT / path
        if not target.is_file():
            continue
        with target.open("rb") as handle:
            if _SHELL_SHEBANG.match(handle.readline()):
                scripts.append(path)
    return scripts


def test_shellcheck_hook_selects_every_tracked_shell_script() -> None:
    # CI ミラーを張らない理由と、拡張子だけで選ばない理由は .pre-commit-config.yaml の hook 直上が
    # 持つ。ここは対象の漏れと、対象を絞るキーの混入を落とす
    hook = _single_hook("shellcheck")
    assert hook["entry"] == "shellcheck -x -P SCRIPTDIR"
    # 対象を決めるのが files だけであることを縛る。exclude / types / stages などが足されると、
    # files が全件を選んでいても hook はそのファイルを見なくなる
    assert set(hook) == {"id", "name", "language", "entry", "files"}
    pattern = re.compile(hook["files"])

    scripts = _tracked_shell_scripts()
    # 母集団が空だと下の比較は必ず通る。拡張子のあるものと無いものが 1 つずつ入っていることを見る
    assert "bootstrap.sh" in scripts
    assert "scripts/apm-guard/apm" in scripts

    assert [path for path in scripts if not pattern.search(path)] == []
