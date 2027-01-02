---
status: closed
priority: medium
---

# fix: Brewfile の射程が散文どうしで食い違い実機とずれている

## 背景

Brewfile が何を宣言すべきかについて、リポジトリ内の散文が 2 通りのことを言っている。

- `bootstrap.sh` は Brewfile を「brew 依存の single source of truth」と書いている
- `config_guard.tool_provisioning` の docstring は検査の射程を「リポジトリの検査とテストを回す
  ために要るコマンドだけ」と明記し、個人の作業で使うコマンドは要求側に入らないと述べている

**この 2 つは矛盾しない。**前者は Brewfile の射程、後者は検査の射程で、対象が違う。「検査が
要求しない」は「Brewfile に載らなくてよい」を含意せず、SSOT の Brewfile をその部分集合だけ
検査する構成は成立する。

**食い違っているのは散文どうしではなく、`bootstrap.sh` の宣言と実態である。**下の実測のとおり
実機の brew 依存は Brewfile に全ては載っていない。single source of truth を名乗る側が実態から
外れているので、宣言を実態へ寄せるか、宣言の射程を狭めるかを決める必要がある。

## 実測 (2026-09-16 時点のスナップショット)

宣言 formula 34 / cask 6 に対し、実機は formula 59 (`brew leaves --installed-on-request`) /
cask 12。**宣言から漏れているのは formula 26 / cask 6。**

重いのは `bootstrap.sh` の `SYMLINK_PAIRS` が設定を配る 4 件が漏れていること。herdr / neovim /
ghostty / raycast はいずれも Brewfile に無いので、**fresh マシンでは「入っていないツールの設定
だけが置かれる」状態になる。**エラーにはならず、そのツールを使おうとして初めて気づく。

`google-cloud-sdk` は宣言済みの `gcloud-cli` と同じものを指す旧名の残骸に見えるが、確かめて
いない。

### 数え方 (着手時に数え直すときの規約)

件数は動くので、上の値はスナップショットとして扱うこと。数え直すときは次を守る。

**宣言側と実機側を同じ規約で正規化する。**Brewfile は `supabase/tap/supabase` のように tap 修飾で
書く行があり、`brew leaves` もフル修飾で返す。片側だけ最後のセグメントへ落とすと、**同じものが
「宣言漏れ」と「宣言にあるが実機に無い」の両方へ出る**偽の差分になる。

**この 2 つの誤りは別々に効く。**最初に数えたときは両方を同時に踏んで 32/8 になったが、原因の
寄与は次のように分かれる。正規化だけを直した人は 31/6 を得るので、どちらか一方の修正では
正しい値に着かない。

| 踏んだ誤り | 得られる値 |
| --- | --- |
| 正規化の片側適用のみ | 31 / 6 |
| 作業ブランチの古い Brewfile のみ | 27 / 8 |
| 両方 | 32 / 6 ではなく 32 / 8 |
| どちらも踏まない | 26 / 6 |

cask 側は tap 修飾を持つものが宣言にも実機にも 0 件なので、**6 から 8 への増分は 100% が古い
Brewfile を読んだことに由来する。**正規化の問題ではない。

**実機側は `brew leaves --installed-on-request` を使う。**`brew list` は依存として入ったものを
含むので、宣言すべきかどうかの判断材料にならない。

**作業ブランチの working tree を読まない。**別ブランチでマージ済みの変更が「宣言漏れ」として
出る。対象は `git show origin/main:home/.Brewfile` で取る。

## 決めること

- Brewfile の射程。全部を宣言する側へ寄せるか、検査とテストに要るものへ限る旨を `bootstrap.sh`
  の散文側で明記するか
- **射程を広げる場合、PUBLIC へ出せない名前をどう扱うか。**未宣言のものには、追跡下に 1 度も
  現れていない名前が複数含まれる。全部を宣言する分岐を採ると、それらを PUBLIC な追跡下ファイルへ
  書き出すことになり、このリポジトリの規範と正面からぶつかる。除外するなら除外の基準が要り、
  基準自体も追跡下に置くと同じ問題を持つ
