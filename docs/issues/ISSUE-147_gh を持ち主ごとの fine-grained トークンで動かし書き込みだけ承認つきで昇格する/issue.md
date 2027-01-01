---
status: open
priority: medium
---

# feat: gh を持ち主ごとの fine-grained トークンで動かし書き込みだけ承認つきで昇格する

## 背景

別のリポジトリのセキュリティレビューで、開発機にある GitHub の認証情報の権限が広すぎ、1つ盗まれると人の承認なしに本番へ届く経路があると指摘された。入口として現実的なのは、手元で動く開発依存が悪性の版に入れ替わる場合。

2026-11-22 時点の開発機の状態(実測):

- gh は `gh auth login` で発行された OAuth のトークン(`gho_`)を keyring に持つ。スコープは `admin:org` / `admin:public_key` / `gist` / `repo` / `workflow`。同じユーザーのプロセスなら確認なしで push・タグの作成・ruleset や Environment の変更ができる
  - 2026-11-23の仕分けで、別のリポジトリから同じ型の再報告が届いた。`gh auth login` の OAuth のトークンは classic のスコープ (repo, workflow など) を持ち、持ち主の repo スコープで ruleset や Environment も変えられる。SSH の鍵だけを絞っても、タグの push の経路はこのトークンで残る (実測。ruleset を変えられることは推測)
- 開発機のリポジトリの持ち主は複数ある(個人アカウントと org)

SSH の側は同じ日に済ませた(マシンローカルの設定で、追跡下には無い)。鍵は 1Password の SSH agent が持ち、使うたびに承認を挟む。古い鍵はディスクと GitHub から外した。この Issue は残る gh の層を扱う。

### 決めたこと(2026-11-22、ユーザー)

- 普段使いのトークンは読み取り中心にする。push とタグは承認つきの SSH だけで行う
- トークンは持ち主ごとに fine-grained で持つ
- 普段使いに足す読み取りの権限: Administration / Environments / Secrets / Actions / Dependabot alerts の read。別のリポジトリの構成検査が、gh の既定のトークンでこれらを GET する。検査用のトークンは分けない
- 書き込みが要る操作(`pr merge`、`release create`、`api` の書き込みのメソッドなど)では、shim が自動で強いトークンへ切り替え、1Password の承認を挟む(案 B)
- 強いトークンも持ち主ごとの fine-grained にし、Administration を付けない。承認を通したあとでも、ruleset と Environment は変えられない
- 承認待ちでバックグラウンドの Claude の push が止まるのは受け入れる

### 実測で確かめたこと(2026-11-22)

- `op read` は呼ぶたびに 1Password の承認ダイアログが出る。Claude の Bash から別々のコマンドで呼んだ場合の実測。普段使いのトークンを 1Password に置くと、gh を呼ぶたびに承認が要る
- fine-grained で Administration: read を付けると、`GET repos/{owner}/{repo}/rulesets/{id}` が `bypass_actors` を返す
- Administration: none でも、同じ endpoint は 200 を返し、中身の入った `bypass_actors` を伏せずに返す。この endpoint に要る権限は `x-accepted-github-permissions: metadata=read` だった。読み手はリポジトリの admin
  - 2026-11-23の仕分けで、別のリポジトリから同じ型の再報告が届いた。GitHub の ruleset の API がトークンの権限不足のときに bypass_actors を伏せるかを、迂回できる相手を1件持つ ruleset を使い捨てのリポジトリに作って確かめた (実測)。fine-grained のトークンに要る権限は応答ヘッダ `x-accepted-github-permissions` を見れば推測せずに分かり、`rulesets/{id}` の GET は metadata=read だけで通って、Administration が無くても bypass_actors を伏せずに返した (実測)
- Administration: none だと `GET actions/permissions` は 403 になる(要るのは `administration=read`)。ruleset の作成と Environment の作成も 403 になる
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。GitHub の tag ruleset の対象を API (fine-grained PAT) で PUT して広げようとした (実測)。GitHub のリポジトリの role が admin でも、fine-grained PAT に Administration の書き込み権が無いと ruleset の PUT は403になる。GET の permissions.admin は role しか表さないので書き込みの可否の証拠にならない (実測)。仕分けたセッションの解釈: Administration の無いトークンで ruleset の書き込みが403になるのは、この項 (ruleset の作成の403) と、「配置して確かめたこと」節の「強いトークンには Administration が無い」で始まる項 (リポジトリの設定の PATCH の403) と同じ型。新しいのは、既存の ruleset の PUT も同じく止まることと、GET の permissions.admin を書き込みの可否の証拠に使えないこと。報告者が使ったトークンが dotfiles の shim のものかは報告に書かれておらず、確かめていない
- 応答ヘッダの `x-accepted-github-permissions` で、その endpoint に要る fine-grained の権限が分かる

