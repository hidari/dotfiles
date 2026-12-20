"""Codex の hook 設定が Claude の hook 設定から drift していないかの検査。

home/.codex/hooks.json は settings.json の hook のうち Codex が受けるイベントを写したもので、
写しは黙って古びる (撤去した hook を呼び続ける、引数がずれる)。canonical は settings.json に
置き、Codex 側のコマンドはその部分集合であることを求める。Codex だけが持つコマンドは
理由つきで CODEX_ONLY に列挙する。

あわせて、両ファイルが参照する `.claude/hooks/<名前>` が追跡下に実在すること、参照の形が
`"$HOME/.claude/hooks/` に揃っていることを見る。形を 1 つに固定するのは、`~` や `${HOME}` の
形が混ざると実在の検査から黙って漏れるためである。

設定の読み方 (committed か working tree か) は呼び出し側が決め、ここには dict で渡す。
"""

from __future__ import annotations

import re
from typing import Any

from config_guard.models import Finding

SETTINGS_SOURCE = "home/.claude/settings.json"
CODEX_SOURCE = "home/.codex/hooks.json"

# Codex だけが持ってよいコマンド (部分一致)。各行に理由を書く。
CODEX_ONLY: dict[str, str] = {
    # rex は起動したエージェント名を引数で受ける (Claude 側は --agent claude)
    "rex __internal session-start --agent codex": "エージェント名の引数だけが違う",
}

_HOOK_REF = re.compile(r"\.claude/hooks/([^\"'\s]+)")
_HOME_FORM = '"$HOME/.claude/hooks/'


def _commands(config: dict[str, Any]) -> list[str]:
    """hooks 配下の command 文字列を平らに集める。イベントと matcher は問わない。"""
    hooks = config.get("hooks")
    if not isinstance(hooks, dict):
        return []
    found: list[str] = []
    for groups in hooks.values():
        if not isinstance(groups, list):
            continue
        for group in groups:
            entries = group.get("hooks") if isinstance(group, dict) else None
            if not isinstance(entries, list):
                continue
            found.extend(
                e["command"]
                for e in entries
                if isinstance(e, dict) and isinstance(e.get("command"), str)
            )
    return found


def _check_refs(source: str, commands: list[str], hook_files: set[str]) -> list[Finding]:
    findings: list[Finding] = []
    for command in commands:
        names = _HOOK_REF.findall(command)
        if not names:
            continue
        if command.count(".claude/hooks/") != command.count(_HOME_FORM):
            findings.append(
                Finding(
                    source,
                    command,
                    f"hook の参照は {_HOME_FORM}<名前> の形に揃える (他の形は実在の検査から漏れる)",
                )
            )
        for name in names:
            if name not in hook_files:
                findings.append(
                    Finding(
                        source,
                        f"{name} ({command})",
                        "参照している hook が home/.claude/hooks に無い",
                    )
                )
    return findings


def check_codex_hooks(
    codex: dict[str, Any] | None, settings: dict[str, Any], hook_files: set[str]
) -> list[Finding]:
    """Codex の hook が settings.json の部分集合か、hook の参照が実在し形が揃うかを検査する。

    codex が None (Codex の設定を追跡していない) のときは settings.json の参照だけを見る。
    hook_files は home/.claude/hooks 配下の追跡下のファイル名 (hooks からの相対パス)。
    """
    settings_commands = _commands(settings)
    findings = _check_refs(SETTINGS_SOURCE, settings_commands, hook_files)
    if codex is None:
        return findings

    codex_commands = _commands(codex)
    findings.extend(_check_refs(CODEX_SOURCE, codex_commands, hook_files))
    wired = set(settings_commands)
    for command in codex_commands:
        if command in wired or any(key in command for key in CODEX_ONLY):
            continue
        findings.append(
            Finding(
                CODEX_SOURCE,
                command,
                "settings.json に同じコマンドが無い。canonical は settings.json で、"
                "Codex だけのものは CODEX_ONLY に理由ごと足す",
            )
        )
    return findings
