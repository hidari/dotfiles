"""codex_hooks の仕様。

Codex の hook 設定 (home/.codex/hooks.json) は Claude の settings.json の hook を写したもので、
写しは黙って古びる (撤去した hook を呼び続ける、引数がずれる)。検査は純粋な関数なので、
dict と追跡下の hook の集合を直接渡す。読み方 (committed か working tree か) は呼び出し側の責務。
"""

from __future__ import annotations

from typing import Any

from config_guard.codex_hooks import check_codex_hooks

_GUARD = 'python3 "$HOME/.claude/hooks/guard.py"'
_REX_CODEX = "/bin/sh -c 'rex __internal session-start --agent codex 2>/dev/null || true'"


def _cfg(*commands: str) -> dict[str, Any]:
    return {
        "hooks": {
            "SessionStart": [{"hooks": [{"type": "command", "command": c}]} for c in commands]
        }
    }


_FILES = {"guard.py"}


def test_codex_commands_that_settings_also_wires_pass() -> None:
    assert check_codex_hooks(_cfg(_GUARD), _cfg(_GUARD), _FILES) == []


def test_codex_command_missing_from_settings_is_reported() -> None:
    # settings から撤去した hook を Codex 側だけが呼び続ける drift
    dead = 'python3 "$HOME/.claude/hooks/guard.py" --old-flag'
    findings = check_codex_hooks(_cfg(_GUARD, dead), _cfg(_GUARD), _FILES)
    assert [f.detail for f in findings] == [dead]
    assert "settings.json" in findings[0].message


def test_codex_only_command_in_the_allowlist_passes() -> None:
    assert check_codex_hooks(_cfg(_GUARD, _REX_CODEX), _cfg(_GUARD), _FILES) == []


def test_reference_to_a_missing_hook_is_reported_in_both_files() -> None:
    missing = 'python3 "$HOME/.claude/hooks/gone.py"'
    findings = check_codex_hooks(_cfg(missing), _cfg(missing), _FILES)
    assert sorted(f.source for f in findings) == [
        "home/.claude/settings.json",
        "home/.codex/hooks.json",
    ]
    assert all("gone.py" in f.detail for f in findings)


def test_reference_not_in_the_home_variable_form_is_reported() -> None:
    tilde = "python3 ~/.claude/hooks/guard.py"
    findings = check_codex_hooks(None, _cfg(tilde), _FILES)
    assert [f.detail for f in findings] == [tilde]
    assert "$HOME" in findings[0].message


def test_missing_codex_config_only_checks_settings() -> None:
    assert check_codex_hooks(None, _cfg(_GUARD), _FILES) == []