- **`brew leaves` は明示導入したものでも、他の formula の依存になった時点で消える。**実測では
  `deno` が「宣言にあるのに実機に無い」側へ落ちた (実際には導入済み)。つまり 26 という値は
  構造的に**下限**で、断定形で書くと過小評価へ外れる
- 設定を配っている 4 件 (herdr / neovim / ghostty / raycast) の扱い。射程をどちらに決めても、
  「設定は配るが本体は入らない」状態を残すかどうかは別に決める必要がある
- 射程を決めた後、どちらの散文を直すか。両方に書くと同じ制約が 2 箇所へ散る

## タスク

- [x] 件数を数え直す。上の値は 2026-09-16 のスナップショットで、数え方は「数え方」節が持つ
- [x] Brewfile の射程を決める
- [x] 設定を配る 4 件の扱いを決める
- [x] 決めた射程に合わせて散文か Brewfile を直す。canonical は 1 箇所に置き、もう片方は参照にする
- [x] `google-cloud-sdk` が `gcloud-cli` の旧名かを確かめ、残骸なら外す
- [x] Brewfile の構文と記法の壊れを検出する検査を、決めてある経路 (ISSUE-94 が持つ) へ実装して配線し、変異注入で確かめる (ISSUE-94 から)

## 裁定 (2026-10-02)

2026-10-02の棚卸しのあと、ユーザーが次のとおり決めた。

- Brewfile の射程: 「検査とテストに要るものだけ」を宣言する側に決め、`bootstrap.sh` の散文をそれに合わせる。全部を宣言すると、PUBLIC へ出せない名前を追跡下へ書くことになるため
- 設定を配る4件 (herdr / neovim / ghostty / raycast): 宣言に入れる。設定は配るのに本体が入らない状態は、新しいマシンで静かに壊れるため
- 数え方の規約に alias (`google-cloud-sdk` のような改名の symlink) の除外を足すか: 足さない。ユーザーのコメント: 問題は fail-open じゃなければ規約を増やすほどでもない気がする

裁定ではないが、棚卸しの委譲先が次を観測している (このセッションでは確かめていないので、タスクの箱は埋めていない。着手時に確かめること)。

- Caskroom の `google-cloud-sdk` は `gcloud-cli` への改名 alias の symlink で、Brewfile に `google-cloud-sdk` の行は無い。そうなら外すものは無い
- 件数は formula の漏れ26、cask の漏れ6のうち1件は alias の見かけで実際は5、宣言済みで leaf に出ないもの1

## 2026-10-30 の変化

ISSUE-139 で herdr (ターミナル版) と neovim を撤去した。裁定にある「設定を配る4件」のうち残るのは ghostty と raycast で、新しく herdr-app (GUI 版) の keys.json と自作の mod を配るようになった。

herdr-app は `/Applications/Herdr.app` で、Homebrew の cask に無い (`brew info --cask herdr` は unavailable を返した)。「設定を配るなら本体も宣言に入れる」という裁定を、Brewfile で入れられない本体にどう当てはめるかは決まっていない。ISSUE-139 から移した未決事項で、着手時に決めること。

## 2027-01-02 の着手と結果

ユーザーがこの日に決めたこと。

- 宣言の範囲の書き方: 2026-10-02の裁定の文面は「検査とテストに要るものだけ」だが、Brewfile には検査と関係のないもの (メディア処理やフォントなど) が前から載っている。文面どおりに絞らず、実態どおりに書く。Brewfile の中身は減らさない
- 行の検査: 同じ PR で実装する
- herdr-app: 本体も含めて使っていないので、本体の扱いを決める代わりに、配っていた設定を外す

やったこと。