### 配置の前の棚卸しで分かったこと(2026-11-23)

- Claude Code (2.1.330) は PR の状態を `gh api graphql --hostname <host> --cache <ttl> -F query=@-` で取る。本文は stdin で、中身は読み取りの query だけ。shim は `query=@-` を中身を読めない write とみなしていたので、取得のたびに承認を求めるところだった。本文を読んで判定し直すように直した
- spec の「git の HTTPS の経路はすでに塞がっている」は誤りだった。開発機の追跡外の git 設定に、`gh auth git-credential` を絶対パスで呼ぶ github.com の credential helper があった。shim を素通りして、OAuth のトークンを HTTPS の git へ渡していた。HTTPS の origin を持つリポジトリは1つだけ
- `gh auth token` と `gh auth status` を読む使い手は、logout すると shim があってもトークンを受け取れない。shim は `auth` をトークン無しで委譲するため。次のものが該当する
  - Claude Code の auto mode のリポジトリの公開範囲の判定と `/web-setup`
  - apm と Homebrew の GitHub API の呼び出し。匿名に落ちる
- 持ち主の1つは自分が管理していない org で、fine-grained のトークンを発行できなかった。その org では外部コラボレーターで、GitHub のドキュメントは外部コラボレーターとしてのリポジトリへの貢献を fine-grained のトークンの未対応に挙げている。org の設定画面では fine-grained のトークンが承認制で許可されていたので、org のメンバーにしてもらえば使える見込み。設定からその持ち主を外した。開発機にはその org のリポジトリが1つある
  - 2026-11-23: そのあと org のメンバーになって2本を発行し、設定の `owner=` へ戻した。確かめた結果はタスクの項にある
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-09)。fine-grained の PAT を承認制の org で使っているとき、承認済みのトークンに repository の権限 (Dependabot alerts と Secret scanning alerts の Read) を後から足すと、トークンは Pending に戻る。承認待ちの間も前に承認された権限は生きていて、既存の読み取り (PR と Actions の run) は通り、足した口だけが403のままだった。トークンの値は変わらず、保存先の更新は要らなかった。公式の docs (personal access tokens の管理と、org の承認のページ) はこの3点を書いていない (実測)。仕分けたセッションの解釈: この項と同じく fine-grained のトークンが承認制で許可された org での話。タスクの、自分が管理していない org の項の子は、発行の直後は読み取りのトークンでもリポジトリの GET が404で、org の承認を受けたと分かったあとは200になったと書いている。この報告は発行して承認を受けた後に権限を足したときの承認待ちの振る舞いで、この Issue にはまだ書かれていない。報告の org がこの項の org と同じか、報告のトークンが dotfiles の gh-token-shim のものかは報告に書かれておらず、確かめていない

### 決めたこと(2026-11-23、ユーザー)

- `query=@-` の誤判定は配置の前に shim で直す
- HTTPS の git の credential helper は消す。push は SSH だけにそろえる
- `gh auth token` の使い手が匿名に落ちるのは受け入れる。shim はトークンを `gh auth token` で配らない
- 1Password の強いトークンの項目名の形を、設定の `write_item=` で決められるようにする

### 配置して確かめたこと(2026-11-23)

