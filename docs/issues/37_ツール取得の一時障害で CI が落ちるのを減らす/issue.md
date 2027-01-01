---
status: open
priority: medium
---

# ci: ツール取得の一時障害で CI が落ちるのを減らす

## 背景

2026-08-18 の 1 日で、CI が 3 回赤くなった。いずれもテストやコードの失敗ではなく、
外部からのツール取得が失敗したものである。

| job | 取得先 | 失敗 |
| --- | --- | --- |
| gitleaks (leak guard) | `github.com/bats-core/bats-core/archive/<sha>.tar.gz` | HTTP 503 |
| handoff-sentinel (python) | `raw.githubusercontent.com/astral-sh/versions/main/v1/uv.ndjson` | タイムアウト |
| all suites (bats) | `codeload.github.com/astral-sh/setup-uv/tar.gz/<sha>` | HTTP 429 (3 回リトライ後) |

3 件とも別のホスト、別の段階で起きており、同じ 1 つの障害ではない。共通するのは
「取得に失敗したらそのまま job が落ちる」という形だけである。3 件とも該当 job の
再実行で緑になったので、恒久的な問題ではなく一時障害への耐性の問題として扱う。

再実行で通るとはいえ実害がある。マージ直前に赤が出ると、原因がコードなのか
インフラなのかをログの失敗行まで読まないと判別できない。判別を誤れば、存在しない
バグを追うか、逆に本物の失敗を「どうせインフラ」と流すことになる。

## uv のバージョンが pin されていない

上の 2 件目は独立した問題を露出させた。`.github/actions/setup-uv/action.yml` は
`astral-sh/setup-uv` を SHA で pin しているが `version` を渡していない。そのため
setup-uv は uv 本体のバージョンを `uv.toml` / `pyproject.toml` から決めようとし、
リポジトリルートにどちらも無いため latest へフォールバックする。CI ログにこう出る。

```
Could not find file: .../uv.toml
Could not find file: .../pyproject.toml
Could not determine uv version from uv.toml or pyproject.toml. Falling back to latest.
Fetching manifest data from https://raw.githubusercontent.com/astral-sh/versions/main/v1/uv.ndjson ...
```

pin していないので、いつ走らせても同じ uv とは限らない。バージョンを固定すれば
マニフェスト取得そのものが消えるかどうかは setup-uv の実装次第なので、確かめてから
判断する。

この非対称は他のツールと比べると際立つ。bats はアーカイブの SHA まで固定し、
mise は exact pin で運用している。uv だけが action の pin だけで本体は latest である。

## 影響範囲

`setup-uv` composite action は `.github/workflows/test.yml` の、uv を使う全 job から呼ばれる
(2026-09-17 時点で 6 job)。この 1 つの取得が失敗すると、それらがまとめて落ちうる。
週次の `mise-update-check.yml` も同じ composite action を呼ぶので、失敗するとその週の更新通知が止まる。

## 受け箱から届いた実例 (2026-10-31の仕分け)

別のリポジトリの CI で、just の導入に使う setup-just が恒常的に落ちた報告。

- setup-just (中身は setup-crate) の「no release for just matching version specifier」を一過性と読んで再実行するのは効かなかった。org へ移した後から起きはじめ (移管前の25回の run では0件、移管後はほぼすべての run のどこかの job)、release も asset も存在していた。setup-crate は API の例外を握らず、一覧の応答から target 名を含む asset のある release を絞るだけなので、一覧の応答が違ったときにも同じエラーになる。原因の特定はしていない (実測)
- 導入を、固定の URL で落として sha256 を照合する自前のスクリプトへ置き換えると、setup-just の失敗が消え、取得物の差し替えも検出できるようになった。sha256 は API の asset の digest、落とした実物、release の SHA256SUMS の3つで突き合わせ、macOS のランナーは `sha256sum` を持たないことがあるので `shasum -a 256 --check --strict` を使った。置き換えた後の最初の run で Linux と macOS の全 job が通った (実測)

## 受け箱から届いた実例 (2026-11-10の仕分け)

2つのリポジトリから、GitHub の Release の配布物の取得が504を返し続けた報告が届いた。どちらも別のリポジトリのセッションの報告で、dotfiles では確かめていない。

- CI で道具の本体を GitHub releases から毎回 `curl --retry 3` で取得する形は、配信側の504が約100分続いた日に7つのジョブを検査が走らないまま落とした。既定の再試行の間隔 (1・2・4秒) では越えられない。回し直しが「pass」になっても、ログに道具が走った印 (checksum の OK、scanned の行) があるかまで見て判定した (実測)
- GitHub は混んでいると、匿名の `github.com/.../releases/download` に504を返し続けることがある (status ページは「匿名ユーザーの急増によるタイムアウト」)。トークンを付けると通る。curl の引数に載せず `-K -` で標準入力から header を渡せば ps に出ない。curl 7.58以降はリダイレクト先の別ホストへ Authorization を送らない (実測)
- 1つ目の報告者の提案: CI の道具の本体は、版と sha256 をキーにして actions/cache に持つ。PR のキャッシュはその PR の ref からしか読めないので、既定ブランチの push のジョブで保存する。sha256 の照合はキャッシュから戻したときも通す (推測)。タスクの「キャッシュで取得回数そのものを減らせるか検討する」に当たる

## setup-uv を v10.4.2 へ上げて変わった取得元と信頼の置き方 (2027-01-01)

