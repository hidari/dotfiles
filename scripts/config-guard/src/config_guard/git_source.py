"""committed な settings.json を git の index（staged）経由で読む。

working tree のファイルは `~/.claude/settings.json` の symlink 実体、つまり live 設定
そのものである。Claude Code は起動中にこれを書き換えることがあるため、working file を
読むと「まだコミットされていない書き換え」まで検査対象になる。検査したいのはコミット
されようとしている内容なので、必ず git の index から読む（clean commit 後は index =
HEAD 内容、staged があればその内容）。
"""

from __future__ import annotations

import json
from typing import Any

from config_guard.git_run import run_git_checked

SETTINGS_PATH = "home/.claude/settings.json"


def read_committed_settings(repo_root: str) -> dict[str, Any]:
    """index（staged）の settings.json を取得して JSON として返す。

    index には commit 直後（未変更時）は HEAD と同一内容が入っているため、
    staged 優先・HEAD フォールバックの両方を index 一本で実現できる。
    working tree は決して読まない。index にない場合（削除含む）は :path の
    git show が失敗するため run_git_checked の RuntimeError になる。
    """
    try:
        content = run_git_checked(repo_root, "show", f":{SETTINGS_PATH}")
    except RuntimeError as exc:
        # run_git_checked のメッセージはサブコマンド名と exit code しか持たない。
        # どのファイルの取得に失敗したかは診断に要るのでパスを添えて送出し直す
        raise RuntimeError(f"git から {SETTINGS_PATH} を取得できませんでした") from exc
    parsed = json.loads(content)
    if not isinstance(parsed, dict):
        raise RuntimeError(f"{SETTINGS_PATH} の JSON ルートがオブジェクトではありません")
    return parsed


CODEX_HOOKS_PATH = "home/.codex/hooks.json"
HOOKS_DIR = "home/.claude/hooks"


def read_committed_codex_hooks(repo_root: str) -> dict[str, Any] | None:
    """index の Codex の hook 設定を返す。追跡していなければ None。

    settings.json と同じく working tree は読まない (~/.codex/hooks.json の symlink 実体なので)。
    """
    if not run_git_checked(repo_root, "ls-files", "--", CODEX_HOOKS_PATH).strip():
        return None
    parsed = json.loads(run_git_checked(repo_root, "show", f":{CODEX_HOOKS_PATH}"))
    if not isinstance(parsed, dict):
        raise RuntimeError(f"{CODEX_HOOKS_PATH} の JSON ルートがオブジェクトではありません")
    return parsed


def committed_hook_files(repo_root: str) -> set[str]:
    """index にある home/.claude/hooks 配下のファイルを hooks からの相対パスで返す。

    NUL 区切りで受けるのは、改行区切りだと非 ASCII のパスがクォートされて件数が静かに落ちるため。
    """
    stdout = run_git_checked(repo_root, "ls-files", "-z", "--", HOOKS_DIR)
    prefix = HOOKS_DIR + "/"
    return {p[len(prefix) :] for p in stdout.split("\0") if p.startswith(prefix)}