- bootstrap.sh で配置し、新しいログインシェルの `command -v gh` が shim を指した
- 設定にある持ち主すべてで、shim 経由の読み取り(PR の一覧、rulesets の GET)が通った。応答ヘッダが fine-grained のトークンのもの(`github-authentication-token-expiration`)で、OAuth のトークンの `x-oauth-scopes` ではないことを、素の gh と並べて確かめた
- stdin で本文を渡す graphql の読み取りは、承認なしで通った
- 書き込みの承認ダイアログを拒否すると rc 1で止まり、普段使いのトークンで続行せず、対象は変わらなかった
- 承認を通した書き込みは成功した。一時的なブランチの ref を作って消せた。対照として、普段使いのトークンで同じ ref を作ると403になり、`x-accepted-github-permissions` は `contents=write` を求めた
- 強いトークンには Administration が無い。承認を通しても、リポジトリの設定の PATCH は403で止まり(`x-accepted-github-permissions` は `administration=write`)、対象は変わらなかった
- `gh auth logout` の後、素の gh は未ログインになり、shim の読み取りは通り続けた。GitHub の Authorized OAuth Apps から GitHub CLI の許可も取り消した
- logout の前に gh の使い手を棚卸しした。launchd のジョブ、hooks、statusline、Raycast のスクリプト、mise は gh もトークンも使っていなかった。影響があるのは上の棚卸しの `gh auth token` の使い手と、起動中のセッションだけだった
  - 起動中の Claude のセッションは shim の入る前の PATH を持つので、logout の後は gh が未ログインで落ちる。新しい zsh から起動し直すまで続く。起動し直さずに回すなら `zsh -i -c '<コマンド>'` で新しい対話の zsh を挟む
  - 2026-11-23の仕分けで、別のリポジトリのセッションから同じ型の報告が2件届いた。セッションの途中で gh の認証が PATH の先頭の shim に替わると、そのセッションは古い PATH のままなので素の gh が「未ログイン」で落ちる。セッションを起動し直すと /goal などの進行中の作業が切れるので、`zsh -i -c '<コマンド>'` で新しい対話の zsh から呼ぶと shim を通せた (実測)。もう1件も同じ形で、セッションの PATH が古くても shim を通せ、ユーザーが `!` で打つコマンドも同じ形で通った (実測)。仕分けたセッションの解釈: 上の起動中のセッションの項と同じ機構と手当てで、もう1件と同じまとめの apm のガードの側の報告は ISSUE-69 にある
  - 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-24)。shim の導入より前から動いていたセッションは PATH に shim が無いので、`zsh -i -c` で包む必要があった (前のセッションの実測の引き継ぎ)。PAT の承認の後に始めた新しいセッションでは、`command -v gh` が shim を指し、包まずに `gh pr view`・`gh run list` が通った (実測)。仕分けたセッションの解釈: 上の起動中のセッションの項と、この子の2026-11-23の報告と同じ機構と手当てで、README の「困ったとき」の表の1行目も同じ手当てを書いている
  - 2026-12-02: 「その日に起動したセッションでも shim が無い」という報告を切り分けた。動いていた claude のプロセスの起動時の環境を並べると、shim が無いのは親のシェル (端末のペインのログインシェル) が shim を PATH へ足す行の配置より前に起動したものだけで、配置の後に起動したシェルの下の claude はすべて shim を持っていた (実測)。効くのはセッションの起動時刻ではなく親のシェルの起動時刻で、長く開いたままのペインからは何度起動し直しても shim が載らない。この状態で公開範囲の判定 (gh の結果で漏洩検査の引数を付け外しする手順) が認証エラーで落ち、失敗を判定の値と取り違えた報告もあった。セッションの頭で告げるよう、guard-health の probe に gh-token-shim を足した
- 上の棚卸しの HTTPS の git の credential helper を、開発機の git 設定から消した。github.com 向けに残る helper はシステムの osxkeychain だけで、キーチェーンに github.com の資格情報は無い
  - 2026-11-23の仕分けで、別のリポジトリから確かめ方の報告が届いた。git の HTTPS の資格情報が残っていないことは、`git credential fill` に `GIT_TERMINAL_PROMPT=0` を付けて password 行の件数だけを数え、同じ helper に一時の項目を入れて1件取れる対照と並べると確かめられる (実測)
- 設定から外した org のリポジトリは、shim 経由だと読み取りも書き込みも通らない。止まり方は読み取りと書き込みで違う(持ち主の決め方は `scripts/gh-token-shim/gh` の手順 5 が持つ)
  - 読み取りは既定の持ち主のトークンで黙って送られ、private のリポジトリは「Could not resolve to a Repository」で落ちた(そのリポジトリで作業するセッションの実測)。spec は、設定に無い持ち主を他人の公開リポジトリとしてしか想定していなかった
    - 2026-11-23の仕分けで、別のリポジトリから同じ型の再報告が届いた。gh を持ち主ごとのトークンの shim に替えた後、設定に無い持ち主の org のリポジトリは、読み取りが既定の持ち主のトークンに落ちて「Could not resolve to a Repository」になる。権限の不足ではなく「リポジトリが無い」に見えるので、原因を取り違えやすい。shim の前から動いていたセッションは「not logged into any GitHub hosts」になる (実測)。仕分けたセッションの解釈: 後半の未ログインの件は、同じ節の起動中のセッションの項 (logout の前の棚卸しの子) と同じ型。同じ報告の品質ゲートの手順の側は ISSUE-132 にある
  - 書き込みは「設定に無い持ち主」と名指しして止まる
  - 2026-11-23: この org はのちに設定へ戻したので、今はこの止まり方をしない (タスクの項)。止まり方そのものは、設定に無いほかの持ち主にも当てはまる
