"""cli.scan と cli.main の統合テスト。実 git リポジトリで検証する。"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from config_guard import herdr_app_keys
from config_guard.budget_ratchet import BUDGET_MODULE_PATH
from config_guard.cli import main, scan
from config_guard.herdr_app_keys import KEYS_PATH
from config_guard.instruction_budget import (
    ALWAYS_LOADED_BUDGET_BYTES,
    CLAUDE_MD_PATH,
)
from config_guard.tool_provisioning import BREWFILE_PATH, PRECOMMIT_CONFIG_PATH
from tests.conftest import (
    APM_GUARD_HOOK_COMMAND,
    GUARD_HEALTH_HOOK_COMMAND,
    PRIVATE_OPS_HOOK_COMMAND,
    hook_group,
    init_repo,
    pretooluse,
    run_git,
    session_start,
    write_fake_binary,
    write_file,
)

GOOD_SETTINGS = {
    "permissions": {"allow": ["Bash(cat:*)"], "deny": ["NotebookRead"], "ask": []},
    "enabledPlugins": {"feature-dev@claude-plugins-official": True},
    # 必須フックの配線。欠けていると他の検査の統合テストにも findings が混ざる。
    # SessionStart の matcher は開始理由を見るので "*" を明示する
    "hooks": {
        **pretooluse(hook_group(APM_GUARD_HOOK_COMMAND)),
        **session_start(
            hook_group(GUARD_HEALTH_HOOK_COMMAND, PRIVATE_OPS_HOOK_COMMAND, matcher="*")
        ),
    },
    # nested traversal の除外。フックの配線と同じ理由でここへ置く
    "claudeMdExcludes": ["**/home/.claude/CLAUDE.md"],
}

GOOD_SKILL = """\
---
name: good
allowed-tools:
  - Read
  - Bash(git *)
---
本文
"""

BAD_SKILL = """\
---
name: bad
allowed-tools:
  - Git
  - mcp__chrome-devtools__navigate_page
