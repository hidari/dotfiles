"""セッションが正しい前提の上に乗っているかを見る述語と、その登録簿。

PreToolUse のガード (apm-install-guard.py) のような検査層は、自分が機能していない状態を
自分では検出できない (検出できる箇所はあっても、射程が実態より狭い)。この層はそれを
セッション頭で測る。運用指示が読めているか、掴んでいるタスクリストが作業ディレクトリと
整合しているか、といった「検査層ではないがセッションの前提にあたるもの」も述語に含む。
判定は対象が検査層かどうかではなく、壊れていても実行が続いてしまうかどうかで行う。

述語をここへ集めるのは、同じ判定を 2 箇所へ書くと片方だけ直したときに沈黙して食い違う
ためである。それはこの層が扱っている欠陥そのものなので、canonical を 1 つにする。

print と sys.exit は持たない。副作用を持ち込むとこの層だけを直接テストできなくなる。
hook_git を通して子プロセスを起動するので純関数ではない。

shim の解決そのものは guard_resolve.py (leaf) が持つ。あちらは PreToolUse (強制層) が
ホットパスで import するため軽量に保つ必要があり、こちらは SessionStart (セッションに 1 回)
からしか呼ばれないので、subprocess を起動する hook_git や dataclasses を import してよい。

フックからは sys.path[0] (スクリプトのディレクトリ) 経由で解決される。
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import time
import tomllib
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

import guard_resolve
import hook_git

# SessionStart コマンドが private-ops の下から読む運用指示のファイル名
_PRIVATE_OPS_FILE = "PRIVATE_CLAUDE.md"


@dataclass(frozen=True)
class ProbeResult:
    """プローブ 1 件の結果。detail は沈黙しているときだけ意味を持つ。

    名前を持たないのは、登録簿が名前と関数の組で持つためである。プローブの呼び出し自体が
    例外で落ちたときにも名前が要るので、結果側ではなく登録簿側が名前を持つ。
    """

    healthy: bool
    detail: str = ""


def probe_apm() -> ProbeResult:
    """apm ガードの shim が実際に横取りする位置にあるか。

    フックが見る PATH を測っている。フックは Claude Code のプロセスから起動されるので、
    対話シェルの PATH に載っていても Claude Code の PATH に載っていなければ守っていない。

    Claude Code は PATH を自分で作らず、起動元のシェルから継承する。shim を PATH へ足す行が
    入るより前から生きているシェルから起動すると載らず、Claude Code だけを起動し直しても
    継承元が同じなので直らない (2026-08-31 に ps で祖先を辿って実測)。

    手当ての文面と、原因 2 通りのどちらを選ぶかは guard_resolve が持つ。強制層の deny も同じ
    ものを使う。
    """
    shim = guard_resolve.apm_shim_path()
    if guard_resolve.resolves_to("apm", shim):
        return ProbeResult(healthy=True)
    return ProbeResult(
        healthy=False,
        detail=(
            f"PATH 上の apm が {shim} へ解決されないため、apm ガードは"
            "横取りしていない。フックが自力で捕まえる形 (素の apm / 絶対パス / PATH の一時"
            "差し替え) は deny されるが、包み込みや変数間接や xargs の形は無音で素通りする。"
            f"{guard_resolve.remedy(shim)}"
        ),
    )


def probe_gh_token_shim() -> ProbeResult:
    """gh が持ち主ごとのトークンを選ぶ shim を通るか。

    通らなければ gh は素の実体へ解決され、未ログインの認証エラーとして別の顔で表に出る。
    原因と手当ては probe_apm と同じ (guard_resolve.remedy が選ぶ)。
    """
    shim = guard_resolve.gh_shim_path()
    if guard_resolve.resolves_to("gh", shim):
        return ProbeResult(healthy=True)
    return ProbeResult(
        healthy=False,
        detail=(
            f"PATH 上の gh が {shim} へ解決されないため、gh は持ち主ごとのトークンを通らず"
            "未ログインの認証エラーで落ちる。公開範囲の判定のように gh の結果で分岐する手順は、"
            "その失敗を判定の値と取り違えないこと。"
            f"{guard_resolve.remedy(shim)}"
        ),
    )


def _project_root() -> Path | None:
    """フックから見た作業ツリーの根。決められなければ None。

    git を呼ばず環境変数だけで決める。フックの cwd はリポ外のこともあり、そこで
    git を呼ぶと「リポではない」と「指示が無い」が同じ失敗の形をとる。
    """
    root = os.environ.get("CLAUDE_PROJECT_DIR")
    return Path(root) if root else None


def probe_private_ops() -> ProbeResult:
    """運用指示の実体へ到達できるか。

    .hidari/ の存在を opt-in マーカーとして使う。このディレクトリはユーザーが個人の
    メモを置く場所として全リポで運用しており、新しい状態を増やさずに「対象かどうか」を
    表せる。無いリポは対象外なので健全として通す。

    取り付け対象の一覧 (repos.txt) は読まない。一覧は外部ストレージにあり到達経路が
    この symlink なので、symlink が無いリポでは一覧そのものが読めない。読めない状態を
    沈黙として報告すると、対象外のリポで常に鳴ることになる。一覧との突き合わせは
    棚卸し側 (repo-wiring --check) が持つ。

    exists() は symlink を辿るので、切れたリンクは False になる。外部ストレージが
    未マウントで実体へ届かない状態もここで捕まる。ただし exists() だけでは通常
    ファイルも真になるため、symlink であることも併せて見る。取り付け側
    (repo-wiring の is_wired) が symlink を要求しているので、検出側だけが緩いと
    「取り付けは拒むが検出は沈黙する」非対称ができる。

    symlink が解決しても、指示のファイル自体が無いか読めなければ指示は載らない。読み込む
    SessionStart コマンドは .hidari の無いリポジトリで失敗しないよう cat の失敗を成功に
    畳んでいるので、この状態を告げられるのはここだけになる。
    """
    root = _project_root()
    if root is None:
        return ProbeResult(healthy=True)

    hidari = root / ".hidari"
    if not hidari.is_dir():
        return ProbeResult(healthy=True)

    link = hidari / "private-ops"
    if not (link.is_symlink() and link.exists()):
        return ProbeResult(
            healthy=False,
            detail=(
                f"{link} が解決しないため、このリポジトリの運用指示は読み込まれていない。"
                "外部ストレージが未マウントか、symlink が張られていない。"
                "repo-wiring を実行すると張り直せる。"
            ),
        )

    instructions = link / _PRIVATE_OPS_FILE
    if instructions.is_file() and os.access(instructions, os.R_OK):
        return ProbeResult(healthy=True)

    return ProbeResult(
        healthy=False,
        detail=(
            f"{instructions} が無いか読めないため、このリポジトリの運用指示は読み込まれていない。"
            "symlink の先の内容とパーミッションを確かめること。"
        ),
    )


def _session_directory() -> Path:
    """このセッションの作業ディレクトリ。決められなければフックの cwd に落とす。

    _project_root() と違って None を返さない。あちらは opt-in マーカーを探す側なので
    「対象かどうか分からない」を表す必要があるが、こちらは導出元が要るだけで、
    どのディレクトリで起動していても必ず 1 つ決まる。
    """
    return _project_root() or Path.cwd()


def derive_task_list_id(directory: str | Path) -> str:
    """作業ディレクトリからタスクリスト識別子を導出する。

    `.zshrc` の `_claude_task_list_id` と同じ規則で、git の作業ツリーならルートの名前、
    そうでなければ実体パスの名前になる。両者が同じ値を返すことは bats 側の対照テストが
    pin する。規則が 2 言語にまたがるので、片方を読んだだけでは食い違いに気づけない。

    先に実体パスへ寄せるのは、シェル側がフォールバックで `pwd -P` を使うためである。
    寄せないと、symlink 経由で入ったセッションを汚染として報告する。
    """
    return hook_git.repo_root(Path(directory).resolve()).name


def _main_worktree_name(directory: Path) -> str | None:
    """linked worktree が属する本体の作業ツリーの名前。決められなければ None。

    本体の解決規則は hook_git.main_checkout_root が持つ。

    導出そのものには使わない。シェル側は worktree の名前を返すので、こちらを導出値にすると
    同値でなくなる。ここで足すのは「本体の名前を名乗るセッションも正しい」という許容だけで、
    別プロジェクトの名前はどちらの正解にも当たらないため検出は緩まない。
    """
    root = hook_git.main_checkout_root(directory)
    return root.name if root else None


def probe_task_list_id() -> ProbeResult:
    """CLAUDE_CODE_TASK_LIST_ID が作業ディレクトリと整合しているか。

    daemon は起動を速くするため事前にウォームした worker を claim して割り当てるが、
    claim で差し替わらない環境変数は worker を spawn した時点の値のまま残る。この変数は
    差し替わらない側にあるので、別プロジェクトで起こされた daemon の worker を掴むと
    そちらの名前を着たまま起動する。

    汚染された値は空でも不正でもなく実在する別プロジェクトの名前なので、タスク管理の
    ツールを使うとそのプロジェクトの生きたバックログへ書き込む。失敗がもっともらしい成功
    として返る形なので、使うまで気づけない。

    未設定は対象外として通す。ランチャを通さない起動では設定されず、その場合は Claude Code
    の既定に任せている状態であって汚染ではない。

    前置での明示指定 (`CLAUDE_CODE_TASK_LIST_ID=<名前> claude`) はランチャの仕様として
    支持されており、その起動でも導出値と食い違う。汚染と明示をここで区別する手段は無い。
    ランチャが目印を export しても spare 経由で同じように継承されるためである。区別できない
    以上は両方の可能性を文面へ書き、判断を読み手へ渡す。
    """
    declared = os.environ.get("CLAUDE_CODE_TASK_LIST_ID")
    if not declared:
        return ProbeResult(healthy=True)

    directory = _session_directory()
    expected = derive_task_list_id(directory)
    if declared == expected:
        return ProbeResult(healthy=True)

    if declared == _main_worktree_name(directory):
        return ProbeResult(healthy=True)

    return ProbeResult(
        healthy=False,
        detail=(
            f"CLAUDE_CODE_TASK_LIST_ID={declared} は、作業ディレクトリから導出される "
            f"{expected} と食い違う。起動時に前置で明示した覚えが無いなら、別プロジェクトの"
            "タスクリストを掴んでいる。タスク管理のツールを使う前に Claude Code を"
            "起動し直すこと。"
        ),
    )


# 定期的に走る LaunchAgent (scripts/node-security-notifier) が書く判定結果の置き場。書き手の
# STATE_RELPATH と一致することはテストが両方を読み込んで突き合わせる。
NODE_SECURITY_STATE_RELPATH = Path(".local/state/node-security-notifier/security-releases.json")
_NODE_SECURITY_LABEL = "com.hidari.node-security-notifier"
_NODE_SECURITY_LOG = "~/.local/state/node-security-notifier/launchd.log"
_MISE_CONFIG_RELPATH = Path(".config/mise/config.toml")
# 取得の失敗が一時的なら鳴らさず、週末をまたいだら気づける幅
NODE_SECURITY_MAX_AGE = 3 * 86_400
_EXACT_VERSION = re.compile(r"\d+\.\d+\.\d+")


def _version_key(version: str) -> tuple[int, ...]:
    # 文字列のまま比べると 24.9.0 が 24.22.1 より新しく見える
    return tuple(int(part) for part in version.split("."))


def _node_pin(home: Path) -> str:
    """mise の global 設定から node の exact pin を読む。読めなければ ValueError。"""
    try:
        with (home / _MISE_CONFIG_RELPATH).open("rb") as f:
            config = tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ValueError(f"設定を読めない ({exc})") from exc
    tools = config.get("tools")
    pin = tools.get("node") if isinstance(tools, dict) else None
    if not isinstance(pin, str) or not _EXACT_VERSION.fullmatch(pin):
        raise ValueError(f"[tools] の node が <数>.<数>.<数> の exact pin ではない ({pin!r})")
    return pin


def _node_security_status(path: Path) -> tuple[int, list[str]]:
    """状態ファイルから (取得時刻, security の版の一覧) を読む。形が崩れていれば ValueError。"""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("最上位がオブジェクトではない")
    fetched_at = data.get("fetched_at")
    versions = data.get("security_versions")
    # bool は int の部分型なので先に外す
    if isinstance(fetched_at, bool) or not isinstance(fetched_at, int):
        raise ValueError("fetched_at が整数ではない")
    if not isinstance(versions, list) or not all(
        isinstance(v, str) and _EXACT_VERSION.fullmatch(v) for v in versions
    ):
        raise ValueError("security_versions が <数>.<数>.<数> の一覧ではない")
    return fetched_at, versions


def probe_node_security(now: float | None = None) -> ProbeResult:
    """mise の node の pin が、既知の security リリースより古くないか。

    判定の元は定期的に走る LaunchAgent が書く状態ファイルで、ここは通信しない。比較を書き手では
    なくここで行うのは、pin を上げた直後に古い判定が残って誤報にならないようにするため。
    作業の場の外へ出す通知は読まれないまま残るので、作業の場であるセッションの頭で告げる。
    """
    home = Path.home()
    try:
        pin = _node_pin(home)
    except ValueError as exc:
        return ProbeResult(
            healthy=False,
            detail=f"node の pin を読めないので security リリースと比べられない: {exc}",
        )

    state = home / NODE_SECURITY_STATE_RELPATH
    shown = f"~/{NODE_SECURITY_STATE_RELPATH}"
    try:
        fetched_at, versions = _node_security_status(state)
    except FileNotFoundError:
        return ProbeResult(
            healthy=False,
            detail=(
                f"node の security リリースを一度も判定していない ({shown} が無い)。"
                f"LaunchAgent ({_NODE_SECURITY_LABEL}) が未導入なら bootstrap.sh を実行し、"
                "導入済みなら "
                f"`launchctl kickstart gui/$(id -u)/{_NODE_SECURITY_LABEL}` で一度走らせる"
            ),
        )
    except (OSError, ValueError) as exc:
        return ProbeResult(
            healthy=False,
            detail=f"node の security リリースの判定結果 ({shown}) の形が崩れている: {exc}",
        )

    problems: list[str] = []
    age = (time.time() if now is None else now) - fetched_at
    if age > NODE_SECURITY_MAX_AGE:
        problems.append(
            "node の security リリースの判定が止まっている "
            f"(最後の取得から {int(age // 86_400)} 日)。"
            f"取得の失敗は {_NODE_SECURITY_LOG} に残っている"
        )
    pinned = _version_key(pin)
    newer = sorted(
        (v for v in versions if _version_key(v)[0] == pinned[0] and _version_key(v) > pinned),
        key=_version_key,
    )
    if newer:
        problems.append(
            f"node の pin {pin} より新しい security リリースがある: {', '.join(newer)}。"
            f"~/{_MISE_CONFIG_RELPATH} の pin を上げる"
        )
    if problems:
        return ProbeResult(healthy=False, detail="\n".join(problems))
    return ProbeResult(healthy=True)


# pre-commit が hook のリポジトリの展開先を記録する DB。表と列の名前は pre-commit が決める
_PRE_COMMIT_DB = "db.db"
# DB のロックが外れるのを待つ上限 (秒)。SQLite の既定の 5 秒はフックに許された時間の半分を使う
_PRE_COMMIT_BUSY_TIMEOUT = 1.0


def _pre_commit_store() -> Path:
    """pre-commit のキャッシュの置き場。pre-commit 自身 (store.py) と同じ順で決める。

    既定の置き場だけを見ると、環境変数で別の置き場を使っているセッションで、壊れていない
    置き場を見て健全と告げることになる。空文字列を未設定として扱うのも pre-commit に合わせた。
    """
    if override := os.environ.get("PRE_COMMIT_HOME"):
        return Path(override)
    return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "pre-commit"


def probe_pre_commit_cache() -> ProbeResult:
    """pre-commit の DB が指す展開先が、すべて実在するか。

    pre-commit は DB の行を信じて展開先のマニフェストを開くので、キャッシュの掃除が展開先だけを
    消して DB を残すと、InvalidManifestError でコミットが止まる。`pre-commit gc` も同じ欠落で
    落ちるので、pre-commit 自身では直らない。

    このキャッシュはマシンに 1 つで、どのリポジトリのどのエージェントのセッションからも同じ
    ものを見る。壊れていることを 1 つのセッションが知っても、直さなければ次のセッションが同じ
    場所で止まる。だからリポジトリを問わず測り、文面で迂回を止める。

    読み取り専用で開く。読み書きで開くと、下の is_file() の後に DB が消えたときに空の DB を
    作る。pre-commit は db.db が在れば表を作らないので、告げるだけの層が壊す側になる。
    """
    db = _pre_commit_store() / _PRE_COMMIT_DB
    if not db.is_file():
        return ProbeResult(healthy=True)

    # Path.as_uri() を使わないのは、urllib.request (と ssl など) の import を連れてくるため
    uri = f"file:{quote(str(db.resolve()))}?mode=ro"
    try:
        with closing(sqlite3.connect(uri, uri=True, timeout=_PRE_COMMIT_BUSY_TIMEOUT)) as conn:
            paths = [row[0] for row in conn.execute("SELECT path FROM repos")]
    except sqlite3.Error as exc:
        # 例外の文面は載せない。列が UTF-8 として読めないときは列の値を含むので、DB を書ける者が
        # 沈黙の文面を決められる。SQLite 由来でない例外は sqlite_errorname を持たない
        reason = getattr(exc, "sqlite_errorname", type(exc).__name__)
        if reason == "SQLITE_BUSY":
            # 排他ロックは pre-commit が使っている合図で、壊れている証拠ではない。沈黙にすると
            # 使用中の健全な DB を消すよう勧めることになるので、判定を次のセッションへ見送る
            return ProbeResult(healthy=True)
        problem = f"を読めない ({reason})。この状態では pre-commit が止まり、コミットできない。"
    else:
        missing = [path for path in paths if not (isinstance(path, str) and Path(path).is_dir())]
        if not missing:
            return ProbeResult(healthy=True)
        problem = (
            f"の {len(paths)} 行のうち {len(missing)} 行が、実体の無い展開先を指している。"
            "この状態では pre-commit が InvalidManifestError で止まり、コミットできない。"
        )

    # 直し方を DB ごとの削除にしているのは、行を選んで消す手順より壊れにくいため。pre-commit は
    # DB が無ければ作り直し、展開先は次の実行で取り直す
    return ProbeResult(
        healthy=False,
        detail=(
            f"pre-commit のキャッシュの DB ({db}) {problem}"
            f"{db} を消すと、次の実行で作り直されて展開先も取り直される"
            " (`pre-commit gc` は同じ欠落で落ち、`pre-commit clean` は退避したパッチまで消す)。"
            "PRE_COMMIT_HOME を一時ディレクトリへ向けて迂回しないこと。共有のキャッシュが壊れた"
            "まま残り、次のセッションが同じ場所で止まる。"
        ),
    )


# プローブの登録簿。名前を結果ではなくここが持つのは、プローブの呼び出し自体が例外で
# 落ちたときにも名前が要るためである。名前が無いと「検査できなかった」を報告できない。
PROBES: tuple[tuple[str, Callable[[], ProbeResult]], ...] = (
    ("apm", probe_apm),
    ("gh-token-shim", probe_gh_token_shim),
    ("private-ops", probe_private_ops),
    ("task-list-id", probe_task_list_id),
    ("node-security", probe_node_security),
    ("pre-commit-cache", probe_pre_commit_cache),
)