- 設定にある持ち主の1つでは、`gh repo list <owner>` が fine-grained のトークンで0件を返した(OAuth では数件)。同じトークンで REST の `orgs/<owner>/repos` は OAuth と同じ数を返す。原因は切り分けていない
- 別のリポジトリの作業で、権限の表の抜けが2つ見つかった
  - private のリポジトリの check run の読み取り(`commits/<sha>/check-runs`)は `checks=read` を要求し、403になった。fine-grained のトークンには Checks の権限が無い(GitHub のドキュメントが Checks API を未対応に挙げており、トークンの Edit の画面にも出ない)。CI の結果は Actions の run の API で読む。public のリポジトリでは権限なしで読めるので、ここまでの確認では見えなかった
    - 2026-11-23の仕分けで、別のリポジトリから同じ型の再報告が届いた。shim の読み取りトークンでは `gh pr checks` が commit の status を読めずに失敗した (Checks の権限が無いとみられる)。CI の結果は `gh run list --branch <b> --workflow <w>` なら読めた (実測)。報告者の提案: 読み取りトークンに Checks の read を足すか、`gh pr checks` が使えないことを shim の説明に書く。PR の CI の待ちに使う手順が読み取りのトークンで落ちる (実測にもとづく提案)。仕分けたセッションの解釈: 親の項のとおり fine-grained のトークンには Checks の権限が無いので、提案の前半 (Checks の read を足す) は取れない。後半は scripts/gh-token-shim/README.md の「分かっている制限」が Checks API を呼べないことと `gh run list` / `gh run view` で読むことを既に書いている (`gh pr checks` の名指しは無い)
    - 2026-11-24の仕分けで、別のリポジトリから同じ型の再報告が届いた。gh を fine-grained のトークンの shim に切り替えた環境で、品質ゲートの読み取りの API を叩いた (実測)。fine-grained のトークンは Checks API に対応しておらず、private のリポジトリの check-runs と `gh pr checks` は読めない。報告者は、GitHub のドキュメントとトークンの編集画面で確認済みと集約先のセッションから連絡があった、と書いている (ドキュメントのみ)。報告者の提案: CI の確認の手順や skill は Actions の run の API (`gh run list --commit` / `gh run view`) で読む形にそろえる (ドキュメントのみ)。仕分けたセッションの解釈: 親の項と2026-11-23の子と同じ機構。同じ提案の後半 (ruleset の integration_id の値の読み方) は ISSUE-50 に置いた
    - 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-25)。fine-grained PAT 経由の gh では、ruleset の作成 (`POST /repos/.../rulesets`)・rule insights (`/rulesets/rule-suites`)・check run の一覧・PR の `statusCheckRollup`・招待の一覧が403だった。ruleset の一覧と詳細の GET は通る。ruleset は画面で作ってもらい GET で読み戻し、CI の結論は `gh run view --json jobs` で読んだ (実測)。仕分けたセッションの解釈: check run の一覧は親の項と同じ機構で、`statusCheckRollup` の403も2026-11-23の子 (`gh pr checks` が commit の status を読めない) と同じ面かもしれない (切り分けていない)。報告者が使ったトークンが dotfiles の shim のものかは報告に書かれていないが、shim のトークンなら、ruleset の作成の403は「実測で確かめたこと」節の Administration: none で ruleset の作成が403になる項と、強いトークンにも Administration を付けない決めごとのとおりの結果になる。rule insights と招待の一覧は、この Issue のほかの項には出てこない (`rule-suites`・`招待`・`invitation` で引いて、main (17d475f) では0件)
  - `gh pr ready`(GraphQL の `markPullRequestReadyForReview`)は、普段使いのトークンの Pull requests の write では Resource not accessible になり、強いトークンでは通った。どの権限が効いたかは確かめていない。普段使いの権限は増やさず、shim で `pr ready` を書き込みに分類した
    - 2026-11-24の仕分けで、別のリポジトリから同じ型の再報告が届いた。`gh pr ready` は Pull requests の write だけのトークンでは GraphQL で拒否された (実測)。報告者は、shim 側で承認つきの昇格へ回す直しは集約先で進行中と書いている。dotfiles で確かめたこと (2026-11-24): main の `scripts/gh-token-shim/lib.sh` の198行目で、`pr/ready` は既に書き込みに分類されている (PR #325)
    - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-10)。gh pr update-branch は、個人のトークンの権限が足りないと「permission to update head repository」で失敗する。手元で main を merge して push すれば代わりになる (実測)。仕分けたセッションの解釈: この項の `gh pr ready` と同じく、書き込みの動詞が権限の足りないトークンで通らなかった型。タスクの「普段使いのトークンで `gh pr` / `gh issue` / `gh label` の書き込みの動詞を一通り試し」で始まる項は、`pr update-branch` を同じ形の候補に (推測) の札つきで挙げている。報告の「個人のトークン」が dotfiles の gh-token-shim の普段使いの fine-grained トークンかは報告に書かれておらず、確かめていない
  - graphql の本文に持ち主を書いても shim は読まないので、cwd に origin が無いと既定の持ち主のトークンで送られる。`GH_REPO` で名指しすれば、その持ち主のトークンになる