---
本文
"""


def _make_repo(
    tmp_path: Path, skill_name: str, skill_body: str, settings: dict[str, object]
) -> Path:
    repo = tmp_path
    init_repo(repo)
    write_file(repo, "home/.claude/settings.json", json.dumps(settings))
    write_file(repo, f"home/.claude/skills/{skill_name}/SKILL.md", skill_body)
    # GOOD_SETTINGS が配線する hook の本体。参照先の実在を codex_hooks が見るので置く。
    # shebang と実行ビットを持たせないのは、hook_wiring の孤児検出と mode 検査の母集団に入れないため
    for name in ("apm-install-guard.py", "guard-health.py"):
        write_file(repo, f"home/.claude/hooks/{name}", "")
    run_git(repo, "add", "-A")
    run_git(repo, "commit", "-q", "-m", "init")
    return repo


def test_clean_repo_has_no_findings(tmp_path: Path) -> None:
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    assert scan(str(repo)) == []


def test_bad_skill_is_detected(tmp_path: Path) -> None:
    repo = _make_repo(tmp_path, "bad", BAD_SKILL, GOOD_SETTINGS)
    findings = scan(str(repo))
    details = {f.detail for f in findings}
    assert "Git" in details
    assert "mcp__chrome-devtools__navigate_page" in details


def test_bad_settings_is_detected(tmp_path: Path) -> None:
    bad_settings = {**GOOD_SETTINGS, "enabledMcpjsonServers": ["x"]}
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, bad_settings)
    findings = scan(str(repo))
    assert any(f.detail == "enabledMcpjsonServers" for f in findings)


def test_codex_hooks_drift_is_detected(tmp_path: Path) -> None:
    # Codex の hook 設定の検査が scan に配線されていること。settings.json に無いコマンド
    # (撤去した hook を Codex 側だけが呼び続ける形) を committed scope で検出する
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    dead = 'python3 "$HOME/.claude/hooks/guard-health.py" --removed'
    codex = {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": dead}]}]}}
    write_file(repo, "home/.codex/hooks.json", json.dumps(codex))
    run_git(repo, "add", "-A")

    findings = scan(str(repo))

    assert [(f.source, f.detail) for f in findings] == [("home/.codex/hooks.json", dead)]


def test_bad_herdr_app_keys_is_detected(tmp_path: Path) -> None:
    # herdr-app の keys.json の静的な検査が scan に配線されていること (キーの重複)
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(repo, KEYS_PATH, '{"global": {"cmd-u": "tab.next", "cmd-u": "tab.prev"}}')

    findings = scan(str(repo))

    assert [f.detail for f in findings if f.source == KEYS_PATH] == ["global.cmd-u"]


def test_herdr_app_inventory_is_wired(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # herdr-app の一覧に照らす検査が scan に配線されていること。一覧を差し込む引数は既定で
    # 何も起動しないので、配線を忘れると単体テストは緑のまま herdr-app が一度も呼ばれない
    (tmp_path / "repo").mkdir()
    repo = _make_repo(tmp_path / "repo", "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(repo, KEYS_PATH, '{"global": {"cmd-u": "tab.next"}}')
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    write_fake_binary(bin_dir, "herdr-app", """printf '[{"name":"tab.prev"}]'""")
    monkeypatch.setattr(herdr_app_keys, "_SUBPROCESS_TIMEOUT_SECONDS", 120)
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")
    monkeypatch.setenv("HERDR_APP_HOME", str(tmp_path / "app-home"))

    findings = scan(str(repo))

    assert [f.detail for f in findings if f.source == KEYS_PATH] == ["global.cmd-u = tab.next"]


def test_hidden_index_flag_is_detected(tmp_path: Path) -> None:
    # index bit 検査が scan に配線されていること。実装だけ足して配線を忘れると
    # 単体テストは緑のまま検査が一度も走らない
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    run_git(repo, "update-index", "--skip-worktree", "home/.claude/settings.json")

    findings = scan(str(repo))

    assert [(f.source, f.detail) for f in findings] == [("home/.claude/settings.json", "S")]


def test_apm_pin_mismatch_is_detected(tmp_path: Path) -> None:
    # apm pin 検査が scan に配線されていること。実装だけ足して配線を忘れると
    # 単体テストは緑のまま検査が一度も走らない
    # ref は 40 桁の SHA にする。短縮形だと手前の SHA 検査に捕まり、
    # 群の一致検査へ届かないまま別の理由で赤くなる
    a = "a" * 40
    b = "b" * 40
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(
        repo,
        "home/apm.yml",
        f"name: t\ndependencies:\n  apm:\n  - owner/repo/a#{a}\n  - owner/repo/b#{b}\n",
    )

    findings = scan(str(repo))

    assert any(f.detail == f"owner/repo: {a} (1), {b} (1)" for f in findings)


def test_broken_markdown_link_is_detected(tmp_path: Path) -> None:
    # リンク検査が scan に配線されていること
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(repo, "docs/a/index.md", "[先](../b/missing.md)\n")
    run_git(repo, "add", "-A")

    findings = scan(str(repo))

    assert any(f.detail == "../b/missing.md" for f in findings)


def test_instruction_budget_is_detected(tmp_path: Path) -> None:
    # 予算検査が scan に配線されていること。実装だけ足して配線を忘れると
    # 常時ロード層が無言で膨らみ続け、検査を足した意味が消える
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(repo, CLAUDE_MD_PATH, "x" * (ALWAYS_LOADED_BUDGET_BYTES + 1))

    findings = scan(str(repo))

    assert any(f.source == CLAUDE_MD_PATH for f in findings)


def test_budget_ratchet_is_detected(tmp_path: Path) -> None:
    # ラチェットが scan に配線されていること。配線を忘れると予算定数が
    # 無音で上がり続け、上限が上限でなくなる状態へ戻る。
    # この repo には origin/main が無いので「baseline を取得できない」で赤くなる
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(repo, BUDGET_MODULE_PATH, "ALWAYS_LOADED_BUDGET_BYTES = 1\n")

    findings = scan(str(repo))

    assert any(f.source == BUDGET_MODULE_PATH for f in findings)


def test_broken_instruction_ref_is_detected(tmp_path: Path) -> None:
    # 参照検査が scan に配線されていること。配線を忘れると、指示ファイルの改名で
    # 参照が切れても誰も赤くならない状態 (探すと 0 件の沈黙) へ戻る
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(repo, CLAUDE_MD_PATH, "詳細は `~/.claude/references/gone.md` が持つ\n")

    findings = scan(str(repo))

    assert any(f.detail == "~/.claude/references/gone.md" for f in findings)


def test_unreached_reference_is_detected(tmp_path: Path) -> None:
    # 到達の検査が scan に配線されていること。参照検査は存在しない名指しを報告できないので、
    # 配線を忘れると名指しの無い references を誰も報告しない
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(repo, "home/.claude/references/orphan.md", "# orphan\n")

    findings = scan(str(repo))

    assert [(f.source, f.detail) for f in findings] == [
        ("home/.claude/references/orphan.md", "orphan.md")
    ]


def test_term_without_reachable_definition_is_detected(tmp_path: Path) -> None:
    # 語の検査が scan に配線されていること。配線を忘れると、移設で語だけが常時層に
    # 残っても誰も赤くならない状態へ戻る (実装とテストは緑のまま通る)
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    term = "架空の造語ゼペット"
    write_file(
        repo,
        "home/.claude/rules/testing-practices.md",
        f'---\npaths: ["**/*.x"]\ndefines: ["{term}"]\n---\n\n# rule\n',
    )
    write_file(repo, CLAUDE_MD_PATH, f"{term} を使うこと\n")

    findings = scan(str(repo))

    assert any(f.detail == term for f in findings)


def test_unresolvable_related_ref_is_detected(tmp_path: Path) -> None:
    # 関連の識別子検査が scan に配線されていること。リンクを外すと markdown_links の
    # 検査は届かなくなるので、配線を忘れると参照を見る検査が 1 つも無い状態へ戻る
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(repo, "docs/issues/1_a/issue.md", "# a\n\n## 関連\n\n- Issue 99\n")
    run_git(repo, "add", "-A")

    findings = scan(str(repo))

    assert any(f.detail == "Issue 99" for f in findings)


def test_docs_outside_the_conventional_subdirectories_is_detected(tmp_path: Path) -> None:
    # docs/ の置き場の検査が scan に配線されていること
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(repo, "docs/notes/a.md", "x\n")
    run_git(repo, "add", "-A")

    findings = scan(str(repo))

    assert [(f.source, f.detail) for f in findings] == [("docs/notes/a.md", "notes")]


def test_unprovisioned_tool_is_detected(tmp_path: Path) -> None:
    # 供給の検査が scan に配線されていること。配線を忘れると、要求されるコマンドが
    # どの実体化経路からも外れても誰も赤くならない状態へ戻る。手元には実体が残るので
    # 壊れるのは新しいマシンの再現性だけで、既存のどの検査もエラーを返さない
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(
        repo,
        PRECOMMIT_CONFIG_PATH,
        "repos:\n"
        "  - repo: local\n"
        "    hooks:\n"
        "      - id: orphan\n"
        "        name: orphan\n"
        "        language: system\n"
        "        entry: orphan-tool check\n",
    )
    # 供給側の宣言が 1 つも無いと検査自体が対象外で沈黙する。要求だけを孤児にする
    write_file(repo, BREWFILE_PATH, 'brew "bats-core"\nbrew "pre-commit"\n')

    findings = scan(str(repo))

    assert any(f.detail == "orphan-tool" for f in findings)


def test_scan_は孤児検出を含む(tmp_path: Path) -> None:
    """cli への取り付けを外すと本体スキャンから孤児検出が消える。単体テストは通り続ける。"""
    root = tmp_path / "repo"
    root.mkdir()
    init_repo(root)
    write_file(root, "home/.claude/settings.json", "{}")
    path = write_file(root, "home/.claude/hooks/orphan.py", "#!/usr/bin/env python3\n")
    path.chmod(0o755)
    run_git(root, "add", "-A")
    run_git(root, "commit", "-qm", "init")

    findings = scan(str(root))
    assert any("orphan.py" in f.detail for f in findings)


def test_scan_は配線済みフックを孤児と誤検出しない(tmp_path: Path) -> None:
    """孤児検出は「出る」側だけでなく「配線済みなら出ない」側も見る。

    cli への取り付けが settings を渡し忘れて空 dict 相当になると、配線済みの
    フックまで孤児として報告される。上のテストは孤児が出る側しか見ておらず、
    この誤検出は捕まえられない。
    """
    settings = {
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "Bash",
                    "hooks": [
                        {"type": "command", "command": 'python3 "$HOME/.claude/hooks/wired.py"'}
                    ],
                }
            ]
        }
    }
    root = tmp_path / "repo"
    root.mkdir()
    init_repo(root)
    write_file(root, "home/.claude/settings.json", json.dumps(settings))
    path = write_file(root, "home/.claude/hooks/wired.py", "#!/usr/bin/env python3\n")
    path.chmod(0o755)
    run_git(root, "add", "-A")
    run_git(root, "commit", "-qm", "init")

    findings = scan(str(root))
    assert not any("wired.py" in f.detail for f in findings)


def test_hook_mode_shebang_mismatch_is_detected(tmp_path: Path) -> None:
    # shebang/実行ビット対応検査が scan に配線されていること。配線を忘れると、実行ビットを
    # 落として孤児検出の母集団から静かに外れたフックを誰も検出できない
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    path = write_file(repo, "home/.claude/hooks/guard-health.py", "#!/usr/bin/env python3\n")
    path.chmod(0o644)
    run_git(repo, "add", "-A")

    findings = scan(str(repo))

    assert any("shebang があるのに実行ビットがありません" in f.message for f in findings)


def test_main_prints_the_budget_summary(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # 問題が無いときも出す。移設の効果は「赤くならなかった」では見えない
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)

    assert main([str(repo)]) == 0
    assert "常時" in capsys.readouterr().out


def test_main_prints_the_related_refs_summary(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # 走査した節と抽出した識別子の数を出す。0 件で緑になる経路と、そもそも見ていないから
    # 0 件の経路は、どちらも「問題は検出されませんでした」で区別が付かない
    repo = _make_repo(tmp_path, "good", GOOD_SKILL, GOOD_SETTINGS)
    write_file(repo, "docs/issues/1_a/issue.md", "# a\n\n## 関連\n\n- Issue 1\n")
    run_git(repo, "add", "-A")

    main([str(repo)])

    assert "識別子 1 件" in capsys.readouterr().out


def test_main_prints_each_finding_and_returns_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # 問題は1件ずつ出して件数で締め、非0で終わる。pre-commit と CI はこの終了コードで止まる。
    # 期待行を scan の結果から組むのは、理由の文面の canonical が tool_refs 側にあるため
    repo = _make_repo(tmp_path, "bad", BAD_SKILL, GOOD_SETTINGS)
    findings = scan(str(repo))
    assert [f.detail for f in findings] == ["Git", "mcp__chrome-devtools__navigate_page"]

    rc = main([str(repo)])

    # 先頭の2行は問題の有無に関わらず出る要約行で、別のテストが見る
    assert capsys.readouterr().out.splitlines()[2:] == [
        *(f"config-guard: {f.source}: {f.message} [{f.detail}]" for f in findings),
        "config-guard: 2 件の問題を検出しました",
    ]
    assert rc == 1


def test_main_without_args_scans_the_cwd(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # 問題を持つ repo を cwd にする。clean な repo だと、cwd を見ていなくても
    # 同じ「問題なし」で終わりうるので、rc 1 で cwd を実際に走査したことを確かめる
    repo = _make_repo(tmp_path, "bad", BAD_SKILL, GOOD_SETTINGS)
    monkeypatch.chdir(repo)

    assert main([]) == 1
    from_cwd = capsys.readouterr().out
    assert main([str(repo)]) == 1
    assert capsys.readouterr().out == from_cwd


def test_main_refuses_a_subdirectory_of_the_repo(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # 問題を持つ repo の下で呼び、見ていない緑ではなく走査前の rc 2 で止まることを確かめる
    repo = _make_repo(tmp_path, "bad", BAD_SKILL, GOOD_SETTINGS)
    sub = repo / "scripts" / "config-guard"
    sub.mkdir(parents=True)
    monkeypatch.chdir(sub)

    assert main(["."]) == 2
    out, err = capsys.readouterr()
    assert out == ""
    # 渡されたパスは repo のパスを前置に含むので、ルートの名指しは別に確かめる
    assert str(sub.resolve()) in err
    assert f"ルートは {repo.resolve()}" in err


def test_main_refuses_a_directory_outside_any_repo(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # git の外では settings.json を index から読めず、ルートかどうかも決められない
    plain = tmp_path / "plain"
    plain.mkdir()

    assert main([str(plain)]) == 2
    out, err = capsys.readouterr()
    assert out == ""
    # rev-parse の失敗を見落とすと空の出力が cwd へ解決され、無関係なルートを名指しする
    assert f"{plain.resolve()} は git リポジトリではありません" in err


def test_console_script_scans_the_root_given_on_the_command_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # console script は main を引数なしで呼ぶので、本番 (pre-commit と CI) は必ず sys.argv を
    # 読む側を通る。上のテストはどれも argv を渡すのでこの側を壊しても緑のままになり、本番だけが
    # cwd を走査して「問題なし」の rc 0 で通る。cwd を clean な repo にして、引数の repo を
    # 走査したことを rc と出力で確かめる
    bad = tmp_path / "bad"
    clean = tmp_path / "clean"
    bad.mkdir()
    clean.mkdir()
    _make_repo(bad, "bad", BAD_SKILL, GOOD_SETTINGS)
    _make_repo(clean, "good", GOOD_SKILL, GOOD_SETTINGS)

    proc = subprocess.run(
        [str(Path(sys.executable).with_name("config-guard")), str(bad)],
        cwd=clean,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )

    assert main([str(bad)]) == 1
    assert proc.stdout == capsys.readouterr().out
    assert proc.returncode == 1