- `home/.Brewfile` に `ghostty` と `raycast` と `codex` を cask として宣言した。`codex` は PR 作成前のレビューで見つかった分で、`SYMLINK_PAIRS` が `.codex/` の設定を配っているのに本体がどこにも無かった (Claude Code は `install_claude_code` が入れるので対象外)。実機の `brew bundle list --cask` が3つを cask として読み、`brew bundle check` の未充足は足す前と同じ3件 (どれも版の遅れ) だった
- 宣言の範囲を `home/.Brewfile` の冒頭に書いた。canonical はそこで、`bootstrap.sh` は single source of truth の文を消して冒頭を参照する
- herdr-app の設定 (keys.json と mod 3つ)、`SYMLINK_PAIRS` の4行、config-guard の `herdr_app_keys` とそのテスト、`scripts/tests/herdr-app-mods.bats` を外した
- `config_guard.tool_provisioning` に `check_brewfile_lines` を足し、scan へ配線した。許す形は `BREW_ENTRY` をそのまま読み、`tap` と `go` の行だけ別の正規表現で許す

撤去で残るもの。`~/.config/herdr-app/` の中に、リポジトリを指す symlink が4本残る (`keys.json` と `mods/` の3つ。行き先は消えている)。`prune_stale_symlinks` はこのディレクトリを訪問しないので、bootstrap を回しても片付かない (Issue 33 が持つ盲点と同じ形)。マージのあとに手でリンクだけを外す。

数え直した値 (数え方は「数え方」節のとおり。`ghostty` と `raycast` を足す前の main の Brewfile に対して)。

- 未宣言の formula は24、cask は6。cask の6のうち3つは今回宣言した `ghostty` と `raycast` と `codex`、1つは下の alias で、残りは2
- 宣言にあるのに leaf に出ない formula は `container` と `deno`。どちらも `brew list --formula` には出るので導入済み
- `google-cloud-sdk` は Caskroom の中で `gcloud-cli` を指す symlink だった。Brewfile に `google-cloud-sdk` の行は無いので、外すものは無い

検査を変異注入で確かめた結果 (隔離した作業ツリーで、1つずつ入れて戻した)。

- 対象を壊す (Brewfile に `brew install mitmproxy` を足す): scan が rc 1 でその行を報告し、実リポジトリのテストが落ちた
- 機構を壊す (報告の手前で読み飛ばす): 報告を見るテスト4件と配線のテスト1件が落ちた
- 配線を外す (`cli.py` の呼び出しを消す): 配線のテスト1件が落ちた
- `tap` と `go` の許可を外す: 許す形のテストと実リポジトリのテストが落ちた

検査の範囲外に残るもの。

- formula と cask の取り違え、実在しない名前。行の形しか見ないため (ISSUE-94 の裁定で射程に入れないと決めてある)
- 行の後ろ側の壊れ。`BREW_ENTRY` は閉じ引用符までしか見ないので、`brew "jq" 余計な語` は通る
- 未 stage の間の窓。pre-commit は未 stage の変更を退避してから走るので、Brewfile の壊れを stage しない限り、ほかのファイルをコミットしても見えない。2026-09の壊れはこの形だった。見えるのは、Brewfile の変更を stage したコミット、CI の scan、`pre-commit run --all-files`、config-guard を直接回したとき (ISSUE-94 の裁定で SessionStart までは広げないと決めてある)
- `if` や `end` のような Ruby の制御構文、`mas` など列挙していない型は報告される。使うときは `tool_provisioning.py` の許す形へ足す

## 関連

- ISSUE-94: Brewfile を検査する層が無い件。この Issue へまとめた。検査の経路の決定を持つ
- Issue 32 (closed): symlink pair の列挙を張る側と数える側で共有する。`SYMLINK_PAIRS` が対象で、
  設定を配る側の一覧を持つ。解決済みの経緯として参照する
- ISSUE-69: apm ガードの到達が起動元シェルの鮮度に依存する。fresh マシンでの再現性という点で
  問題意識が重なる
- ISSUE-139: herdr と neovim を撤去し、herdr-app の設定を配り始めた。herdr-app の本体の扱いはそこからこの Issue へ移した