- 依頼元のリポジトリの構成検査は、shim 経由の普段使いのトークンで21項目ずれ無し、終了0だった(依頼元のセッションの報告)
- 2026-11-23の仕分けで、別のリポジトリから届いた。対話シェルの設定ファイルで PATH の先頭に置く gh の shim (持ち主ごとの読み取りトークンと、書き込みだけ承認つきで昇格する仕組み) を、そのリポジトリのリリースの前段 (GitHub の設定を gh api で読む検査) と PR の作成で通した (実測)。shim を通した gh では、読み取りは fine-grained の読み取りトークンで、`gh pr create` は1Password の承認を経た強いトークンで通った。読み取りのトークンは `user/keys` を403で断り、最小権限として期待どおりだった (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。1Password の SSH agent だけで github.com へ push する構成で、ブランチとリリースのタグの push が承認を経て通った。GitHub に登録された認証鍵の指紋と手元の公開鍵の指紋の一致で、古い鍵が残っていないことを確かめられた (実測)
- 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-24)。持ち主ごとの fine-grained トークンを使う gh の shim で、外部コラボレーターとして参加している org のリポジトリを、PAT の承認の後に読み書きした (実測)。前のセッションの記録では `gh pr create` と、ユーザーが `!` で打った `gh pr merge --admin` も rc=0だった。トークンの権限は書き込みと admin のマージに足りている (前のセッションの実測の引き継ぎ。このセッションでは再現していない)。報告者は、shim の失敗の知らせを待っていた件について、書き込みまで通ったので知らせる失敗は無いと書いている (実測)。仕分けたセッションの解釈: この Issue の「配置の前の棚卸しで分かったこと」節の、自分が管理していない org の項と README の「分かっている制限」は、fine-grained のトークンは外部コラボレーターとしてのリポジトリには使えないと書き、その項の子 (2026-11-23) とタスクの「自分が管理していない org のメンバーにしてもらい…」の項は、設定から外した org ではメンバーになってから発行したと書いている。報告の「外部コラボレーターとして参加している」と食い違うが、同じ org かは書かれておらず、どちらが今の状態かは確かめていない。同じまとめの `gh pr merge --admin` が auto mode に止められた件は ISSUE-133 の「Claude Code の auto mode と権限」節に置いた
- 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-24)。別アカウント (write だけの試験用アカウント) で権限の境界を破ってみる手順を見直す中で、shim の穴が見つかった。shim は GH_CONFIG_DIR を見ず、維持者のトークンを GH_TOKEN に載せて本物の gh を起動する。空の GH_CONFIG_DIR で shim は維持者の login を返し、本物の gh は未ログインで止まった。shim の導入より前に書いた「GH_CONFIG_DIR を分けて別アカウントで操作する」手順は、そのまま打つと維持者 (admin) として書き込む (実測)。git の credential helper (`!gh auth git-credential`) も PATH の gh (= shim) を呼ぶので、clone の中で helper を差し替えるだけでは維持者のトークンで push しうる (コードの読み。push までは試していない)
  - 報告者の提案: shim の文書か README に「GH_CONFIG_DIR を分けても shim は持ち主のトークンを載せる」と1行足すと、別アカウントを使う手順を書くリポジトリが同じ穴を踏まずに済む (実測に基づく提案)。さらに根本の直しとして、GH_CONFIG_DIR が設定されていて既定の場所でないときは、shim が持ち主のトークンを載せずに止まる (fail closed) 形にすると、別アカウントのつもりの操作が黙って持ち主として走ることが無くなる。shim の「判定できないときは委譲しない」の原則とも合う (レビューの提案。shim 側では試していない)
  - dotfiles で確かめたこと (2026-11-26): main の `scripts/gh-token-shim/` の gh・lib.sh・README.md・config.example に GH_CONFIG_DIR の語は0件だった (対照として GH_TOKEN は gh の手順1に当たる)。lib.sh の180行目は `auth` をトークンの要らない操作に分類し、gh の手順1 (109行目) は GH_TOKEN か GITHUB_TOKEN があればそのまま本物へ渡す。読んだだけで動かしていないが、この作りなら、shim の外で直接起動した git の helper が呼ぶ `gh auth git-credential` には shim はトークンを載せず、shim がトークンを載せて起動した gh の子の git では、helper の gh が GH_TOKEN を受け継いで手順1を通る
  - 同じまとめの、別アカウントのラッパとコンテナで境界を確かめた件は ISSUE-133 の「セキュリティ」節に、git と gh の設定の階層の事実は ISSUE-134 の「GitHub の CLI とリポジトリの管理」節に置いた