PR #287 で `astral-sh/setup-uv` を v10.3.0 から v10.4.2 へ上げる際に、上流のソースと CI のログを読んで確かめた (実測)。

- マニフェストの取得元が変わった。v10.3.0 は `raw.githubusercontent.com` から取り、v10.4.2 は既定で Astral のミラー (`releases.astral.sh`) から取る (上流のリリースノートによれば v10.3.3 から)
- 接続の失敗は同じ URL へ間隔1秒と2秒で再試行し (試行は最大3回)、それが尽きたときと HTTP のエラー応答のとき (同じ URL へは再試行しない) は、GitHub 側の同じマニフェストへ1回切り替える。切り替え先も同じ回数だけ試す。背景の表の2件目 (uv.ndjson のタイムアウト) に当たる失敗には、取得元がもう1つ残る形になった。ただし再試行と切り替えが効くのは応答を受け取り始めるまでの失敗で、本文の読み取り中の失敗 (1回の取得には5秒のタイムアウトがある) は再試行も切り替えもされない
- 版を固定してもマニフェストの取得は消えない。版が決まった後も、アーカイブの URL を引くためにマニフェストを読む (`src/setup-uv.ts` の `getArtifact` の呼び出し)。省かれるのはランナーの tool-cache に当たったときだけである。「uv のバージョンが pin されていない」節が確かめると書いた点への答えにあたる
- uv 本体の検証に使うチェックサムは、入力で渡したもの、setup-uv に同梱のもの、マニフェストのもの、の順に選ばれる (`src/download/checksum/checksum.ts`)。v10.4.2 の同梱は 0.13.12 までなので、CI が latest として取っている 0.14.0 はマニフェストのチェックサムだけで検証されることになる (コードからの推論。どのチェックサムで検証したかを示す行は debug 出力で、CI のログには出ていない)
- 上の取得元の変化で、信頼の置き方が変わった。v10.4.2 は既定でマニフェストも uv 本体もミラーから来るので、ミラーだけを書き換えられると、同梱のチェックサムに無い版として任意のバイナリを CI で実行させられる。版を指定せず latest に任せている間は常に成り立つ
- v10.3.0 はマニフェストを GitHub、uv 本体をミラーと別のホストから取っていた。ミラーだけを書き換えられても、本体が GitHub 側のチェックサムと合わず実行されなかった
- CI が持つ権限は、`test.yml` が `contents: read`、`mise-update-check.yml` が `contents: read` と `issues: write` である。後者は `uv run` をする step の env に `github.token` がある
- ミラーも `astral-sh/versions` も Astral の名前の下にある (運営の実態までは確かめていない)。この変化は受け入れて PR #287 をマージし、固める作業は下のタスクへ切り出した (2027-01-01にユーザーが決定)

固め方は、上流の `docs/customization.md` が示す `version: latest-known` と `require-checksums: true` の併用を第一候補にする。

- 併用すると、版もチェックサムも setup-uv に同梱の表から決まり、マニフェストは URL を引くだけになる。uv の版は Dependabot による setup-uv の bump と一緒に上がる
- 併用すると uv が 0.14.0 から 0.13.12 へ下がる。`scripts/move-sessions/uv.lock` だけ `revision = 5` (他は `revision = 3`) で、下げた版が `uv sync --locked` で読めるかは未確認
- `require-checksums: true` だけを足すと、latest が同梱に無い版を指している間は uv を使う全 job が落ちる。0.14.0 を同梱した setup-uv はまだ出ていないので、今がその状態にあたる
- `download-from-astral-mirror: false` はマニフェストも本体も GitHub から直に取るのでミラーを通らないが、ミラーへの切り替えが持つ取得の冗長さを手放し、本 Issue の主題と逆を向く
- 固めた状態はテストで守れる見込みがある。composite の `with` に `require-checksums: true` と `version` の両方があることを `scripts/tests/ci-wiring.bats` へ足す形で、固める前にテストを先に書く

## タスク

- [ ] 3 件の失敗経路を切り分け、どこが自分で制御できるかを確かめる (自前の
      `scripts/ci/download-and-verify.sh` 経由か、action 内部か、ランナーによる
      action 自体のダウンロードか)
- [ ] 制御できる取得にリトライとバックオフを入れる
- [ ] uv のバージョンを pin し、ミラーだけの書き換えで任意のバイナリが CI で動く状態を塞ぐ。固め方は「setup-uv を v10.4.2 へ上げて変わった取得元と信頼の置き方」節の第一候補から試し、下がった版の uv で全 job の `uv sync` が通るかをローカルで確かめてから CI へ出す
- [ ] ランナーが行う action 自体のダウンロード (429 の経路) に打てる手があるか調べる。
      無ければ「打てない」と結論して記録する
- [ ] キャッシュで取得回数そのものを減らせるか検討する

## 関連

- Issue 5 (closed): CI のツール取得の curl-verify-extract を共通 composite action へ括り出す。
  - 取得手順の重複を `scripts/ci/download-and-verify.sh` へ寄せた Issue。本 Issue は
    その取得が失敗したときの振る舞いを扱う
- PR #115 と PR #116 の CI で観測 (どちらも該当 job の再実行で緑)
- ISSUE-50: GitHub Repository Rulesets を導入する。必須ステータスチェックを入れると、この
  Issue が扱う一時障害がそのままマージのブロックになる。あちらは本 Issue を先行に置いている
- ISSUE-98: Python 系の job の形を見直す。job を減らすと setup-uv の取得回数も減る