- 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-25)。gh のトークン shim で、同じセッションの中で書き込み (PR 作成、ラベル) が通った後に、マージだけが「vault が無い」で止まった。shim は書き込み用のトークンを `op read` で読むとき、シェルの `OP_ACCOUNT` のアカウントを使う。そのときの値は、書き込み用のトークンの vault を持たない別のアカウントだった。コマンドに `OP_ACCOUNT=<トークンの vault があるアカウント>` を付けると通った。途中で値が替わった理由は切り分けていない (実測)
  - 報告者の提案: shim の `op read` に、書き込み用のトークンを置いたアカウントを明示する (`--account` か設定の値)。シェルの `OP_ACCOUNT` に依存させない。プロジェクトの env の hook が `OP_ACCOUNT` を別のアカウントへ向けるリポジトリでは、書き込みが止まる (実測。原文は根拠を「効かなかったこと」の3件目と書いているが、shim の件はその節の4件目にあたる)
  - dotfiles で確かめたこと (2026-11-26): main の `scripts/gh-token-shim/gh` の188行目 (手順7) は `op read -n "op://$GHTS_VAULT/..."` で、アカウントを渡す引数は無い。`config.example` のキーは vault・default_owner・owner・write_item で、アカウントのキーは無く、README にも `OP_ACCOUNT` の語は0件だった
- 2026-12-02の仕分けで、別のリポジトリから届いた (届いたのは2026-12-01)。gh-token-shim 経由では Actions の jobs API と environments API が404になった (実測)
  - 仕分けたセッションの解釈: この節の「別のリポジトリの作業で、権限の表の抜けが2つ見つかった」の項の子 (2026-11-26の仕分け) は、CI の結論を `gh run view --json jobs` で読めたと書いている。「決めたこと(2026-11-22、ユーザー)」節は、普段使いのトークンに Actions と Environments の read を足すと決めている。この報告の404はどちらとも食い違って見えるが、報告者がどの持ち主のリポジトリで、どの endpoint を、どのトークンで叩いたかは報告に書かれておらず、切り分けていない。この Issue に出てくる404の経路のうち、設定に無い持ち主の読み取りが既定の持ち主のトークンへ落ちる形 (この節の「設定から外した org のリポジトリは」で始まる項) と、org の承認を受ける前のトークンでリポジトリの GET が404だった形 (タスクの、自分が管理していない org の項の子) が当てはまる可能性はある (推測)。Set up job の Image: の行で読む手当ては ISSUE-134 の「GitHub Actions と Node の版」節の、ubuntu-latest の移行の告知の項の子に置いた
  - dotfiles で確かめたこと (2026-12-02、origin/main 9d5e5e2): `scripts/gh-token-shim/` を大文字小文字を区別せずに引くと、`jobs` は0件、`environment` は README の2行 (背景と、強いトークンに Administration を付けない説明)、`404` は gh の冒頭のコメント1行だった。docs/issues と home/.claude で `Image:` は ISSUE-134 の1行だけだった
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-02)。ハーネスの gh の shim で読めない項目 (repo の variables、environments) は、run の job のログ (runner の Image の行) と、environment を持つ job が拒まれずに進んだ事実で代わりに確かめられる (ドキュメントのみ。job のログは run の完了まで取れなかった)。報告者の提案: gh の shim で読めない API の代わりの読み方 (job のログの Image の行など) を、shim の制限の一覧の側に並べておく (推測)。仕分けたセッションの解釈: 親の項と同じ型の再報告で、親に無いのは、読めない項目に repo の variables が入っていることと、environment を持つ job が拒まれずに進んだことを代わりの確かめ方にする形。Image の行で読む手当ては ISSUE-134 の「GitHub Actions と Node の版」節の、ubuntu-latest の移行の告知の項の子と同じ形。提案の「shim の制限の一覧」は scripts/gh-token-shim/README.md の「分かっている制限」にあたると読んだ (推測)。報告の「ハーネスの gh の shim」が dotfiles の gh-token-shim かは報告に書かれておらず、確かめていない
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-10)。gh-token-shim 経由の gh で、リリース前の確認に要る GitHub の設定 (environment の branch policy、workflow run の artifact) を API で読んだ (実測)。gh-token-shim 経由の `gh api` で、パスの `:owner/:repo` プレースホルダが展開されず404を返した。権限不足の404と見分けが付かず、以前のセッションは「shim では environments が読めない」と記録していた。403の `gh variable list` / `gh variable get` は本物の権限不足 (実測)。gh-token-shim 経由でも、`gh api repos/<owner>/<repo>/environments` と `/environments/<name>/deployment-branch-policies` と `/actions/runs/<id>/artifacts` は、owner と repo を文字で書けば読めた (実測)
    - 報告者の提案: gh-token-shim で `:owner/:repo` (と `{owner}/{repo}`) のプレースホルダを展開するか、展開できないときに404ではなく分かるエラーを出す。少なくとも shim の README の制限の一覧に、404の原因がプレースホルダのことがあると書く。根拠は上の、プレースホルダが展開されず404になった件 (実測)
    - 報告者の提案: `:owner/:repo` を含む gh api のコマンドを手順に書いている skill (dev-workflow:in-repo-issue の `{owner}/{repo}` も含む) で、shim 環境での動作を確かめる。in-repo-issue の `{owner}/{repo}` の形はこのセッションでは試していない (推測)
    - 仕分けたセッションの解釈: 上の報告は、この節の2026-12-02の報告 (shim 経由で environments API が404) の原因の候補を名指ししたもので、その報告の子の解釈が「どの endpoint を、どのトークンで叩いたかは報告に書かれておらず、切り分けていない」とした点に答える形になっている。2026-12-02の報告の404もプレースホルダによるものか、jobs API の404が同じ原因かは、その報告にパスの書き方が無く、この報告も jobs API に触れていないので確かめていない (推測)。`gh variable list` / `gh variable get` の403については、「決めたこと(2026-11-22、ユーザー)」節の普段使いに足す読み取りの権限に Variables は入っておらず、上の2026-12-18の仕分けの子 (shim で読めない項目に repo の variables を挙げた報告)と同じ面かもしれない (推測)。提案の「shim の README の制限の一覧」は scripts/gh-token-shim/README.md の「分かっている制限」にあたると読んだ (推測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-07)。Dependabot の open の alert を、gh の API で理由つきで dismiss しようとした (実測)。fine-grained の token の gh では、Dependabot の alert の GET は通るが PATCH (dismiss) は403(Resource not accessible by personal access token)になった。dismiss はユーザーが権限のある gh で打つ前提で、スクリプトを用意して渡すのが早い (実測)。仕分けたセッションの解釈: 「決めたこと(2026-11-22、ユーザー)」節は、普段使いのトークンに足す権限を Dependabot alerts の read とし、`api` の書き込みのメソッドでは shim が強いトークンへ切り替えると決めている。報告の gh がこの shim なら、PATCH は強いトークンで送られたはずで、403は強いトークンに Dependabot alerts の write が無いことを示すのかもしれない (推測)。強いトークンに Dependabot alerts の権限があるかはこの Issue に書かれていない。報告の gh が dotfiles の gh-token-shim かは報告に書かれておらず、確かめていない

## タスク

- [x] 設計書(`ISSUE-147-spec.md`)を書いて承認を得る
- [x] 実装プランを書く
- [x] shim と配線を実装する(テストつき)
- [x] bootstrap.sh で配置し、新しいシェルで `command -v gh` が shim を指すことを確かめる
- [x] 持ち主ごとの普段使いのトークンと強いトークンを発行して置く(ユーザーの操作。自分が管理していない org を除く)
- [x] 自分が管理していない org のメンバーにしてもらい、2本を発行して承認を受け、設定の `owner=` へ戻す(ユーザーの操作)
  - 2026-11-23: 発行の直後は、読み取りのトークンでもリポジトリの GET が404だった。org の承認を受けたと分かったあとは200になった (404の原因が承認待ちだったかは切り分けていない)。そのあと、その org のリポジトリで shim 経由の読み取り (リポジトリの GET、PR の一覧、コミットの CI の run の一覧) が通った。書き込みは、1Password の承認を拒否すると shim が止まり (rc 1。読み取りのトークンへは落ちない)、承認すると一時の ref の作成と削除が通った。削除のあとの GET は404で、対照の main の ref は取れた
- [x] gh の OAuth のトークンを外し、GitHub の Authorized OAuth Apps から許可を取り消す
- [x] 構成検査を実物にかけて読めることを確かめ、依頼元のセッションへ変えた内容を報告する
- [x] PATH の gh が shim へ解決されないセッションを、SessionStart の guard-health で告げる (`guard_probes.probe_gh_token_shim`)
- [ ] 間接の書き込みを実測し、各リポジトリの workflow を棚卸しする。対話のターミナルで `op read` の承認がどのくらい続けて効くかを測る(spec の移行の順序 6 と 7)
- [ ] `gh api` で PR / Issue へ書き込む呼び出し(`-f body=...` のコメント、graphql の resolveReviewThread など)が毎回承認を求める頻度を測り、普段使いのトークンへ回すかを決める。普段使いの権限で足りるのに、spec の書き込みの判定では昇格する
- [ ] 手元のリポジトリの origin の持ち主のうち、設定の `owner=` に無いものを列挙する検査を作る。2026-11-23 に、1階層だけ走査して「その持ち主のリポジトリは0件」と誤って判断し、その前提で持ち主を設定から外した
- [ ] 設定に無い持ち主の読み取りを既定の持ち主のトークンへ落とすとき、「その持ち主のトークンが設定に無い」と stderr に一言出す。今は黙って落ちるので、private のリポジトリが「Could not resolve to a Repository」という紛らわしいエラーになる
- [ ] 普段使いのトークンで `gh pr` / `gh issue` / `gh label` の書き込みの動詞を一通り試し、通らないものを書き込みの表 (または管理の操作) へ足す。`pr ready` は表に無く read に落ちて Resource not accessible になった。同じ形の候補は `issue develop`、`pr update-branch`、`pr revert`、`issue delete` (推測)
- [ ] `gh repo list <owner>` が fine-grained のトークンで0件になる持ち主について、原因を切り分ける。REST では同じトークンで一覧が取れるので、急がない
- [ ] `.gitleaks.toml` の `git@` の allowlist を `ssh://git@<host>/` へ広げ、テストの literal を変数で組み立てずに書く形へ戻す。`.gitleaks.toml` は PUBLIC の各リポジトリへ配る canonical なので、別の PR にする。userinfo の URL(`https://<user>@github.com/...`)を解釈するかも、そこで決める
- [x] GH_CONFIG_DIR が既定でない場所を指すとき、shim が持ち主のトークンを載せずに止まる (fail closed) 形にするかを決める。あわせて README の「分かっている制限」に、GH_CONFIG_DIR を分けても shim は持ち主のトークンを載せることを書く。2026-11-26の仕分けで届いた報告 (「配置して確かめたこと」節の、別アカウントの手順の項) から
  - 2026-12-02に決めた (ユーザー): 止めるのではなく、トークンを載せずに本物へ渡す。呼び手が資格情報を決めた形として手順 1 (GH_TOKEN があれば素通し) と同じ扱いにし、別のアカウントの手順がそのまま動く。その設定にログインが無ければ本物の gh が未ログインで止まる。既定の場所は gh 自身の解決 (XDG_CONFIG_HOME があればその下、無ければ ~/.config) に合わせ、空の値は未設定、GH_CONFIG_DIR の末尾にスラッシュがあるときと、実在する同じ場所を symlink で指すときは既定として扱う。shim の手順 1.5 に置き、設定を読む前に効く。持ち主のトークンを載せなくなったので、README の「分かっている制限」に書く予定だった文は要らなくなり、「どう動くか」に挙動を書いた
- [ ] shim の `op read` に、書き込み用のトークンを置いた 1Password のアカウントを明示するか (`--account` か設定のキー) を決める。今はシェルの `OP_ACCOUNT` に従うので、プロジェクトの env がそれを別のアカウントへ向けると書き込みが止まる。2026-11-26の仕分けで届いた報告 (「配置して確かめたこと」節の、`OP_ACCOUNT` の項) から

## 関連

なし(依頼元は非公開のリポジトリなので、名前を書かない)
