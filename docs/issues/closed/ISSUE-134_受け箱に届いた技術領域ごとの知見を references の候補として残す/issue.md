---
status: closed
---

# docs(references): 受け箱に届いた技術領域ごとの知見を references の候補として残す

## クローズ理由 (2026-12-20)

2026-12-20にユーザーが、他リポジトリの知見の自動収集をやめ、受け箱の仕組みを畳むと決めた (ISSUE-149)。この Issue は受け箱から仕分けた、技術領域ごとの知見の置き場で、流入が止まり、references への採否も行わないので、タスクを消化せずに閉じる。集めた知見はその時点の記録として残す。版や仕様は届いた時点のもので古びる。

## 背景

2026-10-21 に受け箱へ届いたまとめのうち、特定の技術領域に閉じた知見をここへ残す (ユーザー決定 2026-10-22: 技術領域に閉じた知見も捨てずに1本にまとめる)。どの領域にも閉じない知見は ISSUE-133 へ分けた。

どれも他のセッションの報告で、根拠は報告者の申告 (実測 / 推測 / ドキュメントのみ) をそのまま書く。dotfiles で確かめたものは項目の中で分けて書く。版や仕様は届いた時点のもので、古びる。2026-10-22に届いた7件から足した分は、各節の末尾と、新しく立てた節に置いた。2026-10-23に仕分けた5件から足した分も、各節の末尾と、新しく立てた GitHub の節に置いた。2026-10-31に仕分けた72件 (届いたのは2026-10-22〜2026-10-30) から足した分は、各節の末尾と、新しく立てた節に置いた。2026-11-01に仕分けた2件 (届いたのは2026-10-30) から足した分は、各節の末尾と、既存の項目の子に置いた。2026-11-02に仕分けた1件 (届いたのは2026-11-02) から足した分は、各節の末尾に置いた。2026-11-04に仕分けた5件 (届いたのは2026-11-02) から足した分は、各節の末尾と、新しく立てた CodeSandbox の節に置いた。2026-11-10に仕分けた受け箱の41件 (届いたのは2026-11-04〜2026-11-10) から足した分は、各節の末尾と、既存の項目の子と、新しく立てた節 (Cloudflare の2節、コンテナイメージ、GPUI、Vercel、Tauri、地理データ、Quint) に置いた。2026-11-11に仕分けた受け箱の8件 (届いたのは2026-11-10〜2026-11-11) から足した分は、各節の末尾と、既存の項目の子と、新しく立てた「ブラウザでレスポンシブと文字サイズを測る」節に置いた。2026-11-13に仕分けた受け箱の16件 (届いたのは2026-11-11〜2026-11-13) から足した分は、各節の末尾と、既存の項目の子と、新しく立てた「Cloudflare Turnstile の widget を測る」節に置いた。2026-11-15に仕分けた受け箱の17件 (届いたのは2026-11-13〜2026-11-14) から足した分は、各節の末尾と、既存の項目の子と、新しく立てた macOS の3節 (ディスクイメージと外付けのファイルシステム、画像の色と ICC、ファイル名の Unicode 正規化) に置いた。2026-11-16に仕分けた受け箱の2件 (届いたのは2026-11-15) から足した分は、GitHub の節の末尾に置いた。

2026-11-23に仕分けた受け箱の31件 (届いたのは2026-11-16〜2026-11-23) から足した分は、各節の末尾と、既存の項目の子と、新しく立てた「macOS のファイルの監視 (notify と FSEvents)」節に置いた。

2026-11-24に仕分けた受け箱の6件 (届いたのは2026-11-23〜2026-11-24) から足した分は、各節の末尾と、既存の項目の子に置いた。

2026-11-26以降に仕分けた分は、項 (新しい節は節) の頭に仕分けた日付と届いた日付を書き、ここには足さない。2026-11-27に「Cloudflare の Search for Agents と AI Search の課金」節を、2026-12-01に「サーバレスの監視と長く持つ接続」節を新しく立てた。

### Cloudflare Access の後ろの環境へ繋ぐ

- Access の Service Auth ポリシーは、作って保存しただけではアプリに効かない。対象のアプリの Access の設定で、既存のポリシーとして割り当てて保存して初めて service token で 200 になった。割り当て前は token の有無によらず 302 で見分けが付かないので、ポリシーを足す前に「token あり」の 302 を対照として取っておくと、変化の原因を1つに絞れる (実測)
- Node v24 の fetch で Access の後ろへ POST するときは `redirect: "manual"` にする。既定の follow だと Access のログインへの 302 を辿ってログイン画面の HTML を 200 で受け取り、`res.ok` が真になって JSON の解析エラーに化ける (実測)
- follow の既定で 302 を辿った呼び出しは行き先の応答を返すので、呼び出し側に残った最終 status が 403 や 302 なら辿っていないと読める。秘密が漏れたかを後から判定するときに使える (実測)
- Cloudflare の入口は、クライアントが送った CF-Connecting-IP を上書きせず要求ごと扱いを変える。service token だけなら 200、CF-Connecting-IP だけなら 403、両方なら 302 (token が効かなくなる) だった。ローカルの wrangler dev で鍵を分けるためにこのヘッダを名乗る smoke は、Cloudflare の後ろの環境へは向けられない (実測)
- 2026-08-26 以降に発行された Access の Client Secret は `cfast_` + 英数字40 + チェックサム8の形式で、16進64桁という古い知識で形を検査すると誤判定する (ドキュメントのみ。手元の値の形が一致することは実測)
- 報告者の提案: Cloudflare の後ろの環境へ向ける HTTP の検査では、Access の 302 を辿らない設定を既定にする規約を検討する
- Cloudflare の Browser Integrity Check は、Python (urllib など) の既定の User-Agent を本文が `error code: 1010` の403で止め、User-Agent を明示すると200になる。smoke でこれをアプリの応答と数えると全件が偽の PASS になったので、本文が `error code: 1xxx` だけで Server が cloudflare なら edge の応答として FAIL にし、自分を名乗る UA を送る (実測。UA を変えた curl の陰性の対照を並べて初めて見えた)
- 報告者の提案: Cloudflare の手前にある API を呼ぶスクリプトは User-Agent を明示する規約にし、構文の確認だけの管理スクリプトは本番の操作の前に読み取り1本で疎通を確かめる

### Cloudflare Workers のログと API のトークン

2026-10-31と2026-11-01に仕分けた分で届いた。

- Cloudflare のアカウント所有のトークンは `/user/tokens/verify` では401 (code 1000) になり、`/accounts/<id>/tokens/verify` で active が返る。401を見て無効と判断しない (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ型の報告が届いた。account-owned のトークンは `/accounts/{account_id}/tokens/verify` で status と expires_on が読め、`/user/tokens/verify` に当てると code 1000で失敗してトークンが無効に見える。verify の API で、読み取りだけでトークンの期限と状態を棚卸しできた (実測)
- Workers Logs の telemetry/query は、アカウント単位の「Workers Observability Read」だけのトークンで読めた。公式の API リファレンスは Write を要求すると書くが、Read で足りた (実測)
- Worker 単位のロール (Individual Workers) のトークンでは telemetry の query / keys / values が読めず、Metadata Read-Only では403、Editor を付けても Authentication error (code 10000) だった。ロールの docs は Metadata Read-Only で logs を読めると書き、API の reference は query に Workers Observability Write を要求していて食い違う。Workers Observability はアカウント単位の権限グループで Worker 単位のポリシーには出てこず、逆に telemetry を読めるトークンでは Worker の settings が403で、1本のトークンで両方は読めなかった (実測)
- Cloudflare 側に実際に載っている Workers の observability の設定は `GET /accounts/{account_id}/workers/scripts/{name}/script-settings` の observability で読め、wrangler.toml の解決ではなく Cloudflare 側で有効になったかをこれで閉じられる (実測)
- telemetry の /keys と /values で鍵と値の実際の綴りを先に読むと、query の0件が「見ていない0」か「本当に0」かを切り分けられた。同じアカウントの別の Worker の値が写っていれば、トークンと鍵と取り込みの経路が生きている対照になる (実測)
- invocation logs を有効にした検証環境へダミーの値を送ると、Authorization と Cookie と名前に token を含む独自ヘッダは伏せられたが、発信元の IP (x-real-ip / cf-connecting-ip)、位置の項目 (緯度経度・郵便番号・都市)、クエリ文字列を含む URL 全体は残った。Access の service token のヘッダは Worker まで届かず、cf-access-jwt-assertion は伏せられた (実測)
- 報告者の提案: invocation logs を有効にする前に、記録されるものを確かめる手順を置く。位置や IP を守る対象にするプロダクトでは切る理由になる
- Workers Logs は Worker が console に書いた行のすべてに、その要求の URL をクエリごとメタデータで足す。起動ログを切ると IP・User-Agent・位置の項目は付かなくなるが URL は残るので、クエリの付いた要求ではログを書かない形で閉じた (実測)
  - 2026-12-02の仕分けで、別のリポジトリから届いた (届いたのは2026-12-01)。成功の陽性対照を Cloudflare Workers Logs の telemetry query API で取ろうとした (実測)。呼び出しログ (invocation logs) を切った Workers Logs には、成功した呼び出し (Durable Object の alarm を含む) の事象が1件も残らない。残るのは console のエラーと警告と例外だけなので、「outcome が ok の alarm が1件以上」という陽性対照は構造的に作れない (実測)
  - dotfiles で確かめたこと (2026-12-02、origin/main 9d5e5e2): `git grep` で docs/issues を引くと「invocation logs」は3件 (この節の2件と ISSUE-134-decisions.md の K134-012 の1件)、「呼び出しログ」は1件でこの節に当たった。「呼び出しログ」の1件はこの節の workers-rs の項で、「呼び出しログが無効の構成は確かめている途中」と書いている
  - 仕分けたセッションの解釈: 親の項は起動ログを切ると IP・User-Agent・位置の項目が付かなくなることを書いていて、こちらは同じく切った構成で成功の事象そのものが残らない点。workers-rs の項が確かめている途中とした構成で残る種類 (console のエラーと警告と例外) を書いた形と読める (同じリポジトリかは分からない)。同じまとめの、陽性対照を設計する前に経路が成功を記録するかを確かめる教訓と提案は ISSUE-133 の「観測」節の、空のダッシュボードを読む前に何が記録される設定かを確かめる項の子に置いた
- 報告者の提案: 利用者のデータを残さない方針では、「何を書くか」に加えて「どの要求で行を作るか」を決める
- workers-rs の Worker で fetch が Err を返すと crate がエラーのログにして500を返し、panic! は「runtime canceled ... hung」と、ファイルと行番号つきの Rust の panic の行と、関数名つきの wasm の stack trace として写る。Durable Object の alarm と hibernation の WebSocket ハンドラの Err は type=exception で trigger つきで写る (実測。呼び出しログが無効の構成は確かめている途中)
- workers.dev が 404 と error code 1042 を返すことを「本番の Worker の workers.dev が閉じている」の確認に使っていたが、同じサブドメインで存在しない Worker の名前を叩いても同じ 404 / 1042 が返った。届かないことの証拠にはなるが、Worker が在ることや新しい版が載ったことの証拠にはならないので、版は deploy のログの Upload と Version ID で別に確かめる (実測)
- 2026-11-24の仕分けで、別のリポジトリから届いた。1つのアカウントに複数のリポジトリのデプロイ (Pages と Workers) と複数のゾーンが同居していて、Audit Log (v2、`GET /accounts/{id}/logs/audit`) にはそれら全部の操作が混ざる。リポジトリごとの検査はそのリポジトリの範囲に絞るしかなく、トークンの作成・メンバーの変更・新しいプロジェクトの作成のようなアカウント単位の出来事はどのリポジトリにも属さない。Pages の通知 (Project updates) はプロジェクトの選択が必須で、新しいプロジェクトの作成は拾えない。Audit Log は Account Settings Read の読み取りトークンで読め、トークン経由の操作 (api_token) とダッシュボードの操作 (dash) の両方が記録されることを実物で確かめた。閲覧 (view) も全部残るので、見るのは書き込みの操作に絞る必要がある (実測)。報告者の提案: Cloudflare のアカウント全体を見張る仕組みを、個々のリポジトリの外 (dotfiles か専用のリポジトリ) に置くことを検討する (置き場と知らせ方は未検討)。仕分けたセッションの解釈: 提案は references の候補ではなく仕組みの新設にあたるので、採るなら別の Issue に切り出す。切り出すかはこの Issue のタスクで決める
  - 2026-11-27の2回目の仕分けで、別のリポジトリから届いた (届いたのは2026-11-27)。報告者の提案: アカウント全体の見張りを作るなら、AI Search のインスタンスとゾーンの WAF のレート制限のルールも対象に入れる。どちらもダッシュボードで足せて、リポジトリの検査からは見えない (推測)。仕分けたセッションの解釈: 親の項の報告者の提案 (Cloudflare のアカウント全体を見張る仕組みを個々のリポジトリの外に置く) に、見張る対象を足す形。この Issue のタスクの、親の項の提案を別の Issue に切り出すかを決める項で一緒に扱える。同じまとめの Search for Agents と課金の件は「Cloudflare の Search for Agents と AI Search の課金」節にある

### Cloudflare Logpush と DuckDB

2026-10-31に仕分けた分で届いた。

- Logpush の API でアカウント単位のデータセットを読むには、トークンの権限の行を Account にした Logs の権限が要る。Zone の Logs Write だと、トークンが active でも Authentication error (10000) になる (実測)
- Logpush の workers_trace_events の Logs は `STRUCT(Level, Message VARCHAR[], TimestampMs)[]` で届き、`console.log(JSON.stringify(...))` の1引数が Message[1] に JSON の文字列で入る。DuckDB では ::JSON から json_extract で読める (実測)
- Logpush は起動1回につき1行を書き、ログを出さなかった起動も Logs が空の行として届くので、件数の突き合わせはイベントの行で数える (実測)
- Logpush の job の GET では、絞り込みの無い job は filter の鍵そのものを持たない (実測。絞り込みのある job で返るかは公式の応答の schema に無く未確認)
- 宛先のフォルダを再帰の glob でまとめて読むと、Logpush が job の作成時に置く確認用のファイルを拾い、推論が別の形になって後の SELECT が Binder Error になる。日付のフォルダに絞って読む (実測)
- DuckDB の read_json で列の型を columns で明示すると、全行の Logs が空のファイルでも同じ型で読める。推論に任せると、空のファイルで JSON[] になり Binder Error になる (実測)
- DuckDB は外側の WHERE で json_valid を見ても SELECT 側の ::JSON を先に評価し、JSON でない文字列が1つあると問い合わせごと Conversion Error で失敗する。変換を `CASE WHEN json_valid(...)` の内側に置く (実測)
- DuckDB では `x ->> 'k' IN (...)` の IN が ->> より強く結び Conversion Error になるので、括弧で包む (実測)
- DuckDB の to_timestamp は TIMESTAMPTZ を返し、日付への変換がセッションの TimeZone に引っぱられる。UTC の日で切るなら epoch_ms から strftime し、テストで TimeZone を別の値にしてから流すと対照になる (実測)
- `duckdb -json` は文ごとに JSON の配列を出すので複数の文の出力は1つの JSON として読めず、CREATE MACRO と CREATE TABLE AS は結果を出さず CREATE SECRET は出す。1文に保つか、行頭の `[` で切って結果の数を流した文の数と突き合わせる (実測)

### Cloudflare のゾーンと Web Analytics の設定を API で読む

2026-11-10に仕分けた分で届いた。

- Web Analytics の `GET /accounts/{id}/rum/site_info/list` は、ドキュメントや推測が示す `rules[].host` を持たない。実物は「host (正規表現の文字列) と is_host_regex を持つホスト型」と「ruleset.zone_name と ruleset.enabled を持つゾーン型」の2種類で、Pages が作ったサイトはホスト型で auto_install が false だった。「Pages が管理」を示す項目は無い。API を読む前に形を決め打ちせず、実物で確かめること (実測)
- ダッシュボードで作ったシングルリダイレクトは、API では式が `(http.request.full_uri wildcard r"...")`、行き先が `wildcard_replace(...)` の形で保存されている。バルクリダイレクトのリストの source は末尾に `/` が付く。式は解析せず、実物の文字列をそのまま写して完全一致で比べるのが確実 (実測)
- あるべき設定を写す前に実物を照らすと、レジストラ移管の名残 (ゾーン内の古い NS レコード、ドメイン接続用の CNAME) がそのまま「あるべき設定」に固定されるのを防げた。公開されている NS は DoH (`cloudflare-dns.com/dns-query`) で引くと、サンドボックスで dig が届かない環境でも確かめられた (実測)
- Cloudflare の Workers の静的資産で配るサイトは、HSTS を `_headers` で付けていても、ゾーンの Always Use HTTPS が OFF だと http の要求にページも API も200で答える。静的資産は Worker より先に配られるので、Worker の中の転送では塞げない。Cloudflare で配るほかのサイトも `curl -o /dev/null -w '%{http_code}' http://<ドメイン>/` で確かめるとよい (実測)

### Cloudflare Workers と Durable Objects の上限・料金・ダッシュボード

2026-11-10に仕分けた分で届いた。版と上限は届いた時点のもので古びる。

- 設計書に書き写した Workers の上限は古くなっていた。2026-11の docs では、Worker の大きさは非圧縮64MiB (Free も Paid も) で、圧縮後の上限は無い。代わりに起動時間1秒、isolate ごとに128MB のメモリ (wasm を含む)、Static Assets の1ファイル25MiB が効く。一次資料から写した数値は、日付を添えて置き、使う前に原文を読み直す (実測)
- Cloudflare の developers docs は URL の末尾に index.md を付けると Markdown の原文が取れる。WebFetch の要約に頼らず、curl と grep で上限の表を原文のまま確かめられた (実測)。Apple の docs を JSON で取る報告は iOS の節にある
- ネイティブで測った RSS は wasm の linear memory と一致しない。同じ表でネイティブの RSS が105MB、wasm の linear memory が79.5MiB だった。Workers の isolate の128MB と比べるなら、wasm 側で測った値を使う。同じデータを埋めた wasm を Node で読み、memory.buffer.byteLength を比べた (実測)。報告者の提案は、大きな地理データや静的データを Worker に埋める判断の前に、wasm の linear memory を Node で測る手順を、Workers を使うリポジトリ向けの参照に置くこと (実測)
- Durable Object の duration を「起きている時間 × 128MB」で見積もった。Hibernation API の接続しか持たない DO は、休眠の条件を満たして idle のあいだ課金されず、休眠に入る前の窓も課金されない (pricing の FAQ の明文)。この見積もりは hibernation が壊れたときの値で、攻撃の最悪値として出すと費用を桁で過大に見せる (ドキュメントのみ。検証環境の月の duration が小さいことと矛盾しないことは実測)
- ダッシュボードの Data Studio のクエリのエディタは、前に開いたインスタンスで打った文を残す。新しく打った文とつながって両方が実行された。消す文に `WHERE id = ...` を付けていたので、別のインスタンスでは0行で済んだ。回避は、毎回エディタを空にすることと、消す文に必ず主キーの条件を付けること (実測)。報告者の提案は、ダッシュボードの SQL エディタで本番のデータを消す手順を書くときは、この2つを手順の行として持たせること (実測)
- ダッシュボードの Workers の cron trigger の編集ダイアログは、「スケジュール」のタブで表せる式 (毎時N分・毎日N時) を開いて「Cron 式」のタブに切り替えると、実際の式ではなく既定値の `*/30 * * * *` を表示した。一覧の説明と次の発火時刻、API の GET .../schedules は正しい式を返した。確認に編集ダイアログを使わない (「更新」を押すと書き換わる) (実測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-12)。Cloudflare Workers の中の処理の CPU 時間を、手元の wrangler dev で1要求の中で同じ処理を N 回回し、外から curl の壁時計で N=1と N=100を測って差を割る形で測った。Workers の中では要求のあいだ時計が進まないので、中で performance.now() を読む形は避けた (実測)。同じ処理を wasm32 の cdylib にして Node の V8 で独立プロセスを複数周回し、周ごとに順を入れ替えて測り、workerd での値と突き合わせた (実測)。N=1と N=100の差を割る測り方は、要求の往復の固定費が差で消えるので、workerd の中の CPU を外から読めた。Node の V8 で測った wasm の値と、桁だけでなく1割以内で一致した (実測)。報告者の提案: Workers の CPU を測るときは、外から N の差を割る形を既定にし、1回の呼び出しが何件を処理するかを測定の記録に必ず書く (実測。根拠は、上の N の差を割る測り方が Node の V8 の値と1割以内で一致したことと、1回の呼び出しが複数件のベクタを処理していて件数で割らないと値が約16倍に見えたこと)。仕分けたセッションの解釈: この節のネイティブの RSS と wasm の linear memory の項はメモリの測り方で、こちらは CPU 時間の測り方

### Cloudflare の Search for Agents と AI Search の課金

2026-11-27の2回目の仕分けで、別のリポジトリから届いた (届いたのは2026-11-27)。Cloudflare の Search for Agents (ベータ) が、エージェント向けの一般的な仕組み (Content-Signal、sitemap、llms.txt など) と重なるかを、一次資料と外からの実測で調べた報告で、各項の札は報告者のもの。

- Search for Agents は問い合わせの API を足すだけで、サイト側の llms.txt や .md の twin は置き換えない。クローラ (Cloudflare-AI-Search) は robots.txt の Content-Signal の search と ai-input を見て、sitemap を入力に使う (ドキュメントのみ)
- 索引に入ったのは sitemap の HTML のページとルートだけで、確かめた HTML 以外の資源は入らなかった。Path Filters の除外は要らなかった (実測)
- WAF のレート制限は検索のエンドポイント `/.well-known/search` にも効く。索引を作っている間の503の応答で連続して叩けば、検索のクエリを使わずに429になることを確かめられる (実測)。確かめ方の型は ISSUE-97 の再発見の節にも置いた
- 有効にすると、配信する HTML の head に agent: の meta が4つ入る。404のページと非 HTML には入らない。キャッシュのヘッダは変わらない (実測)
- ダッシュボードの診断の Markdown Negotiation は、ルートの / に `Accept: text/markdown` を付けて実際の content-type を見ている。設定の ON/OFF ではない (実測)
- 確かめたゾーンでは、WAF のレート制限の数える単位は IP に固定だった。IP ごとの上限なので、請求の総額に天井はかけられない (実測)
- Markdown for Agents は Pro 以上で、Free では使えない。origin が Content-Signal ヘッダを送らないと、既定で ai-train=yes を付ける。robots.txt だけで学習を断る方針は、ヘッダでも宣言しないと食い違う (ドキュメントのみ)
- `/.well-known/search` の応答は Cloudflare が返すので、origin の側で付けるレスポンスヘッダ (セキュリティヘッダや Content-Signal) は付かない。学習の可否を origin のヘッダで宣言していても、検索の結果には乗らない (実測)
- AI Search の使用量を名指しで見張る通知も、自動で止める支出の上限も無い。通知の一覧に AI Search の項目が無く、支出の上限は Workers と Durable Objects だけ。製品ごとの Usage Based Billing 通知は Pro 以上のゾーンが条件 (ドキュメントのみ)
- AI Search のインスタンスの一時停止は同期を止めるだけで、検索は動き続けて課金される。止める手段にならない (ドキュメントのみ)
- 報告者の提案: 静的サイトで Search for Agents を有効にする前に、`/.well-known/search` に WAF のレート制限を置くことと、アカウントの Workers のプランを確かめることを手順にする。検索のエンドポイントは認証が無く誰でも叩けて、Workers Paid では無料枠を超えた分が請求になりうる (止まるか請求かはドキュメントに書かれていない)。根拠として報告者は同じまとめの上の各項を挙げている (ドキュメントのみ)
- 報告者の提案: Cloudflare の従量課金の気づき方は2段で組む。本命はアカウントの予算アラート (USD、全製品の合計、メールだけ)。Discord などの Webhook に送りたいときは Alerts の Monitors (SQL のしきい値、リクエスト数を見る) を足す。しきい値はその月に既にある超過分の上に置く (ドキュメントのみ)
- 同じまとめの、本番の HTML と成果物を比べる検査から Cloudflare がエッジで差し込むものを1つの一覧で取り除く提案は ISSUE-97 の再発見の節に、アカウント全体の見張りに AI Search のインスタンスと WAF のレート制限のルールを入れる提案は「Cloudflare Workers のログと API のトークン」節の2026-11-24の項の子に置いた
- dotfiles で確かめたこと (2026-11-27): `home/.claude/references/` に Search for Agents・AI Search・Content-Signal・robots.txt・llms.txt・`/.well-known/search`・Markdown for Agents は0件だった。対照として Cloudflare は references の2行 (observation.md の108行目と observation-records.md の23行目) に当たった

### wrangler と Vite と Vitest

2026-10-31に仕分けた分で届いた。

- @cloudflare/vite-plugin の dev ではフックの throw が HTTP 200と汎用の文言になり、理由が本文にもターミナルにも出ない。preview と Worker 環境のビルドではフックが走らず、throw の前に console.error を置くと理由がターミナルに出る (実測)
- フレームワークのプラグインで mode (serve と build) によって hook の要否が変わるときは、hook の中の手書きの分岐ではなく apply のような仕組みでプラグインごと分けると、後から hook を足したときにガードの付け忘れが起きない (実測。付け忘れを防げるという効果は推測)
- vite.config.ts から src を拡張子なしで import すると、Vite 8の configLoader が警告を出す。連鎖に .ts の拡張子と allowImportingTsExtensions を付けると0件になり、Biome の useImportExtensions を override で連鎖に限って効かせると付け忘れが lint で赤になる (実測)
- vite の server.fs.deny に星2つで始めるパターンを書くと絶対パス全体に照合するので、.claude/worktrees/ や .cache/ の下の複製で dev サーバを起動すると全ファイルが403になる。プロジェクトのルートに固定したパターンにし、既定の拒否も含め直して resolveConfig の既定と突き合わせるテストを置いた (実測)
- @cloudflare/vitest-pool-workers は0.23.0で deprecated になり、@cloudflare/vitest-plugin へ改名された。旧 pool は vitest 5と組むと全テストファイルで worker の起動が SyntaxError になり、後継 (1.4.7) は vitest 4と5の両方に対応し、移行は import 元と tsconfig の types の差し替えだけだった (実測)
- 報告者の提案: 同じ構成の他のリポジトリを棚卸しする
- Workers 向けの Vitest で `*.module.css?raw` を import すると、文字列ではなく CSS Module の proxy が返る。vitest.config の `css.include` に対象を入れると文字列になった (実測)
- vitest 5が出す isolate: false を勧めるヒントは、isolate を明示的に設定すると出なくなる (実測。条件は vitest のソースで確かめた)
- vitest は既定で `.cache/` を除外しないので、`.cache/` にリポジトリの複製を置くとその中のテストまで収集し、テストの件数が303から4545に化けた。`test.exclude` に `.cache/` の配下を除くグロブを足して塞いだ (実測)。報告者の提案は、vitest を使うリポジトリでは `test.include` でテストの置き場を列挙すること。既定の全体探索のままだと、書き捨ての置き場や worktree に置いた複製の中のテストまで走る (実測)
  - 2026-11-23の仕分けで、別のリポジトリから同じ型の報告が届いた。git worktree をリポジトリの `.cache/` の下に置くと、リポジトリのテストランナーが中のテストを拾うおそれがある (vitest の既定の除外は node_modules と .git だけ)。リポジトリの外の兄弟のディレクトリに置いた (推測。拾うことは試していない)
  - 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-24)。書き捨ての置き場に worktree を作るのは、親の作業ツリーで重い検証が走っている間は避けた。テストランナーなどが ignore を見ずに複製の中まで拾い、件数を化けさせるおそれがあるため。検証が終わってから作った (ドキュメントのみ。参照先の手引きの既知の実測に従った)。dotfiles で確かめたこと (2026-11-26): `references/host-environment.md` の17〜19行目は、`.cache/` の複製をツールが ignore を見ずに本体と同じ木として扱うこと、vitest がテストの件数を303から4545に化けさせた実測を書いている。仕分けたセッションの解釈: 再発見ではなく、references の該当の節が踏む前に読まれて避けられた例
- wrangler.toml で Durable Object の束ねを守るなら、各要素の鍵を {name, class_name} に exact で縛る。wrangler は script_name (別の Worker) とそれに付随する environment も受け付けるので class_name だけを見る検査は storage を別の場所へ向ける差分を素通しし、migration も legacy の deleted / renamed / transferred_classes は storage を消すか移すので、置ける鍵を {tag, new_sqlite_classes} に絞る (実測。鍵の意味は公式の頁で確かめた)
- wrangler dev では Content-Length を偽った要求が Worker に届かず、前段の ProxyWorker が待ち続ける。Worker 側で宣言を見て先に拒む門は手元では確かめられず、本番の経路で確かめるしかない (実測)
- wrangler dev の前段は、Worker が本文を読み残して返した直後の POST を1件落とすことがある (GET は再試行される)。後ろに別の smoke を並べるなら、捨ての POST を1件送る (実測。原因が keep-alive の使い回しというのは推測)
- 競合の探針を「繰り返しのたびに作成から始める」形で書いたら、作成のレート制限に加えて、ローカルの開発サーバの永続化された状態に残る日次の予算を使い切り、起動し直しても全部429になった。探針は作成を最小にし、状態は使い捨ての置き場 (wrangler なら --persist-to) に分けて、利用者の手元の状態を汚さない (実測)
- wrangler の pages deploy はコミットの情報を cwd の git から拾うので、作業ディレクトリを git の外に置くと Deployments にコミットが付かない。--commit-hash で渡せる (ソースとフラグの存在を確かめた)
- cloudflare/wrangler-action は lockfile を workingDirectory の中だけで探し、無ければ npm に落ちる。トークンを process.env に入れてから wrangler の有無を確かめ、無ければ install するので、install が走るとトークンのある環境で lockfile の外のコードが動く (ドキュメントのみ。pin した SHA のソースの読みで、実行はまだ)
- vitest の include の外 (無視されるキャッシュのディレクトリなど) に置いた使い捨てのテストは、何も走らず出力が空になる。空を「通った」と読まない。製品のテストの中で緑と変異の赤の両方を見て確かめ直した (実測)。上の `.cache/` の複製まで収集する項とは逆向きの事例
- rolldown (vite 8) の codeSplitting の group は、一致したモジュールを既定で1つの chunk にまとめるので、パッケージが自分で動的 import に分けたファイル (locale ごとのデータなど) まで1つに戻してしまう。group に `entriesAware: true` を付けると、読み込む側の組み合わせで分かれ、遅延ロードが戻った。付けるのはその性質のパッケージの group だけにする (実測)
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-11)。依存の版上げで、推移依存から外れたパッケージ (例: グラフのライブラリが外したユーティリティ) を chunk の割り当ての正規表現が名指ししたまま残っていた。lockfile の差分で消えた依存の行を見ると拾える (実測)。バンドラの chunk の割り当てで、推移依存から外れた小さな共有依存を「今の唯一の利用者 (遅延で読む側)」の group へ移すのは、正しく見えて危ない向きだった。初期に読むコードが将来その依存を読むと遅延の一式を初期に引き込み、大きさの検査では捕まらない。壊れたときに無害な置き場 (初期に読む側) に残し、見張りはビルドの結果 (entry の静的 import の閉包) で取る。PR の前のゲートの altitude の観点が指摘した (実測)。仕分けたセッションの解釈: 原文はバンドラの名前を書いていない。この項と同じく chunk の group の割り当ての話で、こちらは依存の版上げのあとに割り当てをどう保つかの面
- 自前の設定の型を、上流の型 (rolldown の CodeSplittingGroup) との交差型にすると、オプション名の綴りの誤りが excess property check で落ちる。自前の型にオプションを手で写す形では、型と値に同じ綴りの誤りを書くと黙って無視された (実測)
- `wrangler deploy` は cron の trigger を `PUT /schedules` で toml の一覧に置き換えるが、`wrangler rollback` は version を切り替えるだけで trigger を戻さない。rollback の後は code が古く trigger が新しい組になる (wrangler 4.127.1の dist を読んで確認、実走はしていない) (ドキュメントのみ)。報告者の提案は、Cloudflare Workers の cron を持つリポジトリの rollback の手順書に「`wrangler rollback` は trigger を戻さない。trigger まで戻すなら旧 checkout から `wrangler triggers deploy`」を書くこと。根拠は報告者が効かなかったことの2件目に挙げたもの (ドキュメントのみ)
  - 2026-11-15の仕分けで、別のリポジトリから rollback で戻るものの別の面が届いた。Cloudflare Workers の rollback で secret が古い値に戻るかは、secrets・versions and deployments・rollbacks のどの公式ページにも書かれていなかった。書かれているのは `secret put` が新しい version を作ってデプロイすることまでで、報告者は戻りうるものとして扱うことにした (ドキュメントのみ)
- Vite の dev サーバーで CSS Modules の `composes: x from "<別ファイル>"` の元のファイルを変えても、composes する側の module は作り直されず、古い hash の class 名を指したまま残る。E2E が古い CSS を測って「直したのに赤」になる。dev サーバーを再起動するか、composes する側のファイルを touch すると直る (実測。computed style と class 名の hash を突き合わせて特定)。Vite の版は原文に無い
- Vite は入口の JS チャンクのハッシュに、そのチャンクが import する CSS のハッシュを混ぜるので、CSS だけを変えても JS のファイル名が変わる。JS の中身はバイト単位で同じだった。出力の比較はファイル名でなく中身で行い、HTML はアセット名を正規化してから比べる (実測)。出力のハッシュでリファクタが挙動を変えないことを示した報告は ISSUE-133 の観測の節にある
- vitest の `it.each` の名前では `%c` が書式の目印として消え、`%%c` と書いても `% undefinedc` になった。名前に % を入れずに言葉で書いた (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。vitest 4.1の CLI には `--repeat` が無く、`Unknown option` で落ちる。flake を繰り返して再現させるときは、シェルのループで回す (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。vitest の --reporter=json は outputFile を指定しないと既定の場所 (.vitest/json/output.json) へ書き、標準出力には「JSON report written to」の1行しか出さない。標準出力を jq に渡すとパースに失敗する。vitest 5.1.0で確認 (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。`vitest list --json <テストのファイル> ...` と打つと、`--json` が直後の位置引数を出力先として食い、未追跡のテストのファイルをテスト一覧の JSON で上書きした。rc は0で、標準出力は空。後で同じファイルを回すと「No test suite found」で落ち、テストが壊れていると誤読しかけた。一覧が欲しいときは `vitest run <files> --reporter=json --outputFile=<書き捨ての置き場>` を使う (実測)。報告者の提案は、vitest を使うリポジトリの手順書やエージェント向けの指示で、テスト ID の一覧を取る形を `vitest run --reporter=json --outputFile` に寄せ、`vitest list --json <path>` の形を書かないこと。値を任意に取るフラグの直後に位置引数を置く形は、ほかの CLI でも同じ事故を起こしうる (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。`--maxWorkers=0` は vitest がエラーにせず既定値として受け付けたので、「JSON が出ない」経路の対照にならなかった (実測、vitest 5.0.5)
- 2026-11-24の仕分けで、別のリポジトリから届いた。vitest の setup が console を黙らせているリポジトリでは、probe の `console.log` が rc=0のまま0件で消えた。結果を assertion の失敗メッセージとして出す (`expect(JSON.stringify(rows)).toBe('SHOW')`) と観測できた (実測)。仕分けたセッションの解釈: 「React と E2E (Playwright)」節の、page.evaluate の console.log がランナーの標準出力に出ないので失敗メッセージで読んだ項と同じ手当て
- 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-25)。`pnpm run test -- <file>` は vitest の run の script ではファイルの絞り込みにならず、全体が走った。絞るなら `pnpm exec vitest run <file>` (実測)。報告者の提案: 計画の brief に「このファイルのテストだけ回す」コマンドを書くときは、script 経由の `--` が絞り込みとして効くかを先に1回測ってから書く (実測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-11)。Vite 8.4は同じプロジェクトで dev サーバーを2つ同時に起こせない (vite:command-lock が「Found another Vite dev process」で止める。--bypass-lock で外せる)。env を変えて画面を並べて比べたいときは順に起こす (実測)

### Node と Web の API

- Node v24.18.0 の組み込み WebSocket (undici) は `new WebSocket(url, { headers: {...} })` で upgrade 要求にヘッダを載せる。`ws` パッケージを足さずに済む。ヘッダの値は ByteString で、日本語を入れると TypeError を投げるのでプローブの値は ASCII にする (実測)
- 複数のスクリプトに共通のヘッダを足すなら、全員が import する共有モジュールで `globalThis.fetch` と `globalThis.WebSocket` を包むと、呼び出し箇所を直さずに全経路へ載り、付け忘れも構造で無くなる。テストは子プロセスに通信させ、手元のサーバが経路ごとに受けたヘッダを数える。必要な値の片方だけ渡されたら exit で止める (黙って付けないと別の失敗と見分けがつかない) (実測。最後は設計判断)
- Node で先に AbortSignal.timeout つきの fetch を起こしてから spawnSync (承認待ちなど) でイベントループを止めると、応答が届いていても戻った直後に時間切れになる。同期の待ちは、すべての非同期の時計より前に済ませる (実測。委譲先が2回とも TimeoutError を再現した)
- URL のクエリへ入力を replaceState で書くページで、値がページ自身の書いたものか外から来たリンクかを見分けるには、replaceState の state に印を載せるのが合っていた。state はリロードを越えて残り新しい遷移で空になるので、Navigation Timing より層が正しく、補助の仕組みが全部要らなくなった (実測。E2E と変異注入で確かめた)
- 印を付けるかは、書く値が開いたときの値と同じかではなく、更新の出所 (起動時の正規化か利用者の操作か) で決める。値の比較だと正規化で値が変わり、共有リンクをリロードしただけで入力を失う (実測。レビューの指摘を E2E で再現して pin した)
- 報告者の提案: URL や履歴を状態の置き場にする機能のレビューの観点に、印の出所を足す
- ページ自身の location.reload() も、ブラウザは人のリロードと同じ reload と記録するので、Navigation Timing だけでは区別できない (実測)
- `node -e '<コード>' a b` で外部スクリプトを import すると、`process.argv.slice(2)` が期待した引数にならず、全ケースが既定の分岐で走って全部同じ結果になった。引数を取るスクリプトはファイルを直接 `node script.mjs a b` で実行し、未知の引数で止まる検査を入れる (実測)
  - dotfiles で確かめたこと (2026-11-02、Node v24.22.1): `-e` ではスクリプトのパスが argv に入らず、`process.argv.slice(1)` が `["a","b"]` になる。import した側の `process.argv.slice(2)` は `["b"]` で、最初の引数が落ちる
- `document.fonts.check` は、該当する FontFace が無いと true を返すので、「フォントが読めたか」の検査にならない。document.fonts を列挙して status を見る必要があった (実測)
- CSS の `word-break: auto-phrase` は、要素の lang が ja でないと文節で区切らず、単語の途中で折り返した (実測)
- `readdirSync(..., { recursive: true, withFileTypes: true })` の `parentPath` から、ルートの長さぶんを slice してパスを組み立てると、OS の区切り文字に依存して脆くなった。`encoding: 'utf8'` で相対パスを受け取って、`split(sep).join('/')` で URL の形に直すほうが素直だった (推測: Windows では試してない。レビューの指摘を受けて直した)
- `node --test` の件数の行を `^# (tests|pass|fail)` で拾おうとしたら0行だった。今の既定の reporter は TAP ではなく、件数の行の頭が `ℹ` になっている。grep が空を返したのを「件数が出ない＝失敗」とも「緑」とも読まず、出力の末尾をそのまま見て確かめた (実測)
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。node:test のテストに変異を1つずつ当て、TAP の「ok N - name」「not ok N - name」を正規表現で拾って、落ちたテストの名前で赤を読む台本を書いた (実測)。node v24.22.3の `node --test` は、出力がパイプのときも既定のレポーターが spec (▶ と ✔ の形) で、TAP ではなかった。TAP の行を前提にした正規表現は `ok=0`・`not ok=0` を返し、rc だけを見れば緑に見える。`--test-name-pattern` で絞った場合も同じ (実測)。`node --test` に `--test-reporter=tap` を明示すると、出力がパイプでも TAP になり、名前で赤を読めた (実測、node v24.22.3)。報告者の提案: `node --test` の結果をスクリプトで読む手順や skill には、`--test-reporter=tap` (か `--test-reporter=junit` などの機械向けの形) の明示と、無変異の対照で件数が1件以上あることのガードを既定にする。根拠は上の、パイプでも既定が spec だった件 (実測)
- バックエンド (Rust) の入力検査をフロント (JS) に写すとき、JS の `String.prototype.trim` と `\s` は Rust の `str::trim` / `split_whitespace` (Unicode の White_Space) と集合が違う。U+0085 (NEL) は Rust だけが空白、U+FEFF は JS だけが空白なので、フロントが厳しすぎる方向と緩すぎる方向の両方に食い違う。`/\p{White_Space}/u` で揃えると一致した。コードポイントの全域を node で比べ、本物のバックエンドの応答でも確かめた (実測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-07)。Node の ESM で「直接実行されたか」を `resolve(process.argv[1]) === fileURLToPath(import.meta.url)` で判定すると、symlink を通ったパスで呼んだときに不一致になり、main が走らないまま exit 0で終わる。import.meta.url は realpath、argv[1] は未解決のため。両辺を realpathSync にする。呼び出し側でも書いた結果を確かめないと rc=0と区別できない (実測、node 24)。報告者の提案: 書き捨てやテストの JS/TS の CLI で「直接実行されたか」を判定する形は、両辺 realpath にするか、CLI の入口を別ファイルに分けることを規約か lint (ast-grep) にする。根拠は上の、symlink を通ったパスで呼ぶと判定が不一致になり exit 0で終わる件 (実測)
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-07)。node の「直接起動されたか」の判定 (import.meta.url と argv[1] の比較) は symlink 経由で黙って何もせず0で終わる。realpath で揃えるより、ライブラリと判定を持たない薄い CLI のファイルに分ける方が、判定ごと消えるので根本の手当てになった (実測)。仕分けたセッションの解釈: 親の項と同じ症状で、こちらは判定を持たないファイルに分ける側を根本の手当てとしている

### Web Share API

2026-10-31に仕分けた分で届いた。

- Playwright Test の headless Chromium には navigator.share が無いが、Playwright MCP が動かす macOS の本物の Chrome には有る。MCP の実ブラウザで共有シートの無い環境を想定すると前提が外れて誤ってバグに見えるので、Navigator.prototype から消す init script で無い環境を作る (実測)
- 報告者の提案: ブラウザの API の検証手順に、この差を注記する
- navigator.share の title は共有の中身にならない。WebKit は title をリンクのプレビューの見出しにだけ使って共有先には url だけを渡し、Android の Chrome は title を EXTRA_SUBJECT / EXTRA_TITLE にだけ入れて本文は text + url になるので、タイトルを届けたいなら text に入れる (両方のソースの該当行を読んだ。実機は未確認)
- iOS の共有シートの「コピー」は text があると text だけを取る (WebKit の未解決のバグ)。text にタイトル、url を別に渡すとコピーで URL が落ちるので、text に「タイトル + 改行 + URL」をまとめて url を渡さない形にすると、どの経路でも両方が残る (ドキュメントのみ。バグの記述と第三者の実測で、現行の iOS では未確認)
- Chromium の Web Share は url が空なら URL の検査を飛ばすので、url を渡さなくても拒否されない (ソースを読んだ。実行はしていない)

### Python

2026-10-31と2026-11-01に仕分けた分で届いた。

- Python の送受信の失敗を URLError と TimeoutError の列挙で受けると、応答の読み取り中の切断 (ConnectionResetError や http.client の例外) が文脈なしで抜ける。OSError と http.client.HTTPException で受ける (推測)
- Python の str の正規表現では `\b` や `\w` が和文の文字も語の文字に数えるので、和文に挟まれた数や、和文が直に続く ISSUE-<数> を読み落とす。re.ASCII で数える (実測、変異で確認) か、bytes の正規表現で `(?<![0-9A-Za-z])` と `(?![0-9A-Za-z])` を明示する (ドキュメントのみ)
  - 2026-11-01の仕分けで、別のリポジトリから同じ型の報告が届いた。「ポート<数>番」を str の `\w` の境界で取りこぼし、bytes の `[0-9A-Za-z]` の境界で拾えた (実測)。同じ報告の、一括置換の前後のハッシュの突き合わせは ISSUE-133 の「作業の規範」節に置いた
  - dotfiles で確かめたこと (2026-11-01、Python 3.15): `ポート5432番` に対して、str の `\b5432\b` と `(?<!\w)5432(?!\w)` はどちらも0件、bytes の `(?<![0-9A-Za-z])5432(?![0-9A-Za-z])` は1件だった。上の項の bytes の手当ては、ここで実測になった
- Python の shlex は既定で語の途中の `#` からコメントとして捨てる。bash と zsh は語の頭の `#` だけをコメントにするので、コマンドの解析では `commenters = ""` にする (実測)。仕分けたセッションの解釈: dotfiles の apm-install-guard もコマンドを分割して判定するので、ISSUE-124 の誤検知の調査で当てはまるかを確かめるとよい
- uv の `uv lock --upgrade` を回す recipe は、exclude-newer の値を変えただけでも全依存を上げ先へ解決し直す。値だけを変えたいときも依存の更新が混ざるので、生成物の差分を確かめる手間が要る (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。subprocess.Popen の kill() は vitest の親だけを止め、ワーカーの fork が孤児として残った (実測、vitest 5.0.5)。子プロセスを start_new_session=True で立て、止めるときは os.killpg でグループごと止めると、vitest の親を kill したときに残るワーカーの fork まで止まる (実測)。macOS で、親が終わって回収前 (ゾンビ) で所属が空のプロセスグループへ os.killpg を呼ぶと、ESRCH ではなく PermissionError (EPERM) が返り、回収後は ESRCH になる (実測、macOS 26.7.3)。報告者の提案は、書き捨ての検証スクリプトで子プロセスを止める手順の既定を「新しいセッションで立て、killpg で止め、ProcessLookupError と PermissionError の両方を受ける」にすること (根拠は「効かなかったこと」の1・2件目。実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。`python3 -I -m py_compile <file>` は -I でも隣に __pycache__ を書く (実測)
- 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-25)。Python で `if w.get("advisory")` と書くと、null だけでなく空の dict も読み飛ばし、形の違いを黙って通す。null を飛ばす意図なら `is not None` で書く。形の違いのテストを subTest で並べたら見つかった (実測)。同じまとめの cargo-audit の JSON の読み方は「Rust と依存の脆弱性」節に置いた
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。python の出力をファイルへリダイレクトすると既定でブロックバッファになり、長い変異の台本の途中経過がファイルに出ない。`-u` を付ける (実測)

### iOS

- iOS の URLSession も既定では 302 を辿る (実測)
- iOS の URLSessionConfiguration の httpAdditionalHeaders は URLProtocol の stub に届く要求にも載る (作成と GET の2経路で確認)。組み立て役で構成を1つ作って各通信クラスへ渡せば通信クラスを触らずに済む。WebSocket の upgrade に載るかは未確認 (実測)
- シミュレータのアプリの通信の成否は、アプリにログを足さずに CFNetwork のログ (`Task ... received response, status 101` など) で読める (実測)
- Xcode 27 系には Simulator.app が無く、シミュレータの画面は Xcode の `Contents/Applications` にある DeviceHub.app で開く (実測)
- URLSession の task に `task.delegate` を据え、その delegate が `willPerformHTTPRedirection` を実装しなければ、redirect の判断は session の delegate へ回る。WebSocket の task でも、開いた・メッセージ・完了の出来事は task の delegate に届いた。session の delegate を状態の無い共有の1つに固定し、出来事を受けたい側を task の delegate に下げると、session を作る口を1つに閉じられる (実測、iOS 26のシミュレータ)。ただし redirect の判断は task の delegate でも上書きできるので、口を閉じても性質は閉じない (ISSUE-88 の INS-23)
- Apple のネットワークのログ (CFNetwork) は、WebSocket のプロトコルの ping の送信を記録しない。送ったことの証拠はクライアントのログからは取れないので、テストでの送信の確認と、対照付きの生存の組で主張するしかない (実測)
- iOS シミュレータの UI テストが1本落ちると、その直後に locationd へ位置のシミュレーションを止める要求が届き、実行の頭で1度だけ `simctl location set` した位置が消えた。全部が通る実行では、この要求は実行の最後にしか来ない。UI テストの setUp でテストごとに `XCUIDevice.shared.location` を置き直すと、変異で狙ったテストだけが赤になった (実測)。要求の送り手は xcodebuild と報告者は推定しており、ログは daemon-side としか言わない。巻き添えの赤の切り分けの手順は ISSUE-88 の INS-77
- 使い捨てのシミュレータ (実行のたびに作って消す) で原因を探るときは、テストを回すコマンドの直後に同じ端末で `simctl spawn ... log show` を取るラッパーを噛ませると、端末が消える前に locationd とアプリのログを残せた。通る組と落ちる組のログを並べると、provider の違い (wifi か simulated か) と停止の要求の時刻で差が一目で見えた (実測)
- 失敗の時点の画面は xcresult の添付 (App UI hierarchy のテキスト) から読めたが、xcodebuild のログ本体には階層が出ない。失敗の文言だけでは画面がどこで止まったかが分からず、添付を export して初めて開始の失敗の文言が見えた (実測)
- Privacy Manifest で理由が要る API の当て先は、ソースでも静的ライブラリでもなく、リンク済みの .app の実行ファイルの `nm -u`。リンカの dead strip の後に残る import だけが見え、静的にリンクした Rust の std が引く `fstat` もここで初めて見えた (実測)。報告者の提案は、iOS の Privacy Manifest を扱う手順があれば、棚卸しの当て先を「リンク済みの実行ファイルの import」と明記すること。Rust や C のライブラリを静的リンクするアプリでは、ソースの grep では必ず漏れる (実測)
- Rust の静的ライブラリをリンクした Swift アプリでは、Swift の `#available` が呼ぶ `__isPlatformVersionAtLeast` を Rust の std が弱い定義で提供し、compiler-rt の版に勝つ。その中で OS の版を読むために `fstat` まで届くので、panic の設定を変えても外れない (実測)
- 見つけた import の呼び出し元は、Rust のツールチェーン付属の `llvm-objdump -d` で逆アセンブルし、`otool -Iv` で得たスタブのアドレスへの `bl` を数えると辿れる。Release でも関数ラベルが残っていた (実測)
- 理由が要る API の突き合わせは、シミュレータ向けではなく実機向けの Release に当てる。Rust の std は target_abi でコード経路が分かれ、実機向けの実行ファイルにだけ import が1つ多かった。実機向けは `xcodebuild build -destination 'generic/platform=iOS' CODE_SIGNING_ALLOWED=NO` で署名なしに組める (実測)
- Apple の Bundle Resources の頁は `https://developer.apple.com/tutorials/data/documentation/<path>.json` で JSON が取れる。要約役のモデル越し (WebFetch) だと区分ごとの API と理由コードの一覧が落ちたが、JSON を自分でパースすると全部取れた (実測)。Cloudflare の docs の原文を index.md で取る報告は「Cloudflare Workers と Durable Objects の上限・料金・ダッシュボード」節にある
- `devicectl device process launch` は呼び手の環境の DEVICECTL_CHILD_ を前置した変数を起動したプロセスへ写す (simctl の SIMCTL_CHILD_ と同じ形)。`-e/--environment-variables` は値を引数の JSON に載せるので ps から見え、しかも DEVICECTL_CHILD_ 側を上書きする (実測 / ドキュメントのみ: 上書きは --help の記述)。起動時だけの secret をこの形で実機へ渡す手順を組んだ。報告者の提案は、実機へ secret を渡す手順の雛形を作るなら DEVICECTL_CHILD_ を既定にし、`-e` を使わないこと (実測)
- `xcodebuild -exportArchive` の行だけに `PATH="/usr/bin:$PATH"` を前置すると、Homebrew の rsync が入った Mac でも export が通った。Homebrew の rsync 3.5.1が先に見つかると「exportArchive Copy failed」で落ち、理由は .xcdistributionlogs の IDEDistributionPipeline.log の rsync の行にしか出ない。署名とプロファイルの作成はその前に済んでいるので、アカウント側の問題に見える (実測)。報告者の提案は、macOS で Xcode の export を回すレシピやスクリプトを持つリポでは、export の呼び出し行に PATH の前置を入れるか、少なくとも Copy failed のときに xcdistributionlogs の Pipeline を読む手順をコメントに残すこと (実測)
- strip は archive の段で起きる。archive の実行ファイルは定義済みの記号が2本で export の後も同じ、STRIP_INSTALLED_PRODUCT=NO で archive すると export を通っても数万本のまま残った。配布の形を検査するなら archive を通った成果物を見る (実測)
- App Store Connect にアプリのレコードが無い状態でも、自動署名の exportArchive (method app-store-connect, destination export) は通り、App Store 向けのプロファイルを作った (実測)
- 実機向けの署名を、xcconfig の SDK 条件付きの設定 (`CODE_SIGN_STYLE[sdk=iphoneos*] = Automatic` と `DEVELOPMENT_TEAM[sdk=iphoneos*]`) で自動署名にし、シミュレータの ad-hoc と共存させた。Xcode の画面でチームを選ぶと pbxproj に書かれて xcconfig を迂回するため (実測)
- Keychain のアクセスグループの解決は、書き込みの成否ではなく、保存した項目の `kSecAttrAccessGroup` を `kSecReturnAttributes` で読み戻して値で見ると確かめられた。entitlements のグループを別名へ変える変異では、値を見るテストだけが赤になり、書き込みと読み戻しの緑は証拠にならなかった。host を持つテストを実機で回して Team ID の解決を確かめた (実測)。報告者の提案は、iOS の entitlements (Keychain のアクセスグループ、App Groups など) を検証するテストは、書き込みの成否ではなく保存した項目の属性の値で見る形を推奨として残すこと (実測)。pin の作り方の面は ISSUE-88 の INS-19 と同じ族 (仕分けたセッションの解釈)
- 実機の UDID (xcodebuild の destination に渡す形) は `xcrun xctrace list devices` で引けた (実測)
- `xcodebuild -allowProvisioningUpdates` だけでは未登録の端末を登録せず、「Device isn't registered」で落ちる。`-allowProvisioningDeviceRegistration` を併せて渡すと登録とプロファイルの作成まで進んだ (実測)
- `-only-testing` は実行を絞るだけで、スキームの全テストのターゲットはビルドされる。自動署名では UI テストの runner の分まで署名が要る (実測)
- シミュレータ向けの `*-Simulated.xcent` は Xcode にアカウントがある手元では実際の Team ID を持ち、シミュレータで緑でも実機の署名の証拠にならない (実測)。上の実機向けの Release に当てる項と同じく、シミュレータは実機の代わりにならない
- `xcrun devicectl device process launch` は、端末の画面がロック中だと `CoreDeviceError 10002` (理由は Locked) で起動を断る。install はロック中でも通るので「入ったのに起動しない」形になる。ロックを解除すると同じコマンドが通った (実測)。同じ節に、`devicectl device process launch` が DEVICECTL_CHILD_ の変数を写す項がある
- 2026-11-23の仕分けで、別のリポジトリから届いた。UI テストの要素を「コンテナの何番目か」ではなく system が付ける identifier で引く形に変え、画面の形が違う2機種のシミュレータで UI の階層を書き出して、親と label の違いを確かめた (実測)。2機種で親は違っても identifier は同じだったので、identifier で引く1つのヘルパにまとめられた。親 (バーかツールバーか) と label の有無は機種で変わった (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。シミュレータの runtime が OS のダウンロードの仕組みの中で止まったとき、OS のカタログから URL と鍵を読み、curl・`aea decrypt`・入れ子の Apple Archive の切り出し・`simctl runtime add` で入れた (実測)
- 2026-11-24の仕分けで、別のリポジトリから届いた。SwiftUI で accessibilityIdentifier を padding より前に付けると、XCUITest が返す frame はその余白を含まない。スクロールの外に固定したボタンの上端をスクロールの領域の下端と読むと、隠れる量を約半分に見積もる。境界は「ボタンの上端 − 余白」で読む (実測)。同じ報告の、記録の裁定が設計書へ写すときに落ちた件は ISSUE-133 の「作業の規範」節に置いた

### React と E2E (Playwright)

- React Router の `navigate(..., { viewTransition: true })` では URL が先に変わり、新しい loader データの commit と、ref を effect で更新する「最新のコールバックを ref に持つ」hook の差し替えが後から来る。E2E で URL の変化だけを待って次のキーを押すと、古いデータのハンドラが走って空振りする。高負荷のホストでだけ表に出た (実測)
- hydration の完了の印 (html の data 属性) は full goto と reload にしか効かず、client 遷移の後は true のまま残る (実測)
- 冪等な操作は、`toPass` の中で「押す → 短い timeout で結果を待つ」を繰り返すと client 遷移の直後の取りこぼしを吸収できる。押しすぎても状態が壊れないことが条件 (実測)
- 報告者の提案: E2E のガイドに「client 遷移の後の操作は URL の変化を準備完了の印にしない。冪等なら toPass で押し直し、冪等でなければ遷移先の DOM の変化 (データに依存して出る要素) を待つ」を足す
- アプリが dispatch するカスタムイベントを `addInitScript` で DOM の data 属性へ写し、locator で待つと hydration の完了を待てた。tsconfig が DOM の型を持たない E2E では、`addInitScript` に content の文字列で渡すと型エラーを避けられる (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ型の報告が届いた。e2e の tsconfig に DOM の lib が無いと、`page.evaluate` に渡した関数の中の `window` が型エラーになる。文字列の式で渡すと型の文脈のずれごと避けられた (実測)
- 開発サーバの React StrictMode では、捨てられる1回目の effect も localStorage に書く。cancelled フラグを書き込みの後でしか見ていない hydration は、イベントの発火回数と書き込み回数が一致しない (推測。コードを読んだだけ)
- UI の性能の上限を決めるとき、開発機の値に推測の倍率を掛けず、Playwright から CDP の `Emulation.setCPUThrottlingRate` (4倍と6倍) を掛けて独立プロセスで測った。長さの順を昇順と降順で入れ替えても中央値がほぼ動かないことで実行順の影響も確かめた (実測)
- Playwright で応答を遅らせるときは、要求ではなく応答を握る (`route.fetch()` で取ってから待ち、`route.fulfill({ response })` で返す)。要求を握ると DB の問い合わせ自体が後ろへずれ、新しい値が返って競合が起きない (実測)
- 競合を再現するために応答を握るときは、固定の時間で遅らせず、競合の相手の操作 (作成の RPC の応答) が返るまで握る。ホストが重いと固定の時間に操作が収まらず、製品が正しくてもテストが赤くなる (実測。レビューの指摘から採用)。「古い応答が届いた」の判定は時刻ではなく応答の本文で行う (ISSUE-88 の INS-20)
- 閉じた details の中身は、`getByRole` の既定 (隠れた要素を除く) から外れる。中に live region があると、ページ全体の role の数を数える検査が別の理由で赤くなる (実測)
- chromium では、disabled にしたボタンからフォーカスが body へ落ちた。送信中のボタンを aria-disabled とハンドラの先頭の早期リターンへ切り替えるとフォーカスが残る (実測、Playwright の chromium)。切り替えの pin については ISSUE-88 の INS-19
  - 続報 (2026-10-23の仕分け、実測): 原因は HTML の focus fixup rule で、enabled に戻してもフォーカスは返らず、止めるのが1 microtask だけ (同期のダウンロードの直後に戻す) でも落ちた。aria-disabled はクリックも Enter も止めないので早期リターンが要る。止める状態の書き込みと読み出しを1組の関数にまとめると、見た目と実際の止まり方が食い違わない
- 同期に済む処理を待つあいだ (async 関数が await 無しで返り、解決済みの Promise の then が戻すまで) は1 microtask しかなく、テストの側からは観測できない。その処理が同期に呼ぶ API (ダウンロードの a 要素の click など) を `addInitScript` で包み、その中で `queueMicrotask` を積むと、呼び出し側が止めたあと、then が戻す前に走る (FIFO の順)。そこで状態を記録し、もう一度の操作を送れる。変異3種で狙った行が赤になった (実測)。そこから送る2回目の操作の形は ISSUE-88 の INS-27
- Playwright の実行を1つのシェルで順に連ねると、後の実行が `test-results/` を消すので、先の実行の失敗の trace や screenshot が残らない。失敗しうる実行ごとに `test-results/` を別の場所へ写すか、`--output` を分ける (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ型の報告が届いた。Playwright は実行のたびに outputDir (既定の test-results/) を消すので、落ちたテストを単独で流し直した時点で、直前の全件実行の trace・スクリーンショット・error-context が消えた。流し直す前に test-results/ をリポジトリ内の書き捨ての場所へ複製しておくべきだった (実測)。報告者の提案は、E2E の失敗を調べるときの手順に「再実行の前に test-results/ (または playwright の outputDir) を退避する」を入れること。単独の再実行は再現性を見る最初の一手になりやすく、そのたびに一次の証拠が消える (実測)
  - 2026-11-23の仕分けで、別のリポジトリから同じ型の再報告が届いた。Playwright は run のたびに `test-results/` を空にするので、全件で落ちたテストを調べる前に単独で流し直すと、失敗の trace が消える。先に退避する (実測)
- ESLint の prefer-const は、宣言のあとで1回だけ代入される `let` を、そのあいだにクロージャから読まれていても「const にできる」と報告する。クロージャへ渡す印を小さなオブジェクトのプロパティにすると通る (実測)
- 画面に出ない失敗の種類を文言の表から型で除く (Exclude) と、表の死に項目、一致を縛るテスト、E2E の特例がまとめて消え、網羅はコンパイラが強制する (実測)
- 「Enter で遷移しない」を E2E で見るとき、press は遷移を待たず toHaveURL は最初に一致した時点で通るので、直後の URL の検査は遷移の前に緑になりうる。テストの最後で URL をもう一度見ると、直後の検査を外した変異も末尾の検査だけで赤になった (実測)
- 送信しない UI を form から search 要素へ移すと、要素の種類に結び付いた型ガード (HTMLFormElement) が Progressive Enhancement を黙って no-op にする。E2E を移行の前に足し、同じ spec を移行の前後の両方に当てて緑を確かめてから移す (実測)
- Playwright の reporter に json を常設して .cache/ へ出すと、実行されたテストの ID の集合をいつでも取れる。PLAYWRIGHT_JSON_OUTPUT_NAME は json の reporter が有効なときしか効かない (実測)
- test.use のスコープのために無名の test.describe を使うと、テストの ID とタイトルのパスに空の階層が入る。名前を付けると消える (実測)
- Playwright Test では `test.use({ hasTouch: true, isMobile: true })` だけで、matchMedia を差し替えずに本物の `(pointer: coarse)` が true になり、タッチ端末の分岐を実判定のまま踏める (実測)
- 着手の前に一時的な spec で環境の能力 (pointer の種類、navigator.share / canShare / clipboard の有無、secure context) を console に出して測り、消してから本実装に入ると、E2E のスタブに何を入れるかが先に決まる (実測)
- Playwright の page.clock.install() だけでは時計は実時間でも進み、止まるのは runFor の実行中だけなので、install のあと pauseAt で止めないと、短い余裕を測る検査が遅い環境で揺れる (playwright-core の実装を読んで確かめた)
- page.clock.install は performance も偽物にするので Navigation Timing の記録が空になり、時計を入れた E2E では機構を外しても緑になった。読み込み方に依存する機構は、時計を入れずに確かめる (実測)
- 報告者の提案: page.clock を使う E2E は pauseAt を既定にし、読み込み方に依存する機構は時計を入れずに確かめることを E2E の規約に足す
- E2E が spec どうしで状態を共有していないことは、db-reset を挟まずに全件を2回続けて流して確かめた。1回目の緑は spec の実行順に助けられていただけだった (実測)
- picture の source を prefers-color-scheme で切り替える E2E で、切り替えの途中は img.currentSrc が空になり、`new URL("")` が投げて poll ごと落ちた (固定コンテナの Chromium で1回だけ再現)。空のときは空を返して poll に待たせると、20回繰り返しても落ちなかった (実測)
- vite preview は既定で dist に無いパスにも index.html を200で返す (SPA fallback)。本番の静的ホスティングが404を返す構成では E2E が404の振り分けを検証していないことに気づきにくく、404ページの smoke はステータスでは判定できないので /404.html を直接開く (実測)
- Playwright の auto fixture で外部オリジンを空の200で返し、console の error と warning、pageerror、4xx/5xx、requestfailed が0件であることをテストの終わりに検査すると、どの E2E も smoke を兼ねる (実測。abort を使うと失敗した要求として console に出る点は試していない)
  - 2026-11-10の仕分けで、別のリポジトリから、4xx を数える fixture の穴を塞ぐ報告が届いた。fixture に加えて `naturalWidth > 0` を見る確認を足した。200で返ってきても描画できない画像 (XML として壊れた SVG) は fixture では見えなかったが、この確認で捕まえられた (実測: 壊した SVG を配信して、足した確認だけが赤くなった)。報告者の提案は、E2E の fixture が見ているのが4xx だけなら、画像を載せるページでは `naturalWidth` の確認を並べるのを既定にすること (実測)
  - 2026-11-10の仕分けで、さらに別のリポジトリから同じ型の報告が届いた。「サーバーへの取得が失敗したら気づける」を固定するには、画面の文言ではなく、アプリが失敗のたびに出す `[scope] ... failed` の console の警告が0件であることを auto fixture で断言する形が効いた。取得のフィルタの構文を壊す変異で、狙った断言 (`expect(warnings).toEqual([])`) が赤になることを確かめた (実測)。報告者の提案は、E2E を作る手順に「取得の失敗は console の警告0件の auto fixture で断言する」を足すこと (実測)。同じ提案の後半は Supabase CLI の節の Realtime の項に置いた
- E2E の中の page.evaluate で console.log してもテストランナーの標準出力には出ないので、判定の戻り値に診断の文字列を載せ、失敗メッセージの Received で読んだ (実測)
- 共有の E2E fixture で requestfailed を検査していると、幅を変えたときにブラウザが srcset の候補を選び直して画像を取り消し、負荷時だけ net::ERR_ABORTED で落ちる。取り消しは理由 (errorText) で免除して記録に理由を入れ、免除の範囲は route.abort で pin して fixture の値をテストで受けて直接見る (実測。約90回に3回の揺れが0回になった)
- 自動操作のブラウザ (CDP で操作中の Chrome) では Cloudflare Turnstile が検証を拒む。Turnstile を通る経路の確認は人の普段のブラウザで行い、結果はサーバのログで確かめる (実測)
- 本番でブラウザ自動化の smoke を回すとき、route でバックエンドの表への書き込みを abort して止めた件数をログに出し、前後で読み取り専用のスナップショット (件数と digest) を比べると、画面を開くだけで書き込む経路があっても書き込みが残らないことを機構と数で言えた (実測。止めた件数は0。他のリポジトリでの効果は推測)
- 報告者の提案: 本番の smoke の手順書の標準にする
- dev サーバ (vite の dev モード) に向けた E2E を全件・並列で流すと、毎回違うテストが1〜2本落ち、単独では緑だった。ログの時刻の突き合わせは、複数の実行が1本の backend ログに混ざって収束しなかった。失敗した回だけ trace を残す設定で流すのが筋 (実測)。その設定で原因まで辿れたかは報告に無い
- React Router v7 (7.18.2) のフレームワークモードで、lazy route discovery (既定) の窓に遷移の打ち消しがあった。未発見のルートへの遷移が navigation を loading にしてから manifest を待ち、その間に別の fetcher の action が終わると、revalidation が遷移を abort して古い matches のまま URL だけ遷移先で確定させる (中身は元のページか catch-all の404)。`routeDiscovery: { mode: 'initial' }` にすると消えた。ルート数が数十なら、最初に配る量の増加は数KB (gzip で約4.7KB) (実測)
  - 機序は、1/3回だけ落ちる E2E の失敗した回の trace (操作・コンソール・ネットワークを、コンソールの ISO 時刻で壁時計へ揃えて1本の時系列に並べたもの) と、ライブラリのソースの読解で追った (実測)
  - 再現テストの前提の pin は ISSUE-88 の INS-79
- 遅らせる `page.route` の応答をテストの中で待たないと、テストが早く終わったときに後片付けの後で要求が届き、次のテストの最初の SSR が30〜67秒止まった。遅延を入れる route は、応答をテストの終わりまでに必ず待つ (実測)
- 外部 CDN の script を読む経路のテストは、`addInitScript` でグローバルを先置きして読み込みを短絡させるのではなく、CDN への要求を `page.route` で受けて同じ stub を定義する JS 本文で fulfill すると、script の注入から load、グローバルの判定までの実経路を残したまま外部依存だけを外せた。stub の関数を `fn.toString()` と `JSON.stringify(token)` で即時実行の本文にすれば、`addInitScript` 版と中身を1か所に保てる (実測)
- 実ブラウザの閲覧者で「接続が開いてから閉じるまで」を測るため、ページに入る前の初期化スクリプトで WebSocket を包み、ページ自身の Date.now() で open と close を記録した。アプリのタイマー判定と同じ時計・同じイベントで測れる (実測)
- 境界の閾値 (N 秒続いたら成功と数える) を実測の切断時刻と比べると、切断がちょうど閾値の上に乗っていて両側に落ちていた。数回に1回だけ壊れる形で、閾値を切断の時刻から十分に離すのが直し方だった。閾値を決めるときは、経路が切る時刻を観測系の時計で測ってから置く (実測)。同じ報告の、再開の処理を pin する前提は ISSUE-88 の INS-81
- Playwright の routeWebSocket で、サーバへ繋がずにハンドラの中ですぐ close すると、code を渡してもページが受ける close code は1006になった (chromium と webkit で実測)。close code で分岐する実装を、code を指定した close で試すテストは、指定が届いていない前提で読み直す。推測で「既定の close は1000」と書いた前提が誤っていた (実測)
- 「取得中なら何もせず返る」ガードを持つ関数を、呼ぶ側が「取ってもらえた」前提で印を消しながら呼ぶと、要求が黙って消える。ガードに弾かれたときは「終わった後にもう1回」の印を立て、関数の finally で消費する形で塞いだ。取得を遅らせる route で並びを作る E2E で、修正の前は赤、後は緑を確かめた (実測)
- vite 8.0 → 8.1で、dev サーバーの hydration が load イベントより後にずれ込むようになった。Playwright の page.goto は load までしか待たないので、直後の fill が React のハンドラが付く前に届き、controlled input は DOM に値が入っても state が空のまま (送信ボタンが有効にならない)。8.0では間に合っていたので潜在していた競合が表に出た形。full goto のあとは hydration の印 (html の属性など) を待ってから操作する (実測)
- Playwright の page.evaluate に型引数つきのジェネリックな関数を渡すと、引数が Unboxed<A> に包まれて型が合わない。値は JSON の文字列1本で渡す形にした (実測)
- Playwright の版を上げたあと、手元のブラウザを入れ直さずに E2E を回すと、全件が「Executable doesn't exist」で落ちる。headless shell の revision が変わるため。ブラウザを入れるレシピを打ち直せば直る (実測)
  - 2026-11-13の仕分けで、別のリポジトリから同じ症状の別の契機が届いた。別のプロジェクトで新しい版の Playwright のブラウザを入れたとき、報告元のリポジトリが使う古い版 (`.links` に登録があるのに) のブラウザが消え、E2E が `browserType.launch: Executable doesn't exist` で即座に落ちた。プロジェクトのブラウザの install を回し直すと戻る (実測)。仕分けたセッションの解釈: 親の項は自分のリポジトリで版を上げた場合で、こちらは版を上げていないリポジトリが、ブラウザの置き場を共有する別のプロジェクトの install で壊れる形。古い版が消えた仕組みは原文から読み取れない
  - 2026-11-23の仕分けで、別のリポジトリから同じ症状の契機と仕組みの報告が届いた。別のリポジトリで違う版の Playwright が `playwright install` を走らせると、共有のブラウザのキャッシュ (`~/Library/Caches/ms-playwright`) から、`.links` に登録されていない版のブラウザが消される。node_modules を入れ直しただけで `playwright install` を通していないリポジトリは link が無いので、実行中の E2E のブラウザが消えた。症状は、走っている run の途中の `Target crashed` と、次の run の最初からの `Executable doesn't exist`。そのリポジトリで `playwright install` を通すと link が登録され、直る (実測)。報告者の提案は、Playwright を使う各リポジトリの依存を同期する入口 (node_modules を入れ直す make のターゲットなど) で `playwright install` まで通して link を登録するか、E2E の入口でブラウザの実行ファイルがあることを先に確かめること (実測)。仕分けたセッションの解釈: 上の2026-11-13の子は `.links` に登録があるのに消えたと書いており、ここで届いた「登録の無い版が消える」仕組みとは前提が食い違う
  - 2026-12-01の仕分けで、別のリポジトリから同じ症状が届いた (届いたのは2026-12-01)。pin した版の Playwright の e2e が、全件「ブラウザの実行ファイルが無い」で落ちた。キャッシュにはより新しい版のブラウザだけが残っていた。リポのブラウザを入れる recipe で入れ直したら全件通った (実測)。別のツール (ブラウザ自動化の MCP など) が新しい版を入れたときに古い版が片付けられたと見ている (推測)。報告者の手当て: e2e が起動の段で全滅したら、テストより先にキャッシュの版を疑う。仕分けたセッションの解釈: 契機の推測は上の2026-11-23の子の仕組み (別の版の `playwright install` が `.links` に登録の無い版を消す) と合う。片付けた側が MCP だったかは確かめられていない
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-12)。1つのリポジトリで playwright install webkit を打つと、共有のブラウザのキャッシュから、そのリポジトリが参照しない別の版の chromium と ffmpeg が消えた。別のリポジトリがその版を使っていれば、次の e2e で入れ直しが要る。前後でキャッシュのディレクトリを ls して気づいた (実測)。e2e の赤16件が、すべて同じ1行 (ブラウザの実行ファイルが無い) で落ちていた。件数ではなく文言で読むと、コードではなく環境の問題だとすぐ切り分けられた (実測)。仕分けたセッションの解釈: この項の2026-11-23の子の仕組み (別の版の `playwright install` が `.links` に登録の無い版を消す) と同じ向きで、1つのブラウザだけの install でも別のブラウザと ffmpeg が消えた形。消えた版が `.links` に登録されていたかと、赤16件がこの install で消えた版によるものかは、原文から読み取れない
- 依存の自動更新の PR で jsdom を30.1.1 → 30.1.3に上げたら、ダイアログの初期フォーカスのテストが1件落ち、原因をリリースノートと react-dom のソースと実ブラウザで切り分けた (実測)。React 19の autoFocus は DOM に autofocus 属性を出さず、commit の layout の段階で focus() を呼ぶ。`<dialog>` を useEffect の中で showModal() するコンポーネントでは、focus() がまだ閉じた (display: none の) dialog の中で呼ばれて捨てられ、showModal() が dialog の最初のフォーカスできる要素 (ヘッダの閉じるボタンなど) へフォーカスを置く。直し方は showModal() の直後に印 (data 属性) の要素へ focus() する helper を1か所に置き、直呼びを構文木の配線テストで禁じる形 (実測)。報告者の提案は、React と `<dialog>` を使うリポジトリでは、ダイアログを開く処理を1つの helper に寄せ、開いた直後のフォーカスを autoFocus ではなく showModal() の後の focus() で置く規約を持つこと (実測)
  - jsdom は30.1.2から display: none の要素への focus() を拒む (リリースノートに明記)。この更新で落ちたテストは、テストの環境が実ブラウザに寄ったことで既存の製品の不具合が見えた形だった。依存の更新でテストが落ちたら、テストを直す前に同じことが実ブラウザで起きるかを測る (実測)
  - jsdom の dialog の polyfill (開閉だけを再現するもの) は実ブラウザの showModal の初期フォーカスの処理を持たないので、ユニットテストでは仕組み (helper が印へ focus を呼ぶか) を見て、実ブラウザの初期フォーカスは E2E の toBeFocused で見る形に分けた。印を外す変異で E2E が赤になることを確かめた (実測)
  - 入れ子の dialog がある画面では、`dialog.querySelector('[data-autofocus]')` が内側の閉じた dialog の印を文書順で先に拾う。`closest('dialog') === dialog` で自分の直下の印に絞る (実測)
  - 破壊的な操作の確認ダイアログで、確定のボタンに autoFocus が付いていた。元々は効いていなかったので害が無かったが、初期フォーカスを直すと開いた直後の Enter 1回で実行されるようになる。直す前に、印の先が破壊的な操作でないかを1本ずつ見る必要があった (実測)
- React の hook で「親が hook を持ち、子の passive effect から要求の関数を呼ぶ」形では、世代 (中断の単位) を effect で作ると、子の effect が先に走って要求が黙って捨てられる。世代を要求の関数の中で遅延して作り、キーの記録を layout effect に置くと塞がった。タスクのレビュー役が React の effect の順序から推論で指摘し、子の effect から呼ぶテストで固定した (実測)
- React の Drawer のように閉じていても子を描く部品の中の useQuery は、開くボタンを無効にしても走り続ける。権限で拒まれる読み取りは useQuery の enabled で止める必要がある (ソースの読みのみ)
- base_url が絶対 URL の静的サイトの E2E を、サーバーを立てずに Playwright の `context.route` で本番のオリジンを横取りし、手元のビルドの出力に `_headers` のヘッダーを付けて返す形で組んだ (実測)。この形で見えたこと:
  - Chromium の起動引数 `--host-resolver-rules=MAP * ~NOTFOUND` で名前解決を潰すと、横取りしたナビゲーションは200のまま、横取りから漏れたリクエストは即座に失敗する。横取りが外れて本番を開いて緑になる経路を塞げる (実測)
  - `page.route` は登録の順番によらず `context.route` より優先される。対照のページを同じヘッダーの経路で差し込むのに使える (実測)
  - `page.request` / `context.request` / `request` fixture (APIRequestContext) は `context.route` を通らず、実際の DNS とネットワークへ出る。横取りした本番のオリジンに使うと本番を叩いて本番の200で緑になるので、使わないことをテストで pin した (実測)
  - `meta` の `content` 属性を全部 URL として解決すると、viewport や description の値が同じオリジンの相対パスに化けて404になる。ベース無しで URL として読めるものだけを取る (実測)
  - 応答の CSP の扱いは「SVG と CSP の検査」節、CSS が当たっていることの番兵は「Playwright でスタイルと配置を測る」節、Test Agents の生成物の扱いは「Playwright Test Agents とブラウザの MCP」節に置いた
- `package.json` に `"type": "module"` が無いと、Playwright のテストの TS は CommonJS として読まれ `import.meta` が SyntaxError になる (実測)
- Playwright で、スライドで開くドロワーの中の aria-disabled の要素を `click({ force: true })` すると、"Element is outside of the viewport" で落ちた。aria-hidden がスライドの始まりで外れるので「開いた」の確認が早く通り、force は静止を待たない。`toBeInViewport({ ratio: 1 })` を先に待つと直った (実測)
  - 2026-11-13の仕分けで、別のリポジトリから、この項の手当てでは足りないという報告が届いた。Playwright の `toBeInViewport({ ratio: 1 })` は、滑り込むパネル (CSS の transform の transition) の動きの終わりの印にならない。画面に入り切った後も要素は30〜130px 動いており、静止を待たない `click({ force: true })` が外れてフォーカスが移らないテストが10回に2回落ちた。パネルの要素の `getAnimations()` の `finished` を待つ形にすると40回とも通った。待ちが空振りしていない対照として、開くたびに animation が1つあることを測った (実測)。仕分けたセッションの解釈: 親の項の「`toBeInViewport({ ratio: 1 })` を先に待つと直った」は、入り切った後も動きが残る間の click では当てにならない。getAnimations() の数え方の別の項は「Playwright でスタイルと配置を測る」節にある
- 決済サービス (Stripe) のホスト型の Checkout の画面が iframe 化したとき、E2E の入力欄の場所を確かめるため、テストの Session を API で作って3ブラウザ (chromium / firefox / webkit) で直接開く使い捨ての probe を書くと、アプリを起動せずに frame の構造と入力から送信までを確かめられた (実測)。iframe の name が読み込みごとに変わる画面では、名前で frame を引かず「目印の欄が見えている frame を `page.frames()` から探す」と、main frame の旧レイアウトにも iframe の新レイアウトにも同じコードで届いた。目印を main frame だけに壊す変異で赤になることも確かめた (実測)
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-02)。外部の決済サービスの Checkout は秘密鍵の API では確定できないので、確定の経路を検証するには、ホストされた画面を spec で自動入力するしかない (実測)
- 2026-11に Stripe の hosted Checkout が刷新され、入力欄が iframe の中に描かれるようになった (Playwright の accessibility snapshot で ref が別の frame を指す)。日本語の画面では欄の名前も変わった (「CVC」が「セキュリティコード」に、「カード名義」が「カードに記載された名前」に)。`page.getByRole` は iframe に届かないので、Checkout の画面を操作する E2E は欄を待ち続けて timeout する (実測)。報告者の手当ては、Checkout の画面を操作するテストを最小限にし、自分たちの流れの確認は Session の受け止めとテスト用の API での課金済みへの置き換えで行うこと。その方が保守が軽い (実測)。仕分けたセッションの解釈: 同じ刷新を別のまとめが3ブラウザの probe で確かめ、frame を目印の欄で探す手当てを報告した項がこの節にある
- Stripe の Checkout の URL の path が `/c/pay/` から `/g/pay/` へ変わった形で返り、`/c/pay/` 固定の正規表現で Session の id を取っていた E2E が落ちた。外部サービスの URL の形を固定する正規表現は、変わったら大きな声で落ちる形 (id が取れなければ例外) にしておくと気付ける (実測)
- 検索の UI で、「debounce した入力値」と「URL の検索パラメータ」という2つの状態がずれる300msの窓があり、effect が両者の差を見て古い値を再検索していた。既存の E2E は毎回空の状態から始めるので、前の値が空の経路しか通らず捕まえられなかった。debounce と URL の同期を持つ検索の UI の E2E は「結果がある状態からの再検索」と「debounce より速い送信」を対照に含めるべき (実測)
  - 2026-11-23の仕分けで、別のリポジトリから同じ型の競合の再現と測り方の報告が届いた。debounce より早い送り直しの競合は、MCP のクリックや fill を順に打つと間に合わず再現しないことがあるが、1回のスクリプトで値の設定と requestSubmit を続けて行うと決定的に再現し、前の語の要求が277msの時点で出て結果を上書きするところまで観測できた (実測)。修正の効果を本番で BEFORE として採るのにも、ブラウザの evaluate_script で入力値の設定と送信を同じ tick で行い、Resource Timing から送信後の要求を拾う形を使った (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。文言で数を当てる locator は、対照 (変更前に必ず見える画面で visible になること) と、否定の文言 (「結果が見つかりませんでした」など、同じ語を含む空の表示) に当たらない形の両方が要った。最初の正規表現は英語の空の表示にも当たって偽の赤を出した (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。react-router 7.18.6の `redirect('//host')` は `302 Location=//host` をそのまま返し、`/\host` だけを `External navigation is not allowed` で throw する。上流は protocol-relative を明示的な外部 URL として許すので、戻り先の検証をフレームワークに任せられない (インストール済みの7.18.6を node で呼んで実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。react-router 7.18.6 (上流の PR 15784) は document の HEAD の捨てる本文を cancel するようになり、React の `renderToReadableStream` の `onError` に `The render was aborted by the server without a reason.` が届く。テンプレート由来の entry.server が shell の後のエラーを全部記録していると、HEAD のたびにエラーのログが出る。HEAD のときは記録しない判定を純粋関数に切り出して表で pin した (ローカルの dev サーバーで HEAD 2本で1行、直したあと6本で0行を実測)。報告者の提案は、テンプレート由来の `entry.server` の `onError` を持つリポジトリで react-router を7.18.6以上へ上げるときは、HEAD の cancel をエラーとして記録しない手当てを同時に入れること (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。react-router 7.18.6の `generatePath` は param を encode する (`a/b` → `/a%2Fb`、`\evil` → `/%5Cevil`)。`href` は encode せず、`a/b` は `/a/b`、`\evil` は `/evil` になる。node で直接呼んで確かめた。パスの組み立てに href を使うと、細工した値で別のパスや外部の URL ができる (実測)。報告者の提案は、react-router の `href` が param を encode しないことを、フロントエンドの規約か library-contract の契約テストの例として持っておくこと (実測)。同じ版の `redirect('//host')` が protocol-relative を外部 URL として通す項がこの節にある
- 2026-11-23の仕分けで、別のリポジトリから届いた。不具合の原因を探すとき、推測で直さずに一時的な console 計測を hook と子コンポーネントに入れ、E2E から console を拾って effect の実行順と state の値を並べた (実測)。同じまとめの効いたこととして、React の StrictMode (開発ビルド) ではマウント直後の effect が2回走る。子の effect が「描画の時点の値が未設定なら既定を入れる」を値渡しで積み、親の effect が URL から読んだ値を積むと、2回目の子の既定が最後に積まれて勝つ。既定を関数形の更新 (`set(prev => prev ?? default)`) にすると、積まれる順に依らず URL の値が残る。StrictMode あり / なしの両方で回すテストを作ると、なしの行は修正前も緑の対照になる (実測)。報告者の提案は、React のフロントエンドの規約に「親が持つ state を子の effect が既定で埋めるときは関数形の更新にする」を足し、StrictMode あり / なしの両方で回すテストを例として置くこと (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。部分一致の文言の assertion (`getByText('1 件選択中')`) は「11 件選択中」でも通る。`{ exact: true }` で全文を見ると、「選択が全件に化ける」変異で赤くなった (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。テナントや組織の文脈 (claims) が別のタブの操作で変わると、マウント済みの画面は前の文脈の state を持ったまま、名前・URL・以後の書き込み先だけが新しい文脈になる。解決の結果を「どの auth (種類・組織・利用者) に対するものか」の鍵と組で state に持ち、描画のときに今の鍵と違えば解決中と読んで画面を外すと、作り直しになる。effect の中で同期の setState をしない形なので、react-hooks/set-state-in-effect の lint にも当たらない。E2E は名前や URL だけでなく、前の文脈のデータが消えることまで見ないと、この状態を仕様として固定してしまう (変異で赤を確認。実測)。報告者の提案は、マルチテナントの SPA の作法に「文脈の解決の結果は auth の鍵と組で持ち、鍵が変われば画面を作り直す」を足し、E2E は前の文脈のデータが消えることまで見る、を添えること (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。複数のタブで同じセッションを共有するアプリで、effect のたびに「URL の組織へ切り替える」と、別の組織を開いた2つのタブが claims の更新を通じて互いを切り替え合う恐れがある。切り替えは1ページの読み込みにつき1回にし、Promise を ref に持って走り直しでも同じものを待つ形にした。1回の守りを外す変異で、2つのタブの E2E が赤になった (実測)。同じまとめの、文脈の解決の結果を auth の鍵と組で持つ項がこの節にある
- 2026-11-24の仕分けで、別のリポジトリから届いた。値を encodeURIComponent してパスに差し込むタグ付きテンプレートが、値が丸ごと `.` か `..` のときに dot segment を防げない件を、React Router 7.18.6の createRequestHandler に最小の ServerBuild を食わせて確かめた (実測)。React Router v7 の single fetch は `new URL(request.url)` の後で末尾の `.data` を剥がしてから route を match する。そのため `/x/%2E%2E.data` で loader の params に `..` が届く。素の文書要求 `/x/%2E%2E` は WHATWG URL が parse の段階で畳むので届かない。params の検査や dot segment の試験は `.data` の経路で書く必要がある (実測)。報告者の提案: E2E や loader のテストで URL の path traversal を確かめる指針に「React Router の single fetch では `.data` の経路を使う。文書要求の URL は parse の段階で畳まれ、修正前でも緑になる dead pin になる」を足す (実測。根拠はこの項)。dot segment をどこで止めるかは ISSUE-133 のセキュリティの節の、dot segment の項の子に置いた
- 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-24)。失敗したテストが `findBy...` の直後の `expect` で落ちているときは、待ち時間切れではなく順序の前提の破れだと、テストの本体の行番号から言える。負荷で揺れるテストを「遅さ」と決めて待ち時間を延ばす前に、落ちた行を確かめると見立てが変わる (実測)。仕分けたセッションの解釈: `references/testing-time-and-order.md` の「テストどうしの漏れと実行順」節は、負荷の高いときだけ落ちるテストを前のテストの非同期処理の漏れと読んだ例を持つ。落ちた行から時間切れと順序の破れを見分ける手がかりは書いていない
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。React と Testing Library の試験で、DOM の変化を waitFor で待った直後に、useEffect の中で呼ばれる関数の回数を同期で数えると flake になる。DOM の反映と passive effect の間に観測できるすき間がある。手元では15回とも再現しなかったが、effect の中の呼び出しを setTimeout で30ms遅らせる変異で決定的に落ち (CI と同じ文言)、回数の確認も waitFor で待つ形で通った。直した試験が仕様を固定し続けることは、呼び出しそのものを外す変異で確かめた (実測)。仕分けたセッションの解釈: 親の項の、待ちの直後の検査で落ちたら待ち時間切れではなく順序の前提の破れと読む面と同じで、揺れる順序を変異で決定的に再現させた形
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-02)。決済の修正を staging のサンドボックスで経路ごとに確かめるため、一時 E2E spec を段ごとのテストに分け、GREP で1段ずつ回して段の間に DB の読み取りと外部 API の probe を当てた (実測)。段ごとのテストと状態ファイル (id だけを持つ JSON) の組み合わせは、ブラウザの手順の途中で外から観測を挟む確認に向いていた。経路の順序 (外部の状態が終わった後に probe を当て、その後で決済を進める) を崩さずに回せた (実測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-12)。Playwright の APIRequestContext (page.request) がローカルの TLS リバースプロキシ相手に一部だけ `socket hang up` になる原因を、ターミナルの pane の作り直し、プロキシの再起動、/etc/hosts の変更、Node の版の比較、Playwright の接続処理の写しで切り分けた (実測)。Node 24.24.0 (同じ日の22.24.0 / 26.15.0も同様と上流で報告) の http クライアントは、TLS の握手の途中で渡されたソケットを `hasPendingRead` で覗き、届いていた握手の応答を未読のデータと見て `socket hang up` で destroy する (nodejs/node#67606 由来、上流の報告 nodejs/node#68144 は open)。Playwright 1.62.1の APIRequestContext は自前の happy-eyeballs で TCP の connect 時点のソケットを agent に渡すので当たる。渡す直前の hasPendingRead が true の回だけ落ち、false に固定する変異で10/10通ることで因果まで確かめた (実測)。回避は、Playwright の request の代わりに Node の global fetch (undici) で投げること。undici はこの経路を通らず、同じ条件で1プロセス1要求20/20成功した (実測)。Playwright のテストは失敗のたびに worker プロセスを作り直すので、「プロセスの最初の要求だけ落ちる」不具合は後続のテストへ連鎖して6/6のように全部落ちて見える (実測)。報告者の提案: Playwright を使う E2E を持つリポジトリでは、Node 24.24.0 / 22.24.0 / 26.15.0以降で page.request や request fixture がローカルの TLS 相手に確率的に `socket hang up` になりうることを、上流の修正まで共有の知見として持つ。症状を見たら環境より先に Node の版と nodejs/node#68144 を疑う (実測)。仕分けたセッションの解釈: 同じ節の、本番のオリジンを横取りする項の子にある APIRequestContext が `context.route` を通らない件とは別の機構

### Playwright でスタイルと配置を測る

2026-10-31に仕分けた分で届いた。

- 数百ms の CSS アニメーションの存在を E2E で確かめるときは、開く操作と getAnimations() の数え上げを1回の evaluate の同期処理に収める。終わったアニメーションは消えるので、別の呼び出しで poll すると負荷次第で0件になる (実測。Firefox で40回に1回の失敗が、4ブラウザ×40回で全件緑になった)
- 同期処理で閉じて開き直すときは、間に getComputedStyle(el).display などでスタイルの再計算を挟む。挟まないと再計算がまとまって開き直しにならず、前回のアニメーションの残りを数えるだけになる (実測。500ms 待つ変異で、挟んだ版はガードを外すと赤になった)
- E2E で CSS 変数の解決後の色と比べたいときは、対象と同じ親の中に `style.color = "var(--x)"` のプローブの要素を足して computed の色を読み、すぐ消す。ライトとダークに自動で追従する (実測)
- CSS の値は正規表現で読む代わりに E2E で getComputedStyle を測ると、カスケードやメディアクエリの解決をブラウザに任せられる。テーマは「属性 × OS の配色」の組で状態を作り、AA を満たすかの検査ではダークの色の取り違えを捕まえられず、状態どうしの色の一致の検査だけが捕まえた (実測、変異で確認)
- Chromium はサポートしない CSS プロパティ (-webkit-touch-callout など) をパースの時点で捨てるので、computed style にも CSSOM にも現れない。ブラウザで確かめられないものだけは、宣言を見るユニットテストに残す (実測)
- 色や transform を測るとき、reduced-motion で transition を0.01ms にしても状態を変えた直後の computed style は前の値を返すことがあり、負荷時は描画を2回待っても残った。前の値が合格する値だと測り損ねても緑になるので、`transition: none !important` を差し込み、状態ごとに値が変わったことも対照として見る (実測)
- E2E で hover の色を測るときは、「hover の前後で色が変わったこと」を測る helper の中で確かめるようにした。平常時の色を読み、それがたまたま基準を満たして通る形を、hover の対象を足すたびに書き忘れることがなくなった (実測)
- ホバーの合図を「計算済みの背景色が乗せる前と違う」で pin したら、明るいテーマで地との差が各チャンネル3しかなく、目では見えないまま緑だった。下地に重ねた画素の差の大きさ (12以上) を明暗の両方で測る形に変えた (実測)
- color-mix() の計算済みの値は rgb() ではなく `color(srgb 0〜1 / a)` の形で返る (Chromium)。数値を正規表現で抜いて0〜255とみなすと片方のテーマだけ偶然通るので、canvas に下地と色を重ねて塗り、getImageData の画素で比べると書式に依存しない (実測)
- インライン SVG の表示属性に `stroke="var(--x)"` のように CSS 変数を書くと、ライトとダークのトークンの切り替えに追従する。Chromium / Firefox / WebKit の E2E で、computed の値が両モードで違うことを確かめた (実測)
- ページの上の余白を各ページの最初のブロックに書くと、狭い幅で縮める指定が1つのブロックにだけ足されてほかが取り残される。余白は全ページ共通のコンテナに1回だけ持たせ、E2E は「上の余白の合計がページ間で同じ」「狭い幅では小さい」を値を書き写さずに見る (実測。変異5種で赤)
- 下端をそろえる UI の調整では、行の箱ではなく文字の baseline を基準にし、ink の下端を canvas の measureText (actualBoundingBoxDescent) と inline-block の probe の baseline から実測して px を合わせた。行の箱の下端は行間で字から離れるので、flex の end ぞろえでは数px ずれる (実測)
- 見えないラベル (position: absolute で視覚的に隠すクラス) と見える文字をボタンの中で隣り合わせると、absolute のラベルの computed display が block になり、Chromium のアクセシブルネームの計算が前後に空白を入れる。HTML に空白を書かなくても「ラベル 本文」になり、空白を消す変異を入れても toHaveAccessibleName の検査は緑のままだった (実測)
- 見出しの横に置く小さな操作部品は、absolute で重ねるのではなく見出しより前の DOM に置いて float にすると、幅のしきい値を持たずに「並べば同じ行、並ばなければ見出しが下の行へ」を実現できる (実測。幅320の重なりの E2E が赤から緑になった)
- document.elementFromPoint で「上に何があるか」を判定する E2E は、対象が画面の外にあると null を返し、「隠れている」と同じ失敗に見える。判定の前に scrollIntoViewIfNeeded で対象を画面へ出し、画面に入るかは別のテストに任せた (実測)
- 報告者の提案: helper は null (画面の外) と「別の要素が上にある」を別の値で返し、切り分けを一度で済ませる
- ブラウザで見せた見本が Web フォントを読まずシステムのフォントで描かれ、本番より太く見えた。見本の段階から本番と同じフォントを読ませないと、見た目の合意がずれる (実測)
- 画面を操作する道具が無いセッションで、デスクトップアプリの UI 部品の見た目を確かめるため、開発用の vite dev server が配る ignore 済みのディレクトリにハーネスの HTML と TSX を置き、Playwright MCP の Chromium で開いて撮った。dev server 経由なら本物の CSS (グローバルのトークンと CSS Modules) で部品を描けて、getComputedStyle と elementFromPoint でフェードの色・pointer-events・クリックの当たり先まで実測できた (実測)。同じ部品を jsdom 上の fake の ResizeObserver で検証した側の pin の作り方は ISSUE-88 の INS-80
- scrollHeight と clientHeight は整数に丸められるので、1px の差を許容しないと「ちょうど収まる」文が誤判定されうる (推測。許容の有無は変異注入で pin 済み)
- 「CSS を404にすれば崩れて赤になる」という変異は、スタイルが無くても折り返すサイトでは赤にならない。`nosniff` で捨てられた CSS は CSP の違反にも出ない。CSS が当たっていることは `:root` のカスタムプロパティが空でないことの番兵で見る必要があった (実測)。変異が赤にならない型は ISSUE-88 の INS-8 と同じ (仕分けたセッションの解釈)
- CSS grid の列を既定の auto のままにすると、子に `word-break: keep-all` があって空白の無い日本語の長い文字列が入ったとき、その塊の min-content まで列が広がり、`overflow: hidden` の親で右端が切れる。`grid-template-columns: minmax(0, 1fr)` で止まる。空白を含む見本のデータでは再現しないので、テストの素材に空白の無い長い名前を入れておく (実測)。実機で見つけた崩れは、手元のヘッドレス WebKit を実機と同じ幅にして文言だけを差し替え、数値 (scrollWidth と要素の右端) で再現した (実測)。同じ報告で、再現の対照を「同じ長さの空白入り」にしたら、空白で折れた後の片方の塊だけで幅を超えていて、対照も同じく崩れた。対照は「この入力なら崩れない」ことを先に数値で確かめてから使う (実測)。dotfiles で確かめたこと (2026-11-11): グローバルの CLAUDE.md の観測のカテゴリは既に「対照側も同じだけ壊れる」と書いている

### ブラウザでレスポンシブと文字サイズを測る

2026-11-11に仕分けた分で届いた。chrome-devtools-mcp の evaluate_script で実ブラウザを測った報告で、Playwright の E2E で測る件は上の節にある。

- レスポンシブの棚卸しで、同じオリジンの iframe をビューポートと同じ大きさで重ね、1回の evaluate_script で複数の URL × 文字サイズ (html の font-size 100 / 125 / 150%) を順に測る方式を使った。ページを1つずつ開くより呼び出しが大幅に減る (実測)
- ブラウザの文字サイズ設定の再現に、html の font-size を % で上書きする方法を使った。html の font-size を指定していないサイトでは rem だけが伸び、px は伸びないので、デスクトップの文字サイズ設定と同じ挙動になる。iOS Safari の文字サイズや Android の表示サイズと同じかは未確認 (実測 / 推測)
- 「見えているか」の判定に display / visibility を使わず Element.checkVisibility() を使う。閉じた details の中身は描画されないのに getBoundingClientRect が非0を返し、display / visibility の判定では偽陽性になった (実測)。閉じた details の中身が getByRole の既定から外れる件は「React と E2E (Playwright)」節にある
- 文字のあふれは要素の枠の座標では見えない。button / a の scrollWidth と clientWidth を比べると拾える。150%のスクリーンショットで崩れに気づき、枠の座標は正常のままだった (実測)
- モバイルの emulation で fixed のボトムナビが切れて見えたとき、原因は画面の反対側の横あふれだった。1か所でも幅を超えると layout viewport が広がり (innerWidth / innerHeight が増える)、bottom: 0 の要素が表示領域の外へ押し出される。fixed 要素の崩れは先に documentElement.scrollWidth と幅を比べる (実測)
- 中のスクロール領域を持つ画面 (管理画面に多い) では window.scrollTo が効かないので、「最下部がナビに重なるか」を測る前に、overflow-y: auto でスクロールしている要素を突き止める (実測)
- coarse pointer の baseline (`:where(a){min-height:44px}`) は display: inline の a に効かない。computed の min-height は44px と出るのに高さは18px のまま。単独で置いたリンクが tap-target の baseline から漏れる。宣言を見る静的検査 (min-* の値の lint) では原理的に見えない (実測)
- 同じ class を button と a に付けると、baseline で44px に伸びたとき button は中身を上下中央に置き、a は置かないので文字が上に寄る (実測)
- iframe の中ではモバイルの「横にあふれると layout viewport が広がる」挙動が起きないので、その連鎖は上の iframe 方式では再現できない。横あふれの値で代わりに判定した (実測)
- 報告者の提案は、上の計測の手順 (checkVisibility、scrollWidth と clientWidth、中のスクロール領域の特定、横あふれと layout viewport の連鎖、iframe 方式の射程) を、ブラウザで実測する skill か参照ファイルにまとめること。次の棚卸しで同じ偽陽性を踏まない (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。文字サイズのような表示の設定が first paint 前のインラインスクリプトとマウント時の hook の2段で適用されていると、前段だけを一時的に差し替えても後段に上書きされる。後から勝つ側を差し替える (実測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-09)。画面の確認で、headless Chrome の `--screenshot` と Playwright のビューポート指定の両方でスマホ幅を撮った (実測)。headless Chrome の `--window-size=390,...` で撮ると右側が切れた。同じページを Playwright で幅390のビューポートにすると `scrollWidth` は390で、はみ出しは無かった。狭い幅の確認に headless Chrome のスクリーンショットだけを使うと、はみ出しと誤認しうる。原因 (最小の窓幅か) は切り分けていない (実測)。報告者の提案: スマホ幅の目視は Playwright などのビューポート指定で行い、headless Chrome の窓幅指定のスクリーンショットを根拠にしない。根拠は上の、headless Chrome の窓幅指定で右側が切れた件 (実測)。仕分けたセッションの解釈: この節の、fixed 要素の崩れは先に documentElement.scrollWidth と幅を比べる項は本当の横あふれを測る話で、こちらは撮影の道具の側が切って横あふれに見える形

### Cloudflare Turnstile の widget を測る

2026-11-13に仕分けた分で届いた。

- Cloudflare Turnstile の `appearance: 'interaction-only'` を、テスト用の sitekey 4種 (常に pass / 常に block / invisible / 強制 interactive) で、プローブページと実アプリの両方で測った (実測)。操作が要らないとき、widget の中身の高さは0px になる。iframe は closed shadow root の中に1x1で入るので、`querySelectorAll('iframe')` では0件になる。読み込みの証拠には、light DOM の `input[name="cf-turnstile-response"]` に値が入ったことが使える (実測、Chromium)。操作が要るときは約0.4秒で枠 (約71px) が出て、`before-interactive-callback` もほぼ同時に発火する。解いたあとも枠は縮まない。並びを決めるときは、枠があとから出て下の要素が押し下げられることを前提にする (実測)。interaction-only の Turnstile が block (error-callback) になっても、widget は何も表示しない。押せない理由はアプリ側で出す必要がある (実測)。仕分けたセッションの解釈: `querySelectorAll('iframe')` の0件は「widget が無い」と「closed shadow root の中にある」を区別しないので、読み込みの判定には使えない。自動操作のブラウザで Turnstile が検証を拒む件は「React と E2E (Playwright)」節に、cross-origin の iframe の中の文字を拾えない wait_for の件は「Playwright Test Agents とブラウザの MCP」節にある
- 2026-12-01の仕分けで、別のリポジトリから届いた (届いたのは2026-12-01)。本番のページのヘッダを手元で差し替えて CSP の変更を前倒しで試すため、Playwright の route で文書を受けて route.fetch と route.fulfill で返したら、ヘッダも本文も変えない対照でも Turnstile の確認が毎回失敗した (中継ありの3回は全部失敗、中継なしの2回は全部成功)。Turnstile を含むページの確認では文書の中継を使わず、実際に配信して確かめる (実測)
  - CSP が読み込みを止めるかどうか (securitypolicyviolation の有無) は、中継しても観測できた。中継しなくても、context.addInitScript と exposeBinding で違反を集めるだけで Turnstile の確認は同じく失敗した。中継も初期化スクリプトも使わずに違反を数えるには、goto の後に page.evaluate でリスナーを足して window の配列へ積み、拒まれるはずの代入を1回入れて拾えることを対照にした (実測)
  - 仕分けたセッションの解釈: 「React と E2E (Playwright)」節の、自動操作のブラウザで Turnstile が検証を拒む項とは別の条件で、こちらは自動操作のブラウザのまま中継や初期化スクリプトを足したときだけ失敗し、足さないと成功した。「SVG と CSP の検査」節の、addInitScript で securitypolicyviolation を聞く項と route.fulfill の応答の CSP を Chromium がそのまま適用する子は、Turnstile に触れていない。同じ節の、第三者の iframe (bot 対策の widget など) を埋め込んだページで、自分の文書の securitypolicyviolation をページのスクリプトより先に仕掛けた収集で数えた項は、仕掛けた方法と widget の確認が通ったかを書いていない。先に仕掛ける形とこの項の失敗の関係は確かめられていない
  - 仕分けたセッションの解釈: 上の子の、goto の後に足すリスナーは、ページのスクリプトより先に仕掛けないので、読み込みの途中で起きた違反は拾えない (推定)

### SVG と CSP の検査

2026-10-31に仕分けた分で届いた。

- 同一オリジンで配信する SVG を正規表現の文字列検査で守るときは、DOCTYPE の内部サブセットを ENTITY だけでなく ATTLIST・ELEMENT・NOTATION まで拒否する。ATTLIST の属性の既定値で要素に書かずに onload を付けられ、WebKit で実際に動いた (実測、Playwright の WebKit)
- `<!DOCTYPE[^>]*>` で DOCTYPE を読み飛ばすと、XML ではシステム識別子の引用符の中に > を書けるので、内部サブセットをコメントに見せかけられる。DOCTYPE は許可する形の許可リストで読み飛ばす (実測)
- SVG の href と CSS の url() は拒否リストではなく許可リスト (#id と特定の data:image だけ) で検査すると、符号化は自然に落ちる。そのうえで数値文字参照、CSS のエスケープ、url( を含まない外部読み込み (image-set) は別に拒否が要った (実測。段階ごとのレビューで見つけてテストで固定した)
- CSP が style-src 'self' のページでは、page.addStyleTag で差し込んだスタイルがインラインの style 要素として違反で弾かれる (Firefox で確認)。CSP の側は緩めず、構築可能なスタイルシートを document.adoptedStyleSheets へ足すと違反にならず、transition の停止も効いた (実測)
  - 2026-11-11の仕分けで、別のリポジトリから同じ型の報告が届いた。CSP のあるページへ Playwright の addStyleTag で実験用のスタイルを差し込むと CSP に拒まれ、element.style (CSSOM) で当てると通った (実測)
- Playwright の E2E で CSP の違反を検査するには、fixture の addInitScript で document の securitypolicyviolation を聞き、console.error として出し直すのが効いた。インラインスクリプトのハッシュを1文字ずらす変異で、該当のテストが赤になった (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ型の報告が届いた。`route.fulfill` で返した応答のヘッダーの CSP を Chromium はそのまま適用し、`context.addInitScript` の `securitypolicyviolation` リスナーは script-src が厳しい CSP の下でも動く。インラインの style 属性の違反を拾えた (実測)
- CSP の違反を console の文言で数える E2E は、ブラウザごとに文言が違う (Chromium と WebKit で共通なのは Content Security Policy の語だけ)。WebKit を足すときは、対照を当てて空振りしないことを確かめる (実測)
- CSP を Report-Only で配信していると、Chromium は違反を console に info で出すだけで、error と warning を数える console の検査には入らない。ヘッダを付けただけでは、違反を見ているつもりで見ていない緑になる (実測)
- 第三者の iframe (bot 対策の widget など) を埋め込んだページでは、console の CSP の違反が iframe 自身の CSP であることがある。違反が名指しした指示の値を自分の CSP と突き合わせ、自分の文書の securitypolicyviolation をページのスクリプトより先に仕掛けた収集で数えると、取り違えずに判定できた (実測)
- CSP の report-uri / Reporting-Endpoints の宛先を相対のパスにすると、Chromium は応答の URL を基準に解決して https の宛先として登録し、本番で報告が届いた。ビルドした設定が本番の origin を持たずに済む (実測)
- 本番の CSP の違反の報告がブラウザから届くかは、Playwright の CDP セッションで Reporting API のイベント (Network.enableReportingApi、reportingApiReportAdded / Updated、reportingApiEndpointsChangedForOrigin) を受けて確かめられ、報告の本文、宛先の登録、送信の結果 (Queued → Pending → Success) が見える。報告の送信はページのネットワークの一覧に出ないので、DevTools の画面では確かめられない (実測)
- Reporting API の報告は数十秒まとめてから送られるので、違反を起こした直後にタブの context を閉じると、報告は送られずに消える (実測)
- インラインの `style="width:2000px"` で作ったはみ出しの対照は、厳しい CSP の下では style が消されてはみ出さない。属性で幅を出す `canvas` を使う (実測)
- CSP の違反の報告で disposition が欠けていたら WebKit (Safari 系) の report-uri の形と読める。止めたもの (blocked) と出所 (source-file のスキーム) を別の列で並べると、「http で開かれたページへの外からのインラインの差し込み」まで読み分けられた (実測)。この節の、report-uri の宛先を相対のパスにする項と、Reporting API の報告を CDP で受ける項は Chromium の側
- 2026-11-23の仕分けで、別のリポジトリから届いた。Permissions-Policy に browsing-topics=() を並べたままだと、Chromium 159 (Playwright 1.65.1の159.0.8154.6) は知らない機能として console に warning を出す。console の warning を数える E2E はほぼ全件が落ちる。本番の Chrome 159の利用者の console にも出る。Topics を断るために同じ指定を入れている他のサイトでも同じことが起きる (実測)。報告者の提案は、Permissions-Policy に browsing-topics を書いている他のリポジトリを洗い出し、外すかを決めること (実測)

### SVG とデザインツールの書き出し

2026-10-31に仕分けた分で届いた。

- デザインツールが書き出した SVG は文字の位置を計算済みの座標で持つので、文言を変えるとずれる。`text-anchor="middle"` で書き、`qlmanage -t -s <px> -o <dir> <file.svg>` で PNG にして重なりを目で確かめた (実測)
- デザインツールの書き出しを受け取る検査器は、許可リストを決め打ちで広げず、実物の書き出しで止まってから広げる。新しい版の Affinity は SVG に旧版とは別の名前空間を書き、許可リストがそこで止めて初めて分かった (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ方向の報告者の提案が届いた。デザインツールの書き出しを入力にする機能では、仕様を固める前に実物の書き出しを1枚もらい、その特徴を持つ小さな見本で契約テストを作る、という手順をガイドに入れる。根拠は Affinity の新しい版の書き出しの項 (実測)
- Affinity の SVG の書き出しは、ドキュメントの DPI が72でないと viewBox が DPI/72倍になり、アートボードの位置が小数だと viewBox の幅が切り上がって1px ずれる。72DPI で整数の位置と寸法にすると、viewBox が設計どおりの整数になる (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ型の報告が届いた。書類の DPI が72でないと座標は72DPI 換算の小数で出るのに viewBox だけが整数へ丸められ、縦横の比がずれる。HTML に埋め込んで大きさを固定すると、既定の preserveAspectRatio で縮んで中央に置かれ、縁に塗られない帯が出る。書類を72DPI にすると viewBox が整数のピクセルで出て、比のずれが起きない (実測)。報告者の提案は、デザインツールの書き出しを素材として取り込むリポジトリでは、アートボードの縦横の比 (viewBox) を撮る直前に検査すること。縁の帯はエラーにならず、目で見るまで気づけない (実測)
- maskable アイコンの安全域は SVG の getBBox では測れない (線幅の外側の半分が抜ける)。パスの上の点を getPointAtLength で刻み、線幅の半分を足して中心からの最大距離を測った (実測)
- 新しい版の Affinity (名前空間が https://www.affinity.studio/ のもの) の SVG の書き出しを平らな形だと仮定すると外れ、座標の読み取りを自前で書く前提は崩れる (実測)。実際は次のようになる
  - レイヤー名はグループの id になり、空白はハイフンに置き換わる。元の名前は affinity:id に残る
  - 変形は matrix の入れ子のまま残り、縦横の比の違う拡大もかかる
  - 文字は行ごとに別の text に分かれ、字間の調整で tspan にも割れる
  - フォントは PostScript 名と家族名の両方で指定される
- Affinity は font-family の先頭に太さ別の PostScript 名 (Geist-Bold など) を書く。可変フォントを同梱するなら、太さ別の名前を全部同じファイルの @font-face に結び付ければ、書き出しをそのまま使える (実測)
- Affinity は tspan ごとの letter-spacing でカーニングを焼き込む。ブラウザのカーニングは tspan の境目をまたいで効かないので二重には掛からず、tspan を外してブラウザのカーニングに任せても、文字の幅の差は1px 未満だった (実測)
- Affinity でシンボル化した図形を縮めると、線の太さは既定では縮まない。線の設定でオブジェクトと一緒に拡大縮小させると、比率どおりの太さで書き出される (書き出しの stroke-width が縮小率に一致した) (実測)
- テンプレートの座標は自前で解析せず、Chromium に描かせてから getBoundingClientRect と getScreenCTM で測る設計にした。入れ子の matrix をブラウザが解いた結果だけを使えば済む (推測。設計の段階で、実装はまだ)
- ビルドで画像を撮るとき、サブセットのフォントに無い文字が OS のフォントで黙って描かれるのを、Chromium の DevTools Protocol の CSS.getPlatformFontsForNode で捕まえた。isCustomFont が false で glyphCount が0より大きい項目があれば失敗にする。SVG の text と HTML の要素のどちらでも返る (実測)
- 書き出しの掃除が見た目を変えていないかは、元と掃除後を同じ条件で撮り、文字を隠した版と隠さない版の2通りで画素の差を数えると切り分けられる。図形の差が0なら、差は文字の組み方だけにあると言える (実測)
- ロゴを空の四角 (プレースホルダ) の範囲へビルドで描き込む構成では、ロゴの外側のタイルが置き先の背景と同じ色だと、見える形が四角より小さくなる (その報告では約78%)。デザインツールで四角に合わせて並べても、見た目はずれる。デザインツール側でロゴの見本を四角に重ねて配置し、コミットするテンプレートからは見本を外して四角だけを残すと、元のデータを1つに保ったまま見た目どおりに並ぶ。症状は、ビルドした画像で見えている画素の範囲を測ると切り分けられる (実測)
- `<img>` で読み込む SVG を、サイトのダークテーマに対応させたいとき、SVG の一番下にライトの surface と border の色で不透明な板を1枚敷くと、どちらのテーマでも読めた。`<img>` の中の SVG には、ページの `data-theme` も、CSS の変数も届かない。SVG の中に prefers-color-scheme を書く手もあるが、それは OS の設定に従うだけで、サイトのテーマ切り替えボタンとは食い違う (実測: ヘッドレス Chromium で描画して確かめた)。報告者の提案は、フロントエンドの規約に「`<img>` で読み込む SVG やアイコンはページのテーマを継承しないので、ダークテーマで読めるかを確かめる」という観点を足すこと (実測)

### Playwright Test Agents とブラウザの MCP

2026-10-31に仕分けた分で届いた。

- Playwright Test Agents の Generator を直列に回したとき、2本目以降で setup が webServer のポートの使用中で失敗し、Generator は記録せず計画から静的にテストを書いて written=true を返した。ポートを握っていたのは MCP サーバ自身が起動して残した preview だった (実測。原因は未特定で再現していない)
  - 2026-11-15の仕分けで、別のリポジトリから同じ型の報告が届いた。Playwright Test の MCP (Test Agents の generator) は、agent のために立てた webServer (vite preview) を agent が終わっても残し、次の `playwright test` が「ポートが使用中」で止まった。親のプロセスをたどって MCP の run-test の子だと確かめ、その preview の PID だけを止めた (実測)。報告者の提案: Playwright Test Agents の手順に、generator や healer を使ったあとは webServer のポートが残っていないか確かめる、を足す (実測)
- Planner の観測 (ロケータ、想定外の挙動の列挙) は質が高い。Generator は1ファイル1テストの制約があって表で回すテストは手でまとめ直す前提になり、written=true は記録して書いたことを意味しないので notes を読んで確かめる (実測)
- 報告者の提案: Generator への brief に、notes を確かめる手順を入れる
- Planner / Generator / Healer は MCP サーバ1つ (ブラウザ1つ、webServer 1つ) を共有するので、並列に回すと setup が奪い合う。Workflow でも直列にする (直列で回した結果だけが実測。並列の奪い合いは推測)
- planner で browser_run_code_unsafe から新しい browser context を作ると、直後から全ツールが MCP backend is not initialized を返して止まった。同じページでログアウトしてログインし直すと最後まで探索でき、落ちたら setup_page を呼び直すと復帰する (実測)
- 報告者の提案: references/testing.md の E2E の生成の手順に追記する
- Test Agents の MCP サーバが起こした webServer がポートを握っているときは、同じ MCP の test_run で回すと既存の webServer を使って通せ、実行したテストの ID の集合も出力に出るので ID で pin できる。または /mcp で MCP を切ってから正規の入口で回す (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ型の報告が届いた。Test Agents の MCP は generator の終了後も E2E 用の dev server を握ったまま残し、`reuseExistingServer: false` と `--strictPort` の構成では次の `playwright test` が起動できない。MCP の親プロセスとポートを確かめてから止める必要があった (実測)。報告者の提案は、Test Agents を使った後は `playwright test` の前にテスト用のポートを確かめる手順を足すこと (実測)
  - 2026-11-15の仕分けで、別のリポジトリから同じ型の報告が届いた。Generator (playwright-test MCP) が雛形の spec を開くと、MCP サーバーが playwright.config の webServer (アプリの dev サーバー) を立てたまま残す。reuseExistingServer: false の設定だと、その後の CLI での E2E が「port is already used」で起動できない。Generator はシェルを持たないので書いた spec を自分で実行できず、実行は呼び出し側が要る (実測)
- planner の計画ファイル (planner_save_plan) は既定でリポジトリ直下の specs/ に未追跡で置かれるので、コミットの前に移さないと混入する (実測)
- planner / generator に実画面の文言を推測と区別して報告させると、UX の欠陥 (無効化された利用者に通信失敗の汎用画面が出る) を探索の段階で見つけられた。generator は Bash を持たないので、テストの実行はコントローラ側が要る (実測)
  - 2026-11-10の仕分けで、別のリポジトリから generator の報告が届いた。実物のアプリを探索して locator を選ぶので役に立つが、探索した画面の構造のまま書くので、同じ文字列が画面に2か所ある箇所で strict mode の違反になりやすく、実行前のレビューで2件見つかった。shell が無いので自分では実行できず、型エラーも実行もコントローラが確かめる必要がある (実測)
  - 2026-11-11の仕分けで、2つのリポジトリから同じ型の報告が届いた。1つは、playwright-test-generator を Workflow の agentType として使い、バグを再現する e2e の初版を書けたが、この環境ではテストを実行する道具を持たず、赤の確認は後続の agent に回す必要があった。生成物の待ち方 (正規表現の .+) が既存の作法より緩く、統合のときに直した (実測)。もう1つは、公式 Playwright Test Agents の generator には shell が無く、書いたテストを1回も走らせずに返すので、コントローラが毎回 `playwright test` を回し、赤は healer に渡す流れにすると回った。generator は古いビルドの画面を見て書くので、ブランチの HEAD で焼いたビルドで通すまで、仕様の変更との食い違いは見えない (実測)。同じ報告で、planner や generator などの Test Agents には Write の道具も無いので、報告ファイルの書き出しを求めず、返事の本文で受け取るようにした (実測)。dotfiles で確かめたこと (2026-11-11): `references/testing.md` は Planner / Generator / Healer で作成すると書くだけで、generator がテストを実行しないことや Write を持たないことには触れていない
  - 2026-11-27の仕分けで、別のリポジトリから届いた (届いたのは2026-11-26)。generator が生成したテストは、保存の完了を「同期待ちを示す表示が消えたこと」で待っていた。その表示は同期待ちの間だけ出るので、書き込みが積まれる前でも通る。再読み込みの後の値も localStorage から戻りうる。generator 自身が報告したので、DB の poll と、localStorage の空の新しいコンテキストでの再読み込みに直させた (実測)。仕分けたセッションの解釈: この項の子の、生成物の待ち方 (正規表現の .+) が既存の作法より緩い件と同じく generator の待ち方の緩さで、こちらは不在を待つ条件が処理の前から成り立っている形
- chrome-devtools の MCP は、同じプロファイルのブラウザが他で動いていると起動できない。別の MCP のブラウザへ切り替えて回避した (実測)
- セッションの途中で作った .mcp.json のサーバーは /mcp に出てこなかった (実測)。プロジェクトの MCP サーバーは起動時にしか読まれない様子で、Playwright Test Agents を使うにはセッションの再起動が要る (推測)。MCP の要らない配線を先に WIP コミットしてから再起動すると、待ちが無駄にならない。報告者の提案は、`references/testing.md` の「E2E の生成」に再起動の要否を足すこと
  - 2026-11-11の仕分けで、別のリポジトリから同じ症状の別の原因が届いた。プロジェクトの `.mcp.json` にある MCP サーバが ToolSearch にも `/mcp` の一覧にも出なかった原因は、リポジトリの `.claude/settings.local.json` の `disabledMcpjsonServers` に名前が入っていたことだった。設定の各スコープ (user の settings.json、`~/.claude.json` のプロジェクトの項目、リポジトリの `.claude/settings*.json`) を順に grep して見つけ、`~/.claude.json` の側の同名のリストは空だった。項目を消して `/mcp` から reconnect したら、ツールが出てきた (実測)。設定ファイルの `disabledMcpjsonServers` に入ったサーバは `/mcp` の一覧に出ないので、そこから有効にできなかった。`~/.claude.json` の側の無効化とは扱いが違う (実測)。報告者の提案は、リポジトリへ配る settings.local.json のテンプレートに `disabledMcpjsonServers` が入っていないかを確かめ、入れるなら「`/mcp` に出なくなる」ことを手順書に添えること (推測)。テンプレートから settings.local.json を配置する手順の扱いは ISSUE-140 のタスクが持つ。dotfiles で確かめたこと (2026-11-11): この項を足す前の worktree の全体で `disabledMcpjsonServers` は0件で、追跡下に settings.local.json のファイルは無かった
- `init-agents --loop=claude` が書き出す .mcp.json は `npx playwright run-test-mcp-server` で起動し、seed と specs/ もリポジトリのルートに置かれた (実測)。報告者の提案は、npx を禁じている環境では pnpm exec に直す手順を足すこと。specs/ の扱いは上の planner の計画ファイルの項と同じ
  - 2026-11-10の仕分けで、別のリポジトリから同じ型の報告が届いた。`testDir` がある状態で回すと seed はその中に作られる。生成される `.mcp.json` は `npx` で起動し、macOS では既定で headed、生成物は末尾の改行を持たない。generator の定義は seed のパスを `tests/seed.spec.ts` と決め打ちし、healer の定義は頑固なテストに `test.fixme()` を付けろと指示する。エージェント定義と MCP サーバーはセッションの起動時にしか読まれないので、取り付けた後に再起動が要る (実測)。上の再起動の要否の項 (推測) と Healer の定義の項 (ドキュメントのみ) と同じ点について、こちらは実測の札で届いた。報告者の提案は、E2E の生成の手順に、`page.request` 系が route を迂回すること、横取りで返すときは `--host-resolver-rules` で名前解決を潰すこと、Test Agents の生成物の `npx` と headed と `test.fixme()` の扱いを書き足すこと (実測)。前の2点の中身は「React と E2E (Playwright)」節の本番のオリジンを横取りする項にある
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-07)。Playwright Test Agents の `init-agents --loop=claude` (1.65.1) を、git archive で作った写しで回して生成物と既存ファイルへの影響を測った (実測)。init-agents の挙動は写しで回して初めて見えた: playwright.config の読み込みで環境変数が要る設定だと生成の時点で落ちる、cwd の .mcp.json を丸ごと書き直して他の MCP サーバーの設定を消す、specs/README.md を置く。手で .mcp.json を直す手順のままだと他のサーバーの設定が黙って消える (実測)。報告者の提案: 外部の CLI が cwd に書く生成物で既存のファイルを上書きするときは、退避と復元で巻き戻すより、空の一時ディレクトリを cwd にして回し、要るものだけを写して本物は最後に1回だけ書く形を既定にする。trap・退避・割り込みのテストが要らなくなる (レビューの提案。playwright 1.65.1の init-agents が書き先を cwd から決めることはレビュアーがソースで確かめた。適用はまだ)。仕分けたセッションの解釈 (推測を含む): 親の項の提案 (生成された .mcp.json の npx を pnpm exec に直す) は生成の後に手で直す手順で、この報告によれば、その前の生成の段で既存の .mcp.json の他のサーバーの設定が消えている
- 生成された Healer の定義に「直せなければ test.fixme() にして skip する」とある。失敗を緑に見せる経路なので、brief で禁止し、実行されたテストの ID の集合で skip が無いことを確かめる必要がある (ドキュメントのみ。生成された定義を読んだだけ)
- Playwright MCP はカレントのリポジトリ直下に `.playwright-mcp/` (snapshot の yml と console のログ) を作り、多くのリポジトリの .gitignore には載っていない。放置すると誤コミットの種になるので、使い終わったら消すか ignore に足す (実測)。報告者の提案は、グローバルの gitignore に `.playwright-mcp/` を足すこと。仕分けたセッションの解釈: 上の planner の `specs/` と同じ型の混入
  - dotfiles で確かめたこと (2026-11-04): グローバルの gitignore (`home/.config/git/.gitignore_global`、15行) に `playwright` と `mcp` を含む行は0件だった
- claude-in-chrome は CodeSandbox の Preview の確認に使えた。初回は「proceed to preview」の確認画面が出るのでクリックが要る。コンソールの記録は呼んだ時点から始まるので、読む前に一度再読み込みしないと「0件」が「見ていない」と区別できない (実測)
- ブラウザの MCP の wait_for について2つの報告が届いた。1つは (どの MCP の wait_for かは原文に書かれていない)、Turnstile のような cross-origin の iframe の中の文字を拾えず、タイムアウトした (実測)。もう1つは chrome-devtools-mcp の wait_for で、待ちが解けるとページ全体のスナップショットを返すので、大きな一覧のある画面では出力の上限を超えた。要るところだけを evaluate_script で抜き出すほうが確実だった (実測)。自動操作のブラウザで Turnstile が検証を拒む件は「React と E2E (Playwright)」節にある
- chrome-devtools-mcp の evaluate_script の filePath で大きな JSON をファイルへ書き出し、uv の使い捨て python で整形して読むと、会話に生の出力を流さずに済む。ファイルの中身は json の言語名つきのコードフェンス (バッククォート3つ) で包まれているので、読む側で剥がす必要がある (実測)。take_screenshot の filePath が workspace roots の外を拒む件は ISSUE-123 にある
- chrome-devtools-mcp の emulate の networkConditions Offline では、supabase-js の要求は即座ではなく数秒後に失敗として返った。失敗の表示を確かめるときは、待ちを長めに取る (実測)
- playwright-test の MCP の `browser_run_code_unsafe` の中の相対パスは、MCP のサーバの cwd (Playwright の package) から解決され、screenshot が想定外の場所に落ちた。絶対パスで書く (実測)
- 公式 Playwright Test Agents の planner を CDP 越しの WebView2 で使うと、探索を歩いて計画を書く過程で、計画以外の所見も拾った。ただ `browser_run_code_unsafe` で時間制限の無い待ちを書くと30分固まるので、brief で `setDefaultTimeout` などの上限を求めるのがよい (実測)。WebView2 へ Playwright を CDP でつなぐ経路は「Tauri と WebView2」節にある
- 2026-11-27の仕分けで、別のリポジトリから届いた (届いたのは2026-11-26)。Playwright Test Agents の generator で、seed の auth.setup の1件 (画面からのログイン) が1回だけ5秒の待ちで落ちた。同じ seed を playwright test で回すと緑で、generator の再試行でも通った。Vite の起動直後の一過性と見ている (原因は未確定。推測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-07)。.mcp.json に接続先の値を書かず、MCP サーバーの command をリポジトリのスクリプトにして起動のたびに接続先を確かめて環境変数で渡す形にした。スクリプトは exec の前に stdout へ何も出さない (MCP の stdio を汚さない)。initialize を1通流して1行目が JSON-RPC の応答であることで live smoke した (実測)

### GitHub Actions と Node の版

- `workflow_run` で起動した run の actions/checkout (ref 指定なし) は、トリガーした run の sha ではなく実行時点の default branch の先端を fetch する。workflow_dispatch はブランチを checkout する。checkout step のログの fetch 行と rev-parse 行で確かめられる (実測)
  - 続報 (2026-10-31の仕分け、実測): この経路では配信中のタグとずれるので、本番の検査は checkout ではなく応答から期待値を導く。ハッシュの元を配信されるバイト列にすると、本番の値を本番の応答だけで検算できる
- actions/setup-node に `node-version-file` で範囲 (`24.x`) を渡し `check-latest` を付けないと、ランナーのツールキャッシュにある版で満たされ最新のパッチは入らない。同じ run の中でもジョブごとに 24.21.0 と 24.22.0 に分かれた。下限付きの範囲 (`>=24.22.1 <25`) なら check-latest 無しで修正版へ届き、全ジョブのログに `Attempting to download >=24.22.1 <25` と `node: v24.22.1` が出た (実測)
  - 続報 (2026-10-31の仕分け、実測): 別のリポジトリでは devEngines.runtime を範囲ではなく exact の版にし、CI の setup-node は `node-version-file: package.json` で読む形にして、Node の版の literal を1箇所にした。範囲だと、lockfile が固定した runtime とツールキャッシュの最新がずれる (範囲の扱いは実測とソースの読み)
- 下限の検査は setup-node の直後に置き、「setup-node を持つ job ⇒ 直後のステップが検査」の含意と、ファイル全体の setup-node の出現数が列挙と一致することの2本でテストに pin すると、job の追加や書き方の揺れでも穴が空かない (実測。変異8種がすべて赤)
- setup-node 7.1.0 から `node-version-file` に mise.toml を渡せる (ドキュメントのみ)
- 手元の Node は、グローバルの mise 設定を変えずに `mise exec node@<版> -- <コマンド>` で切り替えて lint / test / build を回せる (実測)
- Vercel CLI の engines.node の解釈は `>=24.22.1 <25` でも `24.x` と同じく 24.x に解決され、警告もエラーも出ない (実測)
- pnpm (12系) は root の package.json の engines.node を満たさない Node でも、run / install とも警告なしに通る。手元での版の強制は効かず、CI 側の検査が唯一の強制になる (実測)
  - 2026-11-15の仕分けで、別のリポジトリから同じ報告が届いた。engines.node の下限を上げても、下限未満の Node で `pnpm run <script>` は engine の警告なしに rc 0 で通る (pnpm 12、実測)
- 毎日の定期チェックの workflow では、前提のステップを checkout の直後に置き、その後ろの検査をすべて `if: always()` にそろえると、1つが落ちても残りの検知が止まらない。集約のステップは、内訳が空でも job が赤なら「正常」と言わずに1行残す (実測。変異16種がすべて赤)
- sparse-checkout で必要なファイルだけ取り出す workflow は、テストでもその一覧のファイルだけを一時ディレクトリへ写してステップを走らせると、取り出し漏れ (毎朝の偽の赤) をマージ前に捕まえられる (実測)
- 報告者の提案: setup-node にメジャーだけの範囲を渡しているリポジトリは、パッチが runner イメージ任せになっている。各リポジトリの CI ログで掴んだ版を数えてから、下限付きの範囲か check-latest を検討する (推測)
- node の版を `.node-version` へ寄せて CI と mise で共有する報告と、その mise の設定は ISSUE-136 に置いた
- Draft PR を作った直後は、作成の run が立ったのを見てから Ready にすると、Ready の run が取り消されずに残った (実測)
- required check を Draft では意図的に failure にする設計 (skipped を満たされた扱いにしない安全弁) のまま Draft で作ってすぐ Ready にすると、CI の節約は起きず、赤の通知だけが PR ごとに鳴った。preflight が緑なら Draft を挟まず Ready で作る運用へ変えた (実測。直近60件の failure 21件の大半が設計上の赤)
- setup-node の自動キャッシュは packageManager が npm のときだけ有効で pnpm では無効だが、権限の強いジョブでは `package-manager-cache: false` の明示が README で推奨されている (ドキュメントのみ。README の記述)
- `on.push.branches: ["*"]` は glob の星が / を跨がないので、feat/... のようなブランチでは一度も走らない。全ブランチなら星2つの glob にする (実測。実行の記録が0件)
- 「デプロイは main からのみ」は workflow の if では守れない (workflow_dispatch は起動したブランチ側の YAML を走らせる)。environment のブランチのポリシーを main だけにし、シークレットを environment secrets へ移すと、別のブランチからの起動はステップ0で「Branch is not allowed to deploy」と拒否された (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ手当ての報告が届いた。CI が secret manager を読むトークンを、どのブランチの workflow からも読めるリポジトリの secret から、branch policy (main だけ) 付きの GitHub environment の secret へ移した。環境ごとに別のトークンにし、名前も環境ごとに変えた (実測)。名前を分ける理由と配線の pin は、この節の後ろの「secret の配線」の項にある
  - 2026-11-10の仕分けで、別のリポジトリから live の確認の報告が届いた。Environment のブランチ制限の live の確認は費用がほぼ掛からない。拒否された job は step が1つも走らず、job の check-run の annotation に「Branch ... is not allowed to deploy to ... due to environment protection rules」が出るので、それを読めば拒否の理由まで確かめられる。feature のブランチから拒否され、main から通ることを live で確かめた (実測)
  - 2026-11-10の仕分けで、別のリポジトリから移す順序の報告が届いた。デプロイ用の secret をリポジトリの secret から main に絞った Environment の secret へ移し、順序は Environment へ入れる → 配信元ブランチを絞る → リポジトリ側を消す → マージの deploy で実測、とした。同名の secret は Environment 側が勝つので、リポジトリ側を残したままの緑は Environment 側の正しさの証拠にならない (実測は deploy 待ち)。同じ報告で、ブランチ保護も ruleset も無いリポジトリで配信元ブランチを絞るときに `protected_branches: true` を選ぶと許可が0本になるので、`custom_branch_policies: true` と名前の policy で main を指す (ドキュメントのみ)
  - 2026-11-10の仕分けで、別のリポジトリからテストで縛る向きの報告が届いた。secret を Environment へ移すときは「secret を読む job ⇔ environment を持つ job」を両方向でテストに縛る。逆向き (読まない job に environment を付ける) も赤にするのは、environment を付けた job は OIDC token の sub が environment の形に変わり、クラウドの WIF の attribute condition から外れて配信などが黙って止まるため。読む job の集合は件数でなく job ID の集合で pin した。変異3種で赤、コメントにだけ名前がある対照で緑 (実測)
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。workflow_dispatch の input で checkout の ref を選べる workflow は、Environment の deployment policy が dispatch した ref (main) しか見ないので、PR を経ないコードが secret のある job で走る。旧タグに残った同じ定義からも dispatch できるので、リポジトリの中の修正だけでは閉じない (ドキュメントのみ)。仕分けたセッションの解釈: 親の項の、environment のブランチのポリシーを main だけにする手当ての穴にあたる。ポリシーが見るのは dispatch した ref で、checkout する ref ではない
- リリースをタグ駆動にして2種類の成果物をタグの接頭辞で分け、タグは任意のコミットに打てるので CI で `git merge-base --is-ancestor <tag>^{commit} origin/main` を検査し (fetch-depth: 0)、environment のデプロイの許可は tag のパターンだけにした。tag の ruleset は管理者が bypass できるので、immutable releases を足した (実測。タグの push だけでデプロイと Release の作成まで通った)
- tag の push で動く workflow は tag が指すコミットの workflow ファイルを使うので、main で直しても既存の tag の再実行では直らず、tag を打ち直す必要がある。immutable releases を ON にするとそれもできないので、正しく打ち直した後に ON にする (実測)
- strict な required check の下では、squash 後の main のツリーが、マージゲートが緑の PR の head のツリーとハッシュで一致した。main の push で CI を回さない構成でも、main が検証済みであることを確かめられる (実測)
  - 2026-11-13の仕分けで、別のリポジトリから同じ一致を別の用途に使った報告が届いた。squash マージで先に入った PR の上に積んだブランチを、`git rebase --onto origin/main <元の PR の HEAD>` で載せ替えた (実測)。載せ替えの前に、main のツリーのハッシュと元の PR の HEAD のツリーのハッシュ (`git rev-parse <rev>^{tree}`) を比べると、一致していれば載せ替えても作業ツリーが1バイトも変わらないと言い切れる。並列のレビュー agent が作業ツリーを読んでいる最中でも、安全に載せ替えられた (実測)。同じまとめにあった、push 済みのブランチを main へ寄せた後の force push が auto mode に止められた件は ISSUE-133 の「Claude Code の auto mode と権限」節に置いた
- GitHub Actions を SHA でピン留めしている依存の更新の PR は、`git/ref/tags/<tag>` でタグが PR の SHA を指すことと、`compare/<旧>...<新>` で変わったファイルが自分の使う部分に触れていないことを確かめると、コメントの版ではなく実際に効く SHA を検証できる (実測)
- 長く放置したあと、Dependabot の Actions の更新3本を1本のブランチにまとめて取り込み、CI の実行を1回に抑えた (実測)
- ubuntu-latest の移行の告知は、移行がリポジトリに届く前から run に出続ける。実際の OS は Set up job のログの Image: の行で分かるので、直近の run を数えてから版を判断する (実測。告知の開始から9日後でも40本すべて旧イメージ)
  - 2026-11-10の仕分けで、別のリポジトリから、`ubuntu-latest` は2026-10-19から Ubuntu 26へ順に移る (actions/runner-images#14748、deploy の run の notice で告知) という報告が届いた。報告者の提案は、`runs-on: ubuntu-latest` のリポジトリは、Playwright の `install-deps` のように OS のパッケージ名に依存する step が移行の日に落ちうるので、版を1か所で明示して先に26.04で確かめるのを棚卸しに入れること (ドキュメントのみ)。同じ報告で、Ubuntu 26.04には sudo (1.9.17、`/usr/bin/sudo.ws`) と sudo-rs が両方入り、コンテナの既定の `/usr/bin/sudo` は alternatives で sudo-rs を指す。GitHub の runner の readme の sudo の版はパッケージの版で、どちらが `/usr/bin/sudo` かまでは読めない (実測 / ドキュメント)
  - 2026-12-02の仕分けで、別のリポジトリから届いた (届いたのは2026-12-01)。gh-token-shim 経由で Actions の jobs API が404になる環境で、job の runner の種類は `gh run view --job <id> --log` の Set up job の行 (`Image:`) から読めた (実測)。仕分けたセッションの解釈: 親の項と同じ行を、API で読めないときの代わりの読み口に使った形。404の件そのものは ISSUE-147 の「配置して確かめたこと」節に置いた
- WarpBuild のランナーは、GitHub App の対象に repo を足し、ランナーのラベルを variable で切り替えれば使えた。job のログの「Runner name」と prehook の行で、どのランナーで走ったかを示せる (実測)
- workflow_dispatch だけで動く workflow は、merge の前に誰も YAML を検証しない。存在しない job を `needs` に書くと dispatch の時点で workflow ごと拒否され、if や run に残った `needs.<消した job>.*` は空文字として黙って評価される。job を消す変更は、参照先の実在を pytest などで pin しないと merge の後まで見えない (推測。GitHub の挙動はレビューの subagent の読みで、実走はしていない)
- GitHub の runner の image は apt のミラー3段と `Acquire::http::Timeout 15` を2026-09から持つが、Timeout は無応答にしか効かず、遅いが進んでいる取得からは逃げない (ドキュメント / 実測のログ)
- `${{ vars.X }}` は未設定だと空文字列に展開される。値を env にそのまま渡すと、フロントの `import.meta.env.X ?? 既定値` は空文字列を「値あり」として通し、既定値に倒れない。以前の取得経路で「変数が存在しない」だった env の挙動が黙って変わる。ビルドの前に空の変数を unset する (コードの読みで確認、修正はこれから) (推測)。報告者の提案は、フロントのビルドに CI の変数を渡す手順の規約に「未設定の変数は空文字列になるので、渡す前に空を unset する」を足すこと (推測)
  - 2026-11-15の仕分けで、別のリポジトリから空文字列への展開の別の面が届いた。GitHub Actions の `${{ steps.x.outputs.TYPO }}` は存在しない output を黙って空文字にする。照合が「env の値との完全一致」だけの Basic 認証は、env が空だと空のユーザー名とパスワード (`Basic Og==`) を通すので、配線の typo がそのまま fail-open になる。step の側で空なら止める guard と、アプリの側で空の env なら拒否する fail-closed の2層にし、step の env が指す output 名が読み込み側に実在することをテストで固定した (実測。アプリ側はテストを先に書いて赤を確認した)。報告者の提案: secret を Worker や Cloud Run へ流す deploy の step は、空値で止める guard と、参照する output 名の実在をテストで固定する形を標準にする。output 名の typo は CI も lint も赤くしない (実測)
- secret の棚卸しは「名前が workflow に出るか」ではなく「`secrets.<名前>` の形で参照されるか」で数えると、1Password の load-secrets の出力名や Secret Manager の `--set-secrets` の変数名と同じ名前の GitHub secret を「使用中」と取り違えずに済む。間接の参照 (`toJSON(secrets)`、`secrets: inherit`) も別に数えて0件を確かめてから消す判断をした。結果として、リポジトリと environment の secret の大半が参照ゼロの名残だった (実測)。別の報告では、secret の参照を YAML の文字列から正規表現で拾うときは、`secrets.` の直前に `.` `-` 英数字が無いことを条件にする。`steps.x-secrets.outputs` や `needs.verify-secrets.result` を誤って拾う (実測)
- environment に branch policy を付ける前に `gh run list --workflow=<名前> -L 100 --json headBranch,event` で過去の run の ref を集計すると、制限で壊れる経路が無いことを先に確かめられる (実測)
- secret の配線: secret manager を読む job は environment を宣言する、その environment のトークンだけを読む、environment を持たない job は GITHUB_TOKEN 以外の secret を読まない、top-level の env と `secrets: inherit` を禁じる、の対応関係を、workflow の YAML を読む pytest で固定した (実測)
  - トークンの secret 名を環境ごとに変える (同じ名前を environment とリポジトリの両方に置かない)。environment の付け忘れやリポジトリの secret の再追加があっても、別の値へ黙って落ちずに空になって失敗する (ドキュメントのみ)
  - リポジトリの secret を消したり移したりするときは、org レベルに同じ名前の secret が無いかも名前だけで確かめる (`gh secret list --org <org>` と `gh api repos/<owner>/<repo>/actions/organization-secrets`)。実際に同じ名前の org secret が見つかった (対象リポは0件で無害だった)。後からそのリポを対象に加えるだけで、消したはずの名前が黙ってその値で解決されるので、環境ごとに名前を変える理由にもなる (実測)
  - PR でも走る job が本番の値を要るときは、計算する job (environment なし) と値を読む job (environment あり、artifact を受け取る) に分ける。job 全体に environment を付けると、PR の ref が branch policy に合わずに job ごと失敗する (ドキュメントのみ)
  - 報告者の提案は、secret を CI に渡すリポジトリの共通の規約として、「secret manager のトークンはリポジトリの secret に置かず、environment の secret に環境ごとの名前で置く」を検討すること (ドキュメントのみ)
  - 2026-11-11の仕分けで、別のリポジトリから同じテストが広がった報告が届いた。「environment を持たない job は GITHUB_TOKEN 以外の secret を読まない」という parametrize のテストが、新しく足した job にも自動で広がって2件増えた。テスト ID の集合を前後で比べて、増えた分の由来を特定できた (実測)
  - 2026-11-11の仕分けで、別のリポジトリから org の secret の見え方の報告が届いた。visibility が selected で対象リポが0件の org の secret は、リポ側の Settings 画面に出ない。リポ側だけを見て「消えた」と判断すると誤る。`gh api orgs/<org>/actions/secrets` で数える (実測)。上の「org レベルに同じ名前の secret が無いかも名前だけで確かめる」の子の項 (対象リポは0件で無害だった) と同じ状態を、画面の側から見た形
  - 2026-11-23の仕分けで、別のリポジトリから届いた。secret を repo と environment の両方に同じ名前で置いた状態で緑を見ても、どちらが使われたかは分からない。repo 側を消してからもう一度回して緑なら、environment 側の値が効いている (実測)。仕分けたセッションの解釈: 上の、名前を環境ごとに変える項とは別の手当てで、同じ名前のまま移すときの確かめ方。同じ知見は、この節の「デプロイは main からのみ」の項の子の、移す順序の報告 (同名の secret は Environment 側が勝つので、リポジトリ側を残したままの緑は証拠にならない) にあり、こちらはそれを確かめ方として言い直した形
- environment の保護規則で拒否される job の負のプローブで、1回目の dispatch が job0件・GitHub の Internal server error で終わり、「拒否」と「障害」の区別が付かなかった。re-run の2回目で job が作られ、step 0・runner なし・annotation に保護規則の拒否が出た。負のプローブの判定は conclusion ではなく、job の有無と annotation の本文で行う (実測)
  - 2026-11-23の仕分けで、別のリポジトリから同じ型の報告が届いた。environment の配信の規則を main だけにすると、別のブランチを ref にした workflow_dispatch の job は「Branch ... is not allowed to deploy to <env> due to environment protection rules」でステップ0本のまま止まり、理由は check run の annotations にだけ出る (実測)。仕分けたセッションの解釈: この節の「デプロイは main からのみ」の項の子の、live の確認の報告と同じ観測
- 1Password の load-secrets-action は、OP_ENV_FILE のパスが読めないと何も読み込まずに成功する。前の step で `test -f` する必要がある (ドキュメントのみ。action のソースを読んだ subagent の報告)
- GitHub Actions の workflow lockfile (`.github/workflows/actions.lock`、`gh actions-lock` 拡張 v0.4.0) へ、全 `uses:` を SHA で固定済みの workflow を移した (実測)。別の報告は、lockfile が2026-10-28に GA になったとしている (ドキュメントのみ)
  - `gh actions-lock --no-fix` を先に打つと、書き込まずに onboarding で何が変わるか (SHA の ref を tag の ref へ書き換えること) が分かる。生成後の lockfile の commit は元の SHA と一致し、`--verify` で検証できる (実測)
  - `gh actions-lock` は workflow の `uses:` に SHA を残すオプションを持たない。SHA の ref は「tag の ref が無い」として tag の ref へ書き換えられる (`--no-narrow` は部分の版を保つだけ)。workflow の SHA 固定を「固定の証拠」として読むテストやコメントは、移行で偽になる (実測)。別の報告も同じ事実 (SHA は lockfile だけが持つ形になる) を挙げ、`--verify-local` は uses: の版を変えると rc 1、戻すと rc 0で、pre-commit の hook として使える (実測)
  - v0.4.1は公開から3日未満だったので、待ち期間の方針に合わせて既存の v0.4.0を使った。pre-1.0で書式やフラグが変わりうるので、版を記録しておく (実測)
  - lockfile の強制 (Require lockfile) の policy は、REST の Actions policies の文書に rule の型が載っていない。UI (Settings > Actions > Policies) で作ったものを `GET repos/<owner>/<repo>/actions/policies/<id>` で読むと rule は `{"type":"require_lockfile"}`、対象は `workflow_path.include: ["~ALL"]` だった。一覧の GET は rules を返さないので詳細を引く (実測)。別の報告は、この policy は REST の作成と更新で弾かれるという報告があるので、画面でしか有効にできない前提で計画するとしている (ドキュメントのみ)
  - lockfile が古い PR では、workflow が `startup_failure` になって PR の check の一覧に出ないと報告されている。CI の結論は check の一覧ではなく run の一覧で見る必要がある (ドキュメントのみ。第三者の検証記事)
  - 報告者の提案は2つ。1つは、全 action を SHA で固定済みのリポジトリへ lockfile を入れるときの手順 (`--no-fix` で差分の形を見る、lockfile の commit が元の SHA と同じかを確かめる、SHA 固定の強制はそのまま有効にできる、Require lockfile は main に入ってから有効にする) を横断の手順として持っておくこと (実測とドキュメント)。もう1つは、Actions を使う全リポジトリで採用を検討すること。composite の action が内部で使う action まで commit を固定でき、SHA の固定だけでは届かなかった推移的な依存を塞げる。sha_pinning_required は API で入れられる安い下敷きとして併用する (ドキュメントのみ)。仕分けたセッションの解釈: dotfiles 自身も Actions を SHA で固定しているので採否の対象になる
  - 2026-11-23の仕分けで、別のリポジトリから届いた。Actions の lockfile を強制しているリポジトリでは、lockfile に載っていない workflow を push すると、run は startup_failure で job が0本になり、理由は「workflow file issue」としか出ない (実測)。仕分けたセッションの解釈: 上の、lockfile が古い PR で startup_failure になるという第三者の報告と近い形を、別の経路で踏んだもの
- deploy の workflow で、リリースタグの作成を smoke テストの job の中の step から独立した job へ切り出し、その job だけに `contents: write` を付けて `github.token` で作り、top-level の permissions は read にした (実測。workflow の静的テストと10種の変異で確認、配信での実行はこれから)。独立した job にすると、書き込み権限をその job へ閉じられ、タグの作成の失敗が rollback の条件 (smoke の job の failure) に乗らなくなる。step のままだと、トークンの失効だけで smoke が緑でも健全な配信が巻き戻る (実測。YAML の構造で確認)。報告者の提案は、規範の「タグを作るときは contents: write」を workflow level ではなく job level で書き、top-level は read か `{}` にして、書き込みは必要な job にだけ足すこと。全 workflow の top-level に write が無いことをテストで固定する案も、規則を置く層として検討の価値がある (推測)。dotfiles で確かめたこと (2026-11-11): この項を足す前の docs/issues と CLAUDE.md・rules・references に `contents: write` は0件で、報告者の言う規範は dotfiles の規範層には無い。dotfiles の `.github/workflows/mise-update-check.yml` は top-level の permissions に `issues: write` を持ち、`test.yml` は `contents: read` だけを持つ。仕分けたセッションの解釈: 報告者の言う規範は報告元のリポジトリのもので、top-level に write を置かない形を採るなら dotfiles の mise-update-check.yml も対象になる
- GitHub の environment を削除すると、その中の secret と deployment branch policy も一緒に消え、API は environment ごと404を返す。作り直すときに environment 名をタイポすると workflow の `environment:` と一致せず、次の実行で保護なしの空の environment が自動で作られうる。作り直したら名前の集合、secret の名前、branch policy を API で数え直す (実測)
- GitHub の environment の名前は大文字小文字を区別しない。`Staging` で作っても `environments/staging` で引ける (実測)
- workflow の `run:` を正規表現で探すとき、`${{ github.repository }}` の式の中に空白があるので `\S+` では一致しない (実測)
- mise は `.tool-versions` を trust なしで読み、actions/setup-node は `node-version-file: .tool-versions` で `node` と `nodejs` のどちらの名前も読む (src/util.ts の正規表現)。1つのファイルで手元と CI の Node を固定できる。mise の確認はグローバルの版と違う版を書かないと対照にならない (実測)。仕分けたセッションの解釈: 同じ目的で `.node-version` を1箇所に寄せる案は ISSUE-136 が扱い、setup-node が mise.toml を読める件はこの節の7.1.0の項にある
- deploy の workflow が secret を外部の保管庫から Worker へ流す step を、YAML から run を取り出して偽の CLI (引数と stdin を記録する) を PATH の先頭に置き、runner と同じ `bash -e` で実行するテストで固定した (実測)
- 資格情報の入れ替えの前に、その資格情報を `${{ }}` で run の本文へ埋め込んでいる step を探すと、新しい値に `"` や `$` が入ったときに入れ替え後の smoke が壊れる経路が見つかった。env で渡す形に直し、`"`・`'`・`$(...)`・バッククォート・`\` を全部含む値を偽の curl へ流して `--user` に1字も変わらず届くことをテストで固定すると、クォート抜けや eval 経由の変異も赤くなった (実測)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。GitHub Actions の job ごとの runner の大きさを、直近30日の job の labels・runner_name・所要時間の実測と、公式の料金ページから見積もった (実測)。GitHub-hosted の private リポジトリでは課金が job ごとに1分へ切り上げられるので、数秒で終わる job (変更の検出・集約の gate・ラベル付けなど) を vCPU が1つの `ubuntu-slim` ($0.002/分、標準の3分の1、GA は2026-01-22、コンテナで動き Docker-in-Docker 不可・15分まで) に寄せると、ある構成で月の課金の分の約16%が3分の1になる見積もりだった。報告者の提案は、runner の変数を「重い job 用」と「軽い job 用」の2つに分ける形を、複数のリポジトリの workflow の共通の型として検討すること (実測の見積もり、公式の料金ページで確認)。仕分けたセッションの解釈: ランナーのラベルを variable で切り替える形はこの節の WarpBuild のランナーの項にあるが、費用と `ubuntu-slim` の話は無い
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。前提を疑う係が「同じ job の中で step の順番を変えても隔離にならない (id-token: write は job の全 step に OIDC の要求の env を渡す)」を見つけ、守れていない仕組みを静的テストで pin する前に範囲から外せた (ドキュメントのみ)。仕分けたセッションの解釈: この節に新しいのは、`id-token: write` の効く単位が step ではなく job だという GitHub Actions の事実。前提を疑う役が効いた面は、ISSUE-133 の「Claude Code の hook と委譲」節の、調査に前提を疑う役を1体入れた項と同じ型
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。WIF (GitHub OIDC) の attribute_condition を `event_name == "push"` と `ref_type == "tag"` で縛っても、re-run は元の run の event と ref のまま通る。止めるには run_attempt を見るか、書き込む側で版を検査する (ドキュメントのみ。re-run の run が元の event を報告することはリポジトリの run の一覧で確かめた)。re-run を止めるには attribute_condition に `assertion.run_attempt == "1"` を足す。probe で、通常の push は通り、dispatch とブランチの push は「rejected by the attribute condition」で落ちることを確かめた (実測。run_attempt の節そのものの probe は未実施)。仕分けたセッションの解釈: 同じ WIF の attribute condition から外れる別の面 (environment を付けた job で OIDC token の sub が変わる) は、この節の「デプロイは main からのみ」の項の子の、テストで縛る向きの報告にある
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。Actions の cache は外れても緑のまま効かない。リリースのログに `No cache found` が両方の OS で出ていて、cache を外す変更の前から実質 cold ビルドだった。cache の要否を議論する前に、直近の run のログで restore の行を数える (実測)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。GitHub Actions の concurrency は `cancel-in-progress: false` でも「順に全部待たせる」ではない。1つのグループに pending は1本だけで、新しい job が来ると pending の方が取り消される。re-run を止めた構成では取り消された run を戻せないので、回復の手順まで書く (ドキュメントのみ)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-12)。GitHub Actions の schedule の workflow の初回の run が、予定時刻から約14時間遅れて作られた。予定の約12時間後に API の event=schedule を見たときは0件で、一度は「発火しない」と読み違えた。run が作られるまでは失敗の通知も来ない (実測)。報告者の提案: 監視のための schedule の workflow を足したら、run が在ることを API で確かめる手順を完了条件に入れる。ただし初回は半日以上遅れることがあるので、0件で「動かない」と結論せず、予定時刻から1日あけて見直す (実測。根拠は上の、初回の run が予定から約14時間遅れて作られた件)

### CI のコンテナと digest 固定

2026-10-31に仕分けた分で届いた。

- Actions の Playwright の E2E を公式のコンテナで動かして `install --with-deps` を外すと、apt の待ちで20分のタイムアウトになっていたジョブが pull 込み1分8秒になった。`--user 1001` で Firefox と WebKit も動いた (実測)
- 報告者の提案: CI で Playwright を回すリポジトリの既定の作法にする
- CI の全ジョブを runs-on の新しい ubuntu のラベルと digest 固定のコンテナ (node / playwright) で動かす形へ移し、CI、マージゲート、本番のデプロイ、デプロイ後の E2E が緑になった (実測)
- ランナーのラベルは OS の版の固定で、中身の固定ではない (イメージは毎週更新される)。実行環境を固定するなら digest 固定のコンテナで動かし、index の digest は Accept ヘッダ付きの HEAD の docker-content-digest で取れる (Docker Hub は token が要る) (実測)
- コンテナの tag は Dependabot が上げないので、イメージの版と lockfile の @playwright/test の版の一致をユニットテストで pin すると、npm 側の更新の PR で赤くなる。workerd では node:fs が無いので `?raw` で YAML を読み、正規表現はキーの行に固定してコメントの行を拾わない (実測、変異注入で確認)
- digest 固定の node のイメージを root のまま動かすと、checkout の後の git が dubious ownership で落ちる (ワークスペースは uid 1001で、checkout の safe.directory は後続に残らない)。`--user 1001` で揃えて解消し、テストで pin した (実測)
- CI と同じ digest 固定の Playwright 公式イメージをローカルの Docker で動かし、全ブラウザの E2E を回した。リポジトリを読み取り専用でマウントしてコンテナの中へコピーし、node_modules は中で入れ直し、webServer が呼ぶタスクランナーがイメージに無いときは使う recipe だけの使い捨ての shim を置いた (実測。ホストのブラウザが欠けていても全ブラウザで確かめられた)
  - 2026-11-23の仕分けで、別のリポジトリから同じ型の報告が届いた。Apple Silicon のホストから `docker run --platform linux/amd64` (Rosetta) で、CI の ubuntu と同じ道具の表 (linux-x64 の行しかない) を入れて、非 root で preflight を丸ごと回した (実測)
  - 2026-11-23の仕分けで、別のリポジトリから届いた。CI でだけ飛ばす分岐 (`CI` の環境変数を見るレシピ) があるリポジトリでは、ローカルのコンテナで CI を再現するときに `CI=true` を立てないと、ホストにしか無い資産 (ホームの設定ディレクトリにある skill など) が無いことで止まる (実測)
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-11)。CI の workflow の run の行 (just の導入・corepack・依存の導入・監査のレシピ) を、merge の前にリポの外へ git archive したコピーと x64 の Linux コンテナでなぞり、初回の run の設定の不備を先に見つける (実測)。OrbStack の x64 エミュレーション (--platform linux/amd64) の ubuntu:26.04 では、GNU tar が展開の mkdir の段から「Cannot mkdir: Function not implemented」で落ちる (--no-same-owner でも同じ)。ubuntu:24.04 の x64 では同じ tar.xz が展開できた。エミュレータが新しいシステムコールを持たないためと推測する。x64 の26.04の runner をなぞるときは24.04で代え、版のずれを記録する (実測。原因は推測)。仕分けたセッションの解釈: 親の項とその子はローカルのコンテナで E2E や preflight を回した形で、こちらは新しい workflow の初回の run より前に run の行をなぞって設定の不備を見つける用途
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-09)。手元にあった Supabase の postgres イメージ (public.ecr.aws の公式) を「Linux の代わり」に使ったら、中身は Alpine で ln は BusyBox だった。GNU coreutils の挙動の確認にはならない。GNU が要るなら ubuntu か debian の公式イメージを明示して取る (実測)。報告者の提案: シェルスクリプトを Linux の CI 向けに手元で確かめる手順に、「イメージの coreutils が GNU か BusyBox かを `ln --version` で確かめてから使う」を足す。根拠は上の、手元の postgres のイメージの中身が Alpine で ln が BusyBox だった件 (実測)
- 報告者の提案: 「ローカルのコンテナで検証する」の具体例として参照ファイルに置く

### コンテナイメージの配信と trust store

2026-11-10に仕分けた分で届いた。

- `gcr.io/distroless/cc-debian12:nonroot` は2026-11-06の最新の digest でも ca-certificates 20250419~deb12u1のままで、emSign ECC Root CA - G3 と AAA Certificate Services を含んでいた。bookworm の apt の候補は deb12u2で両方を外しており、cc-debian13は2つとも含まない。distroless は Debian の standard support を追う方針で、Debian 12の通常のサポートは2026-07-12に LTS へ移ったので、debian12系は修正が入っても作り直されない前提で扱うのが安全 (実測 / ドキュメント)。報告者の提案は、distroless の debian12系を runtime に使うリポジトリは、debian13への移行と built image の CA バンドルの検査 (拒否の CN と対照の CN) を棚卸しの対象に入れること (実測)
- webpki-roots などの crate を上げても、reqwest 0.13の rustls-platform-verifier (rustls-native-certs) と native-tls / OpenSSL の経路はシステムの trust store を読むので、base image の CA バンドルが古いと取り下げた root を信頼し続ける。crate と image の両方を見る必要がある (実測)
- built image の CA バンドルの検査は「拒否の CN が0件」だけでは別のファイルを読んだ空振りと区別できないので、どの版にも入っている root (ISRG Root X1) を対照として必須にすると判定が締まる。`openssl x509 -noout -subject -nameopt sep_multiline,utf8,-esc_msb` は OpenSSL 3.0と4.0で同じく RDN を1行ずつ出す (実測)
  - 2026-11-10の仕分けで、別のリポジトリからも同じ形の報告が届いた。distroless イメージの `/etc/ssl/certs/ca-certificates.crt` を取り出して、信頼を外すべき root の有無を対照の root (ISRG Root X1) と一緒に数えた (実測)。その取り出しで踏んだ偽の0件は ISSUE-133 の観測の節に置いた
- deploy の `docker buildx build --push` は runner の daemon に image を残さないので、検査は push の後に `docker pull` してから Cloud Run 等へ出す前に置く (実測)
- trixie では `libssl3` は `libssl3t64` が Provides するだけの仮想パッケージ。apt に推測させず実名で入れる (実測)
- Cloud Run の revision の image は digest で記録されるので、タグの digest と比べると食い違って見える。buildx の provenance でタグは OCI の index を指し、revision はその中の linux/amd64 の manifest を指す。Artifact Registry の manifests API で index を読むと突き合わせられる (実測)。別の報告も同じ事実を挙げ、push の digest と serving の digest が食い違って見えても、`docker buildx imagetools inspect <index>` で親子を確かめれば同じ build だと言える。検査を serving の側に当てるときは revision の `status.imageDigest` を使う (実測)
- Cloud Run の「今の revision」を最新作成の revision で採る仕組みは、rollback の後だけでなく、失敗して traffic を持たない revision が残っていても誤検知する。traffic が100%向いている revision で採るのが正しい (実測)
- musl の sshd の認証バイパス (crypt() が失敗時に `*` を返し、ロック済みの印と一致する) は、「musl でビルドされ PAM を通さない sshd が動いているか」で影響を判定できる。Dockerfile・compose・IaC を `openssh|sshd` で grep し、alpine / musl を使う image の用途を並べれば足りた (実測)

### GitHub

2026-10-23に仕分けた分で届いた。

- 旧来の方式 (gh-pages ブランチから配信する legacy) の GitHub Pages は、`DELETE repos/{owner}/{repo}/pages` が 422「Deactivating GitHub pages for this repository is not allowed」で拒まれた。止められたのは次の順で、止めたあと元の URL は30秒ほどで 404 になった (実測)
  - gh-pages を作り直す workflow を先に無効にする
  - ブランチの名前を変える。配信元は自動で付いてきて、配信は続く
  - その後なら DELETE が通る
- Team プランの private のリポジトリで Pages を有効にすると、private のはずの中身が誰でも読める。Pages の閲覧範囲の制限は Enterprise Cloud の機能である。`keep_files: true` の deploy の action は gh-pages にある deploy の対象以外のファイルを消さないので、一度置かれたファイルは配信され続ける (実測。認証なしの読み出しが通った)
- 報告者の提案: org やリポジトリの棚卸しの手順に、「private のリポジトリで Pages が有効になっていないか (`GET repos/{owner}/{repo}/pages`)」と「gh-pages に deploy の対象以外のファイルが残っていないか」を入れる
  - dotfiles で確かめたこと (2026-10-23): `gh api 'user/repos?affiliation=owner,organization_member'` で見える87件のうち、private の36件で `has_pages` が true のものは0件だった。対照として、public の51件のうち4件は true を返した。gh-pages のブランチの中身は見ていない。棚卸しの手順を置く場所は決めていない
- GitHub の資格情報を盗んで workflow を注入し、すぐ revert して run を消すキャンペーンの IOC を、Org の全リポで gh の読み取り API だけで探した (実測)。revert と run の削除で痕跡を消す攻撃には、既定のブランチのコミット履歴 (revert しても残る) と、workflow ごとの `run_number` の欠け (`最大 - 最小 + 1 - 件数`) を見るのが効く。欠けの検査は、期間の直前の最後の run 番号とつながるかも見ないと、期間の最初の run の削除が見えない (実測)。作って消されたブランチや PR は今のブランチの一覧には出ないので、`repos/{repo}/events` (90日、最大300件) の CreateEvent / DeleteEvent / PullRequestEvent の ref とタイトルで追う (実測)。IOC の0件を結論にする前に、同じパターンを合成した IOC の行に当てる陽性の対照を並べると、パターンの書き間違いによる空振りと区別できた (実測)。`orgs/{org}/audit-log` は Enterprise Cloud 以外の Org で404。盗まれた資格情報での操作は本人の操作として記録されるので、資格情報が無事かはアカウントの security log の画面でしか確かめられない (実測)。報告者の提案は、この探し方 (コミット履歴・run 番号の欠けと境界・events・artifact と cache・既定のブランチの tree と workflow の中身、陽性の対照つき) を、リポを越えて使える skill かスクリプトにすること。dotfiles で確かめたこと (2026-11-13): グローバルの CLAUDE.md の観測カテゴリは、64行目で「0 件」「空」「緑」を健全の根拠にする前に正常なら非空になる対照を並べることを既に求めている。陽性の対照の項はその実例にあたる。同じ探し方の報告は ISSUE-133 のセキュリティの節にもある
- 2026-11-16の仕分けで、別のリポジトリから届いた。GitHub の Free・Pro・Team では、private リポジトリの Environment で required reviewers と wait timer が使えない (public だけ)。タグの push だけでデプロイの secret に届く経路を承認者で閉じる案は、Pro の private では取れない。公式の文書の Deployments and environments で確認し、画面では確かめていない (ドキュメントのみ)。タグの push だけでデプロイと Release を作る形と、Environment のブランチのポリシーで main に絞る項は「GitHub Actions と Node の版」節にある
- 2026-11-23の仕分けで、別のリポジトリの2つのまとめから届いた。write を持つ外部の開発者を受け入れる private リポジトリで、main の ruleset を承認の ruleset とそれ以外に分け、repo secret を main だけを通す environment と配信の environment へ移した。admin の視点で、設定の読み戻し、admin なしのマージの拒否、main 以外の ref の拒否、使い捨てのブランチの run で secret が空になることを確かめた (実測)。報告者の提案は、外部の write の協力者を受け入れる前の確認の型 (承認の ruleset と bypass なしの ruleset への分割、CODEOWNERS の `*`、承認の後の push で承認を外す、repo secret を environment へ移して repo 側を消してから再実行、別 ref の dispatch の拒否を annotations で見る、probe は値を出さず対照を並べる) を参照ファイルに置くこと。根拠は同じまとめの「効いたこと」の3〜8件目で、この節と「GitHub Actions と Node の版」節に分けて置いた (実測)。もう1つのまとめの提案は、外部の人を受け入れる前の点検の観点に「保護規則の承認の必須数」と「リポジトリ単位のシークレットに、同じリポジトリのブランチの PR や push で動く workflow が届くか」を入れること。fork が無効なリポジトリでは外部の人も write でブランチを push するので、fork からの PR の制限では守られない (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。ruleset の bypass はルールではなく ruleset 単位で効く。承認だけを admin に飛ばさせ、必須のチェックと force push の禁止は誰にも飛ばさせないなら、ruleset を2つに分けて bypass は承認の側にだけ付ける。読み戻すと admin の current_user_can_bypass は、bypass なしの側が never、pull_request の形の側が pull_requests_only だった (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。write を持つ人が2人いると、承認の必須数1だけでは互いに承認しあえる。CODEOWNERS の `*` を維持者に持たせて code owner のレビューを必須にし、dismiss_stale_reviews_on_push で承認の後の push を塞ぐ (設定の読み戻しまで実測。write のアカウントで破る確認はしていない)
- 2026-11-23の仕分けで、別のリポジトリから届いた。使い捨ての probe の workflow は、値を出さず空かどうかだけを出し、必ず値がある GITHUB_TOKEN を同じ形で読む job を対照に並べる (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。必須のチェックは「GitHub Actions のアプリが付けた同じ名前の check」しか求めないので、write を持つ人は別の workflow から check run を偽造できる見込み (推測。反証役の推論で、試していない)
- 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-25)。リポジトリの push ruleset (`target: push`、`file_path_restriction`) で `.github/` の下を変える push を admin の role と Dependabot だけに限り、当たるかを admin の push の応答で確かめた (実測)。bypass に Dependabot を入れるときの API の形は `{"actor_type":"Integration","actor_id":29110}` で、29110は `gh api /apps/dependabot` の id。文書には API の形が載っていなかったが、画面から作った ruleset を GET で読み戻すとこの形だった (実測)。パターンが当たるかは、admin が bypass した push の応答で見られる。bypass されると push の出力に「Bypassed rule violations」「File path is restricted」と該当ファイルの名前が出る。対象の外だけを変えた対照の push では何も出ない。書き込みだけのアカウントを用意せずに、パターンの当たり方を確かめられる (実測)。bypass を `exempt` ではなく `always` にすると、bypass の記録が残るのでこの確かめ方が使える。`exempt` はルールを評価せず記録も残さない (ドキュメントのみ)。push ruleset に bypass の `pull_request` の形は使えない。文書は branch の ruleset に限ると書く (ドキュメントのみ)。`file_path_restriction` の文書の例は `dir/**/*` の形だけで、`dir/**` が入れ子に当たるかは書いていない。両方を入れて、直下と入れ子の両方で当たることを確かめた (実測)。報告者の提案: GitHub の ruleset を扱う参照 (tools の索引など) に、Dependabot の bypass の API の形 (Integration と `/apps/dependabot` の id) と、admin の push の応答でパターンの当たり方を確かめる方法を足す (実測)。dotfiles で確かめたこと (2026-11-26): `references/tools.md` に ruleset の語は無い。ruleset を扱う references は `git-workflow.md` (classic の API の404と ruleset の判定) と `tool-gh.md` (移管の前後の比較) で、push ruleset・Dependabot・`exempt` の語はどちらにも無い。仕分けたセッションの解釈: この節の、ruleset の bypass はルールではなく ruleset 単位で効く項の隣にあたる。同じまとめの、fine-grained のトークンで403になった API の一覧は ISSUE-147 に、持ち主が別にいるリポジトリで攻撃の形の操作を回すかを決め直した件は ISSUE-133 の「セキュリティ」節に置いた
- 2026-11-30の仕分けで、別のリポジトリから届いた (届いたのは2026-11-27)。GitHub の repository ruleset の bypass に「Repository admin」の role (`RepositoryRole` の5) を置いたとき、org の owner として admin を持つ人 (直接の collaborator ではない人) がその bypass に当たるかを、公式の文書は書いていない。文書は org の owner を「bypass に加えられる主体」として挙げるだけで、`OrganizationAdmin` は別の actor_type として載っている。確かめるには、その人のトークンで ruleset の `current_user_can_bypass` を読む。別の人のトークンではその人の値しか返らない (ドキュメントのみ。本人のトークンでの確認はまだ)。仕分けたセッションの解釈: この節の、ruleset の bypass は ruleset 単位で効き、読み戻すと admin の current_user_can_bypass が never と pull_requests_only だった項と同じ欄で、こちらは値が読む人のトークンで決まる点を足している
- 2026-11-30の仕分けで、別のリポジトリから届いた (届いたのは2026-11-27)。collaborators の API は `affiliation=direct` と `affiliation=all` で admin の人数が大きく違いうる (org の owner は all にだけ出る)。権限の境界を人数で書くときは、どちらの数かを書く (実測)。dotfiles で確かめたこと (2026-11-30、worktree 04db704): `home/.claude/references/` で `affiliation` を含む行は `references/tool-gh.md` の48行目 (`user/repos` の affiliation で数えた例) の1件で、collaborators の API の affiliation は書かれていない

### GitHub の CLI とリポジトリの管理

2026-10-31に仕分けた分で届いた。

- `gh api .../actions/jobs/<id>/logs` は、ログが端末のエスケープシーケンスを含むと出力を拒んで rc 1になり、リダイレクト先は0行になる。`--allow-escape-sequences` を付けると取れる (実測)
  - 2026-11-10の仕分けで、2つのまとめから同じ型の報告が届いた。拒んだときの出力は本文の代わりに「--allow-escape-sequences を渡せ」という1行で rc=1になり、その出力に grep をかけると0件になり、「見ていない0件」が健全に見える。`gh run view <run> --job <id> --log` なら取れた (実測)
  - 2026-11-23の仕分けで、別のリポジトリから `gh run view --log` の出力の形の報告が届いた。出力の色の印は ESC ではなく `^[[36;1m` という文字列そのもので、`grep -vF '^[[36;1m'` で除く (実測)
- gh pr create が GraphQL の汎用エラーで失敗したとき、作り直す前に `gh pr list --head <branch> --state all` で存在を確かめると、1回目は作られず、2回目は作られたうえで assignee の設定だけが落ちていた。再実行の前に存在を、作られた後に title・body・assignee・head を個別に確かめる (実測)
  - 2026-11-10の仕分けで、別のリポジトリから GitHub 側の書き込みが続けて失敗した報告が届いた。push が `fatal error in commit_refs_rules` で、同じ時間帯の squash merge が GraphQL のエラーと REST の空応答で、それぞれ続けて失敗した。githubstatus は正常だった。ブランチ名を変えた push は通り、merge は数分あけた再試行で通った。原因は特定できていない。ブランチ名が原因だと決めるには根拠が足りない (実測)。報告者の提案は、GitHub 側の書き込みが続けて失敗したら、叩き続けずに状態 (PR が merge されていないこと、main が動いていないこと) を確かめてから、数分あけて1回だけ再試行する手順を共通の運用に置くこと (実測)
- `gh run download <id> -n <artifact>` で artifact を1つだけ落とすと、artifact の名前のサブディレクトリが作られず直下に置かれる (全部落とすときは作られる) (実測)
- Dependabot の版の更新の PR が届いていても、脆弱性の通知 (Dependabot alerts) は別のスイッチで無効のことがある。`gh api .../dependabot/alerts` が403 disabled なら無効で、`PUT .../vulnerability-alerts` で有効にし (GET が204で確認)、有効にした直後の0件は dependency-graph/sbom のパッケージ数が非空であることを対照に読む (実測)
  - 2026-11-23の仕分けで、別のリポジトリから報告者の提案が届いた。依存のアラートに気づく仕組みが無いリポジトリでは、アラートが1か月で70件以上たまった。定期的に open のアラートを数えて差分だけを知らせる仕組みを、CI の費用の小さい形で検討する (推測)
- 報告者の提案: 管理しているリポジトリの定期点検に、Dependabot alerts の有効を入れる
  - 2026-11-10の仕分けで、別のリポジトリから報告者の提案が届いた。dotfiles の監査の手順で、依存の脆弱性を lockfile の1件として挙げるときは、`dependabot/alerts?state=open` の件数も並べる。その報告では1件の指摘に対して実際の open alerts は92件だった (実測)。仕分けたセッションの解釈: どの監査の手順を指すかは原文から特定できない
- 個人アカウントの private のリポジトリを REST の transfer API で organization へ移し、前後で repo の設定 (ruleset、rules/branches、Environments と保護、secret と variable の名前、Actions の権限、webhook、deploy key、collaborator、autolink、repo 本体) を JSON に写し、id・URL・タイムスタンプ・owner など必ず変わるキーを jq の walk で落としてから diff すると、残った差分だけが読むべきものになった。transfer の POST の応答は旧い owner の full_name と null の visibility を返し、移管は非同期なので、新しい名前で GET し直してはじめて完了が分かる (実測。21ファイル中20が一致し、差分は repo 本体の4項目)
- 報告者の提案: org へ移す手順書に「POST の応答ではなく GET で完了を確かめる」「前後を JSON に写し、変わるキーを落として diff する」「org の方針に従って変わる値がある」「release の一覧の API を引く action は移管の後に落ちうる」の4点を入れる
- ruleset の id と bypass_actors、Environment の保護とブランチの制限、secret と variable の名前は移管の前後で変わらず、rules/branches の ruleset_source は新しい owner の名前に変わるだけで、ruleset_source_type は Repository のままだった (実測)
- org へ移すと allow_forking が true から false に変わった (org の private の fork の方針が効く)。security_and_analysis は null から6項目とも disabled を明示する形に変わり (実効は同じ)、custom_properties が空で増えたので、「設定は何も変わらない」と仮定しない (実測)
- Dependabot の件数は manifest と lockfile (`pyproject.toml` と `uv.lock`、`package.json` と `pnpm-lock.yaml`) に同じ advisory を2回立てるので、(ディレクトリ, GHSA, パッケージ) で重複を除いてから仕分ける。311件が229件になった (実測)
- Dependabot には既定で3日の cooldown があり (ドキュメントのみ)、pnpm の lockfile も ecosystem は npm で扱われ、pnpm 11まで対応している (ドキュメントのみ)。報告者の提案は、既定は変わりうるので cooldown を明示する運用をそろえること。github-actions の ecosystem で cooldown が使えない件は ISSUE-101 にある
  - 2026-11-15の仕分けで、別のリポジトリから続きが届いた。Dependabot は pnpm-workspace.yaml の minimumReleaseAge を読み、cooldown の下限と比べて長い方を使う (dependabot-core の PR 15485 の説明、2026-08-17にマージ。pnpm の値を cooldown へ読み替える issue 13405 も2026-10-22にリリース済みで閉じた)。cooldown を書かなくても既定で3日が掛かる (GitHub の options reference)。二次資料どうしは食い違っていたので、PR の本文まで当たって決着した (ドキュメントのみ)。pnpm 節には、minimumReleaseAge と Dependabot の cooldown を同じ日数で入れた報告がある
- `gh run rerun <run> --failed` の後は、再実行していない成功の job も API 上で新しい job id が振られて見える。`started_at` が元の時刻のままなら再実行されていない。ログは新しい id で取り直さないと前回の失敗のログを読む (実測)
  - 2026-11-13の仕分けで、別のリポジトリから同じコマンドの報告が届いた。外部ミラーの不調で CI の1段だけが timeout した run を、翌日に `gh run rerun --failed` で落ちた job だけ再実行し、緑の job は同じ run の中で再利用させた (実測)。仕分けたセッションの解釈: 親の項 (再実行していない成功の job にも新しい job id が振られ、`started_at` は元の時刻のまま) と同じ再利用の挙動で、報告は job id には触れていない
- `GET repos/{owner}/{repo}/rules/branches/{branch}` が `[]` なら、リポジトリと組織のどちらの ruleset もそのブランチに効いていない。「PR 必須のつもり」の private リポジトリで実際には何も強制されていなかったのを、この API で見つけた (実測)
  - 2026-11-23の仕分けで、別のリポジトリから同じ API を定期の検査に使った報告が届いた。毎朝の定期の workflow で `rules/branches/<branch>` を GITHUB_TOKEN で読めば、ruleset のルールの parameters (承認の数・code owner・承認を外す) まで確かめられる。ruleset の一覧や bypass は GITHUB_TOKEN では読めない (実測)
- `gh pr merge --match-head-commit` は短縮の SHA を受け付けず、GraphQL の `Could not coerce value ... to GitObjectID` で落ちるので、40桁で渡す (実測)。別の報告では、Dependabot の PR を続けてマージすると、lockfile がぶつかる PR は Dependabot が rebase して head が変わり、`--match-head-commit` に前の sha を渡した実行は「Head branch was modified」で止まった。マージのコマンドは毎回 head を引き直してから組む (実測)
  - 2026-11-11の仕分けで、別のリポジトリから拒否の形の報告が届いた。`gh pr merge --match-head-commit` にわざと古い SHA を渡すと、rc=1で `GraphQL: Head branch was modified. Review and try the merge again. (mergePullRequest)` と出て、PR は OPEN のまま残った (実測)
  - 2026-11-23の仕分けで、別のリポジトリから同じ型の再報告が届いた。`gh pr merge --match-head-commit` に短縮した SHA を渡すと GraphQL が `Could not coerce value ... to GitObjectID` で拒否する。全桁で渡す (実測)
- `gh pr diff` にはパスで絞る引数が無い。パスを渡しても何も出ないので、差分をファイルに書いてから diff --git の区切りで切り出す (実測)
- `gh` の `--jq` は jq のオプション (`-c` など) を受け付けず、`accepts 1 arg(s)` で失敗する。整形は `tojson` を式の中で使う (実測)
- `gh pr checks --watch` の出力をファイルへ書いて tail で読むと、書き直しのたびの一覧が縦につながる。そのため「test が pending なのに集約のジョブが pass」に見える行の並びができ、集約のジョブが待たずに緑になったと誤読しかけた。順序は actions の jobs API の started_at / completed_at で確かめる (実測)。dotfiles で確かめたこと (2026-11-11): `home/.claude/references/observation.md` は既に、`gh pr checks --watch` などの成否を持つ長時間コマンドの結論は専用クエリ (`gh run view <id> --json conclusion` 等) で確かめると書いている。CI の待ち方は ISSUE-132 の「pre-merge-quality-gate: ゲートの順序、増分、CI の待ち方」節にもある
- Dependabot の版の更新を見るときに、到達先の版が上流の security advisory の範囲に入っていないかまで読ませたら、critical の advisory の範囲内の版への PR だと分かった。advisory は上流のリポジトリには公開されていたが、グローバルの Advisory Database にはまだ無く、pnpm audit は緑のままだった。audit の緑は「上流にしか載っていない advisory は見ていない」 (実測)。報告者の提案は、Dependabot の PR をマージする前に、到達先の版が上流の security advisory (GitHub のリポジトリの advisories) の範囲に入っていないかを確かめる手順を入れること。pnpm audit と Dependabot alert はグローバルの Advisory Database しか見ない (実測)。この Issue の「Rust と依存の脆弱性」節の、GitHub の Advisory DB が RustSec の項目を全部は取り込んでいない項と同じく、グローバルのデータベースの外にある advisory を audit や alert の緑が見ない型
  - 2026-11-23の仕分けで、別のリポジトリの2つのまとめから同じ型の報告が届いた。ある JS のフレームワークの依存の脆弱性を、パッケージマネージャの audit、GitHub のグローバルな Advisory DB の API、配布元のリポジトリの security advisory の API の3つで引き比べた (実測)。配布元のリポジトリの advisory の API (`/repos/<owner>/<repo>/security-advisories`) は公開当日の advisory を返し、公開から4日たってもグローバルな DB (`/advisories`、`/advisories/<GHSA>`) は同じ ID を404で返していた (実測)。audit は公開から4日たった High 3件を含む advisory を1件も出さなかった。グローバルな DB を引いているからで、その DB 側が未掲載だった。audit の0件を「その依存に既知の脆弱性は無い」の根拠にできず、検索で見つけた二次情報の GHSA の ID もグローバルな DB では404なので、そこだけを見ると「実在しない ID」に見える (実測)。もう1つのまとめも、配布元のリポジトリの `/security-advisories` の advisory は公開から4日たっても `pnpm audit` と GitHub Advisory DB に出ていなかったと書いている (前のセッションの観測を引き継ぎ。今回は配布元の API だけを使った。ドキュメントのみ)。報告者の提案は、依存の脆弱性の確認手順に配布元のリポジトリの security advisory の API を必須の入口として足し、audit とグローバルな DB の0件だけで「影響なし」と結論しないこと (根拠: 効かなかったことの1件目。実測)
- `gh search commits "\"<メッセージ>\""` は引用符で囲んでもあいまい一致で、IOC のコミットのメッセージで自分のアカウントを検索すると無関係なコミットが5件当たった。件数を IOC の有無の判定に使わず、当たったコミットの1行目と日付を必ず開く (実測)。IOC を当てるときの0件の対照 (run の番号の連番) は ISSUE-133 の「セキュリティ」節にある
- 2026-11-23の仕分けで、別のリポジトリから届いた。Dependabot のブランチを手元でマージし直して push しようとしたら、その間に Dependabot が自分で rebase していて fast-forward で弾かれた。force はせず、Dependabot の head を main に重ねたツリーが手元で検証したツリーと同じか (git merge-tree の結果と diff) を確かめて、Dependabot の版を使った (実測)
- 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-24)。別アカウントで gh と git を動かす確認の中で、git と gh の設定の階層について次のことが分かった
  - credential helper を空にする設定は、git の `-c` ではなく `GIT_CONFIG_COUNT` / `GIT_CONFIG_KEY_n` / `GIT_CONFIG_VALUE_n` の環境で渡すと、gh が中で起動する git (拡張や pr create の push) にも効いた。`GIT_ASKPASS=''` (空) は git の askpass の連鎖 (core.askpass と SSH_ASKPASS) ごと止めた (実測、スタブの helper と askpass が呼ばれないことで確認)
  - `git config --get-all credential.helper` は、空の値で一覧を空にした後も上位の階層の helper を並べて見せる。リセットが効いているかは `git credential fill` を走らせて、呼ばれた helper で見る必要があった (実測)
  - コンテナの中で `GIT_CONFIG_GLOBAL=/dev/null` にしても、root だと `git config --global` が rc=0で通り、書いた helper が一覧に載った (ロックファイルの rename で /dev/null が置き換わったと見ている。原因は推測)。root ではない利用者にして、global の設定を root の持ち物の読み取り専用のファイルにすると、Permission denied で止まった (実測)
  - `gh auth login` は既定でトークンを OS の keychain (service `gh:github.com`) に保存し、その項目は GH_CONFIG_DIR で分かれない。GH_CONFIG_DIR を消しても別アカウントのトークンが keychain に残る。`--insecure-storage` で GH_CONFIG_DIR の中へ置かせ、後始末で `gh auth logout --user` と `security find-generic-password` の終了コード44 (項目が無い) を見る (レビューの指摘とフラグの存在は実測。keychain への書き込みそのものは試していない)
  - 仕分けたセッションの解釈: `git credential fill` で呼ばれた helper を見る形は、ISSUE-147 の「配置して確かめたこと」節の、HTTPS の資格情報が残っていないことを `git credential fill` で確かめる子と同じ道具を、リセットの効きの確認に使ったもの。同じまとめの、helper のリセットを環境へ移したら呼び手の `GIT_CONFIG_PARAMETERS` の helper が後ろに足された件は、ISSUE-133 の「セキュリティ」節の別アカウントの項に置いた

### pnpm

2026-10-31に仕分けた分で届いた。pnpm の版と engines の扱いは GitHub Actions と Node の版の節、build scripts の警告はその他のツールの節にもある。

- deprecated は `pnpm outdated` の Latest の列と `pnpm view <pkg>@<ver> deprecated` で拾える。peer の非対応を見てメジャーを据え置く前に、後継のパッケージの有無を確かめる (実測)
- pnpm 11以降は onlyBuiltDependencies と ignoredBuiltDependencies を読まず、allowBuilds (名前から真偽への map) が後継になった。pnpm 12は pnpm-workspace.yaml の未知のキーを pin した版で実行中ならエラーにし、未承認のビルドスクリプトも警告ではなく ERR_PNPM_IGNORED_BUILDS のエラーにするので、移行は必須 (実測。2つの設定を読まないことと未知のキーのエラーはドキュメントのみ)
- 報告者の提案: 全リポジトリで、pnpm の移行時のチェックリストにする
- allowBuilds は、書かないと ERR_PNPM_IGNORED_BUILDS で非0、false なら通って postinstall のログが出ない、true なら出る、の3つを並べて確かめた。ストアは場面ごとに分けて side effects cache の影響を外す (実測)
- pnpm 10系では minimumReleaseAge の既定が0で、未設定のリポジトリにはクールダウンが無い。11から既定は1440なので、既定に頼らず明示した方が版をまたいで意図が残る (ドキュメントのみ)
- pnpm 11以降は .npmrc の認証とレジストリ以外の設定と、package.json の pnpm の欄を読まない。.npmrc の minimum-release-age のまま上げると若い版で妥協して入り、pnpm-workspace.yaml を自分で作って例外まで書き足した (実測)
- 報告者の提案: 設定を移し、minimumReleaseAge と minimumReleaseAgeStrict を両方明示する手順を共通の規約に入れる
- minimumReleaseAgeStrict の既定は「minimumReleaseAge を明示したときだけ true」で分かりにくいので、strict も明示する (明示した側の振る舞いは実測。既定の規則はドキュメントのみ)
  - 2026-11-10の仕分けで、別のリポジトリから同じ型の報告が届いた。`minimumReleaseAge` を明示して strict を既定にした (実測)。`pnpm config get minimumReleaseAgeStrict` は明示しなくても `undefined` を返す (値から導かれる既定なので config に出ない)。pin するなら導出の元の `minimumReleaseAge` を見る (実測)
  - 2026-11-10の仕分けで、さらに別のリポジトリから、pnpm 11の minimumReleaseAge と Dependabot の cooldown を同じ日数で入れ、依存の更新を範囲指定 (`pnpm add -D -E 'pkg@^X'`) で解決させた報告が届いた (実測)。minimumReleaseAge を明示すると strict になり、範囲指定の add は窓の内側で最新の版へ解決された。窓の外の新しい版は黙って外れる (実測)
- pnpm 11以降の設定の移行は、公開1日未満の版を exact pin した依存を置き、workspace の設定に1440で ERR_PNPM_NO_MATURE_MATCHING_VERSION で落ち、0で入る、を並べて確かめる。組込の既定も1440なので、「設定を消しても落ちる」は設定が読まれている証拠にならない (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ形の確かめ方が届いた。極端な値 (100年分) で解決が止まることと、本番の値で範囲内の最新版 (公開から1日) ではなく1つ古い版が選ばれることの両方で確かめた (実測)。範囲内に「待ち期間より新しい版」がちょうどある依存を update すると、選ばれた版そのものが minimumReleaseAge の効いている証拠になり、極端な値の変異と組み合わせると両方向の証拠になる (実測)
- minimumReleaseAge のあるリポジトリで「猶予を過ぎた最新へ上げる」とき、猶予期間の中にある新しい版の猶予明けを待つ必要はない。その時点で猶予を過ぎた最新の版に上げ、新しい版は猶予明けに Dependabot に任せると、作業が止まらなかった。待つ前提で計画すると作業が数時間止まる (実測)
- pnpm のメジャー更新を、猶予期間 (minimumReleaseAge) を過ぎた1つ前の版で隔離コピーにリハーサルし、猶予が明けた版を本番に適用する前にハマりどころを洗い出した (実測)
- pnpm 11以降は verifyDepsBeforeRun の既定が install で、package.json を変えたあとの pnpm run lint が lockfile を黙って書き換えた。error を明示すると、何も書き換えずに exit 1で止まる (実測)
- 報告者の提案: pnpm 11以降へ上げるリポジトリでは verifyDepsBeforeRun を明示する。lockfile の更新を明示的な install に限るなら error が合う
- verifyDepsBeforeRun は node_modules の同期の代わりにならない。workspace では package.json の mtime だけを見るので、lockfile だけが変わると古い node_modules のまま exit 0で走る。同期は frozen install を検査の先頭に置いて担保した (実測。委譲先が再現し、ソースで裏付けた)
- package.json の name を変えると、lockfile は変わらないのに verifyDepsBeforeRun が workspace structure has changed で pnpm run を止める。frozen のまま pnpm install で覚え直すと通り、lockfile の差分は0 (実測)
- workspace のリポジトリを別のディレクトリへ mv したあと、verifyDepsBeforeRun: error の設定で pnpm run が ERR_PNPM_VERIFY_DEPS_BEFORE_RUN (workspace structure has changed) で止まった。原因は node_modules/.pnpm-workspace-state-v1.json が各プロジェクトを絶対パスで持っていることで (node_modules の中で旧パスが残っていたのはこのファイルだけで、.bin を対照にした grep はヒットした)、rm -rf node_modules のあと frozen-lockfile の install で state が新しいパスで書き直されて通り、lockfile の差分は0だった (実測)
  - 2026-11-13の仕分けで、別のリポジトリから同じエラーの別の入口の報告が届いた。隔離した git worktree に本体の node_modules を symlink して、変異の注入と性能の計測を本体の作業ツリーから切り離した (実測)。その状態で `pnpm exec` を使うと "The workspace structure has changed since last install" で止まる。回避は `node_modules/.bin/<tool>` を直接呼ぶことで、vitest も vite build も動いた (実測)。仕分けたセッションの解釈: 上の項の、node_modules/.pnpm-workspace-state-v1.json が各プロジェクトを絶対パスで持つ機序と同じなら、symlink した node_modules の state は本体のパスを指したままなので、worktree のパスと合わずに止まると読める。報告は原因を書いておらず、手元でも確かめていない。Workflow の worktree に node_modules の symlink を置くと自動では消えない件は ISSUE-133 の hook と委譲の節にある
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-07)。変更前の対照を worktree に作り node_modules を本体への symlink にすると、pnpm の scripts が ERR_PNPM_VERIFY_DEPS_BEFORE_RUN で全部止まり、lint も build も test も「赤」になる。対照として使えない。作業ツリーが空なら、本体で変更前の commit を detached で checkout して回し、戻す方が node_modules と .env が同じ条件になる (実測)。仕分けたセッションの解釈: この項の子の、隔離した git worktree に本体の node_modules を symlink すると `pnpm exec` が "The workspace structure has changed since last install" で止まり `node_modules/.bin/<tool>` を直接呼んで回避した報告と同じ入口。新しいのは、scripts 経由の lint・build・test がすべて赤に見えて変更前の対照に使えない点と、本体で detached の checkout に切り替える手当て
- `pnpm install --frozen-lockfile --workspace-root` (絞り込んだ install) は、lockfile が最新だと Already up to date で早く終わって state のファイルを書き直さず、state を消してからでも作り直さない (filteredInstall: true が残る)。移行スクリプトの最後に install を置くだけでは直らなかった (実測)
- 報告者の提案: ディレクトリを移す手順では、install の前に node_modules を消す
- pnpm 11以降の pnpm exec は、node_modules が無いか lockfile と合わないと、実行の前に黙って install する。pnpm deploy の出力先の pnpm-workspace.yaml は verifyDepsBeforeRun を引き継がないのでそこで install が走り、`pnpm --config.verify-deps-before-run=error exec ...` にすると、揃っていれば実行し、揃っていなければ止まる (実測)
- pnpm 12の --frozen-lockfile は install の対象に選んだプロジェクトの食い違いしか見ず、--filter / --workspace-root で絞ると他のパッケージがずれていても exit 0になり、pnpm deploy も package.json と lockfile の食い違いを見ずに lockfile の版を黙って入れる。lockfile 全体の食い違いは `pnpm install --frozen-lockfile --lockfile-only` で検査でき、node_modules を作らず数十ms で終わり、root でないパッケージのずれも ERR_PNPM_OUTDATED_LOCKFILE で止まる (実測)
- 報告者の提案: pnpm の workspace の CI と install のタスクは、絞った install の前に --frozen-lockfile --lockfile-only の検査を置く形をひな形にする
- `pnpm install --frozen-lockfile --workspace-root` で root だけを入れると、別のパッケージへ移した重い依存 (workerd など) が入らなくなる (実測)
- pnpm 12で `--filter <root でないパッケージ>` の install は root の依存も一緒に入れ、--no-include-workspace-root も効かなかった (実測)
- `pnpm --filter <pkg> deploy <dir>` は root の lockfile から対象のパッケージの依存だけを <dir> に入れ、<dir> に pnpm-lock.yaml を置く。トークンのあるジョブへビルドの依存を入れずに、デプロイ用の CLI だけを入れる用途に合う (実測。用途に合うという評価は推測)
- pnpm dedupe は devEngines.runtime の範囲も解決し直すので、Node の runtime の更新が無関係なコミットに混ざる。runtime を先に exact へ固定してから dedupe する (実測)
- package.json の devEngines.runtime に onFail: download を書くと、pnpm が lockfile に Node の版を固定して node_modules/.bin/node に置き、.bin の shim がそれを優先する。ホストの Node をセキュリティリリースへ上げても pnpm 経由は古いままで、audit も Dependabot も追わない (実測。pnpm exec node -v とホストの node -v が別の版だった)
  - 2026-11-13の仕分けで、別のリポジトリから検出の手当ての案が届いた。Dependabot は devEngines.runtime の Node を上げないので、Node のセキュリティリリースの取り残しは nodejs.org/dist/index.json の security フラグで検出できる。リリースの前段に置く案がある (ドキュメントのみ)。dotfiles で確かめたこと (2026-11-13): dotfiles の `scripts/node-security-notifier` は既に同じ一覧を読んでいて、`src/node_security_notifier/fetch.py` の7行目が `INDEX_URL = "https://nodejs.org/dist/index.json"`、`index.py` の39行目が各項目の `security` を読む。仕分けたセッションの解釈: closed の ISSUE-131 の背景から読むと、照合の相手は mise の pin で、devEngines.runtime を見るかはコードを読んでいない。ISSUE-88 の INS-100 は同じ一覧を読む検査の形の崩れの扱いを持つ
- packageManager で固定した pnpm 自身は lockfile に入らず、pnpm audit の対象の外にある。固定版が古いと、pnpm 自身のアドバイザリが20件以上あっても気づかない (実測。件数は委譲先の照会による)
- pnpm audit の緑を疑って .modules.yaml と lockfile の日付と実際の版を突き合わせると、インストール済みの依存が lockfile より古いまま test と build が走っていた。audit は lockfile しか見ないので、検査の先頭に frozen install を置いて塞いだ (実測)
- 報告者の提案: Node のリポジトリのセキュリティ確認に、pnpm audit の外にある3つ (node_modules と lockfile の一致、devEngines.runtime が固定した Node、packageManager が固定した pnpm) を確かめる項目を入れる (根拠は直前の3項目)
- pnpm audit は依存を変えていなくても、advisory の追加で翌日に赤くなる。推移的な依存が子を exact pin していると親を上げても直らないので、overrides で `親>子: ^修正版` に寄せ、外す時機は検査できないので依存の更新を待つ Issue のタスクに持たせた (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ手当ての報告が届いた。上流の最新版でも推移依存の修正版に届かないときは、pnpm-workspace.yaml の overrides で下限を張る。直接依存と別系統の同名パッケージだけを持ち上げるには `'parent>child'` のセレクタを使う (直接依存の vite 8を縛らずに、vite-node が持つ vite 7だけを持ち上げた) (実測)
  - 2026-11-10の仕分けで、さらに別のリポジトリから、major の更新でも同じだった報告が届いた。依存の最新の major (exact pin を持つ CLI) に上げても、その CLI 自身が推移依存を exact pin しているので alert の大半が残った。major の更新で直るかは、写しで上げて同じ物差しで数えるまで分からない (実測)
- 脆弱性の対応で下限を上げた pnpm.overrides が、上流がさらに上の下限を宣言したあとも残り、上流の要求より古い版に固定し続けた。上限の無い override は、将来のメジャーを全依存へ強制する形でもある (実測)
- 依存の脆弱性のアラートが配信物に届くかは、`pnpm list --prod --depth Infinity --json` の木を名前で照合すると数えられる。本番の依存の既知の名前 (陽性の対照) と dev の木 (脆弱な名前が見える対照) を並べてから「0件」を読む (実測)
- `.cache/` の下に置いた隔離のディレクトリに専用の pnpm-workspace.yaml が無いと、pnpm (と corepack、`pnpm self-update`) は親の方向へ workspace を探してリポジトリの本体を操作の対象にし、本体の package.json の packageManager と lockfile を書き換えた。並列の調査エージェントで3回起きた。`.cache/` が ignore されていても、pnpm から見れば本体の一部である。git archive で作ったコピーのルートに専用の pnpm-workspace.yaml を置くと本体をルートと判定しなくなり、前後で本体の package.json と lockfile のハッシュを照合して確かめた (実測)。報告者の提案は、隔離コピーで pnpm を動かす手順 (調査エージェントへの指示を含む) に、この2点を必須として書くこと
  - 2026-11-10の仕分けで、別のリポジトリから同じ手順に要る別の注意が届いた。対照を作るために `.cache/` などリポの下の空のディレクトリへ package.json を置くと、`packageManager` が無いので corepack の固定ではなくホストの全体の pnpm (別のメジャー版) が走った。出力の末尾の「using pnpm vX」を読まないと、別の版の挙動を結論にしてしまう。写しには `packageManager` を揃える (実測)
- `pnpm audit --prod` は、lockfile の版を影響範囲内 (GHSA の vulnerable range の中) に書き換えた対照でも、その GHSA を報告しなかった。audit の0件を「抑止を外して安全」の根拠にする前に、検出できる対照が当たることを先に確かめる (実測1件、原因は未特定)
- pnpm audit の重大度ごとの件数は advisory と該当した版の組で数えるので、advisory の数と合わない。1つの advisory が2つの版に当たると2件になる。件数を突き合わせるときは `--json` の advisories と findings の版を数える (実測)。`pnpm audit` の表の出力は説明文が複数行に折り返すので行単位では集計できず、`--json` を使う (実測)
- `pnpm store prune` はどのプロジェクトからも参照されていないパッケージだけを消す。8.0G が6.8G になった (実測)
  - 2026-11-15の仕分けで、別のリポジトリから prune の届かない範囲が届いた。pnpm の store は版ごとに別のディレクトリ (v3 / v10 / v11) を持ち、pnpm を上げると古いディレクトリが丸ごと残る。手元では古い2つで約4GBだった。`pnpm store prune` は今の版のディレクトリしか見ないので、古い版は消されない (実測。prune の範囲はディレクトリの構成からの推測)
- pnpm 12で minimumReleaseAge を変えると、install の「Lockfile passes supply-chain policies (verified Nd ago)」のキャッシュが外れ、lockfile の全エントリを新しい値で検証し直す。変えたあとに frozen の install を1回打てば、新しい値で解決が止まらないかを確かめられる (実測。223件を10.7秒で検証し直した)
- `--frozen-lockfile` の install は解決を飛ばすので、minimumReleaseAge のような解決時の設定は評価されない。「install が止まらない」の緑は、陽性対照と並べて初めて設定が効いている証拠になる (実測)。pnpm 10.x で陽性と陰性の対照を並べて測った
- pnpm 12.9の frozen install は lockfile の各版を `minimumReleaseAge` で検査する。隔離コピーで値を1年にすると `ERR_PNPM_MINIMUM_RELEASE_AGE_VIOLATION` で rc 1、元の値では通る。つまり CI の install でも、公開から日の浅い版 (Dependabot のセキュリティ更新など) は止まる (実測)。仕分けたセッションの解釈: 上の pnpm 10.x の項とは版が違い、frozen install が解決時の設定を見るかは版で変わったように読める
- Dependabot alerts の脆弱な range と pnpm-lock.yaml の版を semver で突き合わせ、「package.json の range の中の更新で消せる分」を測る物差しとして、HEAD の写しで引数なしの `pnpm update --lockfile-only` をかけた lockfile と alert の番号の集合を比べた (実測)。range 内の全更新をかけた写しの lockfile を物差しにすると、「range の中で直せるものが残っていない」を alert の番号の集合の一致で言える。件数だけでなく集合で比べ、変更前の lockfile で全件が当たる対照も並べた (実測)
- `pnpm why <name>@<version>` の出力で、ルートのパッケージの直下にある依存を数えると、残る脆弱な版がどの直接依存 (exact pin) から来ているかを件数で確定できる (実測)
- 別の lockfile を持つ pnpm の root (`--ignore-workspace` で動かすもの) では、pnpm-workspace.yaml の設定は読まれない。pnpm 10なら、その root の `.npmrc` の `minimum-release-age=` は読まれた (実測: 極端な値で止まり、外すと通る)
- Homebrew の pnpm が12系だと、`packageManager` で古い版へ切り替わる前に12の CLI が引数を読む。`pnpm update --depth Infinity` は12の側で「数でない」と拒まれる。`pnpm update` は既定で深さを限らないので、`--depth` を外せば推移的な依存も名前で解き直せた (実測)
- `packageManager` を持たない別の root (例: 仕様の道具だけを入れるサブディレクトリ) では、PATH の pnpm 12がそのまま動く。12は package.json の `pnpm.overrides` を読まないので、frozen でない install / update で lockfile から overrides が黙って消えた。frozen の install では表に出ない。node_modules が別の store の版 (v11) から入っていたことが証拠になった (実測)。報告者の提案は、「pnpm を使うリポジトリでは、別の lockfile を持つすべての root に packageManager を置く」を規約か検査に入れること (実測)
- `pnpm install --offline --frozen-lockfile` は、同じ lockfile でも、手元の store に無いパッケージ (別のマシンや CI で解決された版) があると ERR_PNPM_NO_OFFLINE_TARBALL で落ちる。worktree の対照を作るときは、オフラインを前提にしない (実測)
- pnpm 12の minimumReleaseAge が何に掛かるかを、同じ手順の対照で確かめた。公開から1日の npm のパッケージでは lock が止まり、公開から2日の devEngines.runtime の Node では止まらなかった。Node のセキュリティリリースを急いで入れるのに minimumReleaseAgeExclude は要らない。lock のログの「verified Xh ago」は検査を使い回したようにも読めるので、止まる側の対照を並べないと「方針が掛からない」とは言えない (実測)。仕分けたセッションの解釈: 報告は minimumReleaseAge の値を書いていない。値が1日より長く2日より短いなら、2日の Node が止まらないのは公開からの日数が値を超えていたからでも説明でき、「devEngines.runtime には掛からない」の証拠にならない。値が2日以上だったかを確かめてから採る。この節の、minimumReleaseAge を変えると「verified Nd ago」のキャッシュが外れる項と、pnpm 12.9の frozen install が lockfile の各版を minimumReleaseAge で検査する項と並ぶ
- lockfile の差は、`packages:` 節の見出しのキーの集合を前後で diff し、変わった各パッケージを `pnpm view <pkg>@<ver> dependencies` の宣言と突き合わせると、版上げで説明がつくかを数行で判定できた (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。Dependabot の pnpm の更新で、上げたパッケージ本体は新しい推移依存を要求するのに、一緒に使う兄弟のパッケージがゆるい範囲 (^8.0.0など) で同じ推移依存を要求すると、兄弟の側だけ lockfile に残っていた古い版に解決され、同じパッケージが2版並ぶ。型検査は通り、テストの実行時に内部の関数が無いと落ちた。手元で package.json を上げて pnpm install し直すと1版に揃った。lockfile の「2版以上あるパッケージの一覧」を main と並べると、変更が重複を増やしたかが一目で分かる (実測、pnpm 12)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-07)。mise の shim を PATH に置いた環境で、mise の Node で `corepack enable` しただけでは pnpm が command not found (rc=127) になる。`mise reshim` を足すと shim に載る (実測)。報告者の提案: mise を使う README の導入手順の雛形に、`corepack enable` の直後の `mise reshim` を入れる。根拠は、`corepack enable` だけでは pnpm が rc=127になり `mise reshim` で shim に載った件 (実測)

### Biome

2026-10-31に仕分けた分で届いた。

- biome 2.6は Markdown と YAML を既定で整形の対象にし、markdown.parser.frontmatter が既定で false なので、ハイフン3つで囲んだ frontmatter が区切り線と見出しに整形されて消える (status: open が見出しになる)。frontmatter を grep する仕組み (in-repo の Issue の status など) が黙って壊れ、lockfile も整形の対象に入って全体が書き換わった (実測)
- 報告者の提案: Markdown の整形を切るか frontmatter の解析を on にし、lockfile は files.includes から外す。これを biome を使うリポジトリの雛形や規約に入れる
- `biome check --write .` は git の ignore だけを除くので、未追跡のまま置いている文書も整形の対象に入る。整形の対象が広がる更新の前に、触ってはいけない未追跡のファイルのハッシュを取って前後で比べる (実測)
- Dependabot は biome の package.json だけを上げ、biome.jsonc の $schema の版を上げないので、biome の更新の PR は schema の不一致で赤くなる (実測)
- Biome の --config-path は設定のファイルではなく、設定を置いたディレクトリを受け取る。ファイルを渡すと設定エラーで止まる (実測)
- biome の correctness/noGlobalDirnameFilename は recommended に入っていないので、type: module のリポジトリでテストランナーが注入する __dirname に頼る書き方は、明示的に有効にしない限り lint を通る (実測。off で変異が素通りし、error で赤)
- E2E の spec が @playwright/test を直接 import することを Biome の overrides と noRestrictedImports で禁じ、includes を e2e の spec に絞ると、fixture の本体だけが import でき、違反する一時の spec は rc=1で止まる (実測)
- Biome (2.5.15) の GritQL プラグインで「as const と as unknown 以外の型アサーションを禁じる」規則を、コードの片 `$value as $type` だけで書くと、import / export の別名 (`{ a as b }`) も error にした。`$cast <: TsAsExpression()` でノードの種類に絞ると拾わなくなった (実測。契約テストの許す側に別名を置いて確かめた)
- biome 2.5.14から、HTML (Astro / Vue / Svelte も) で aria-label だけを持つアイコンのリンクを useAnchorContent のエラーにする (JSX と同じ判定)。リンクの中に視覚的に隠したテキストを置く形へ移すと通る (実測)。2.5.12からは noDescendingSpecificity の検出の範囲も広がり、別の要素どうしの比較が出る (changelog による)
- Biome の `// biome-ignore` をオブジェクトのプロパティの前に置いていたら、値の文字列が長くなって formatter が `key:` の次の行へ折り返したとき、抑制がプロパティ名の行に当たって空振りし、元の警告と `suppressions/unused` の2件が出た。抑制のコメントは、警告の出る式 (文字列そのもの) の直前の行に置く (実測)
- ソースを走査する検査のテストで、テンプレートリテラルの差し込みの例を普通の文字列 (`'${name} is missing'`) に書くと、Biome の lint/suspicious/noTemplateCurlyInString が警告を出す。テスト名に書いても同じ。例は `['$', '{', expr, '}'].join('')` のように実行時に組み立てる (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。eslint から Biome へ載せ替えられるかを、ファイルの種類ごとに `eslint --print-config` で取り出した有効なルールの和集合を先に作り、範囲ごとの調査役と、独立した検証役と批評役を置いた Workflow で対応表にした (実測)。報告者の提案は、この調査の手順 (有効なルールの和集合を取る → 範囲ごとに対応表 → 検証 → 批評) と、同じまとめの「効かなかったこと」にある Biome の3点を、他のリポジトリでも使える形で残すこと (実測とドキュメント)。同じまとめの Biome の個々の罠は、この節の続く項に置いた
- 2026-11-23の仕分けで、別のリポジトリから届いた。ast-grep で React の set-state-in-effect を近似するとき、名前 (`set[A-Z]`) だけで拾うより、同じ関数の中の `useState` の分割代入に結びつけるほうが誤検出が少なかった。あるリポジトリで eslint の37 effect のうち36を検出し、本番のコードでの誤検出は0件だった (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。Biome 2.6.8には、eslint の bulk suppressions に当たる「ファイルとルールごとの件数の baseline」が無く、行ごとの `biome-ignore` へ書き換えることになる (ドキュメントのみ)
- 2026-11-23の仕分けで、別のリポジトリから届いた。eslint-plugin-react-hooks v7の React Compiler 系のルールは、Biome では nursery の `useReactCompiler` 1本にまとまっている。既定の severity は info で `--error-on-warnings` でも落ちず、カテゴリ単位の on/off も抑止も無い (ドキュメントとソースのみ)
- 2026-11-23の仕分けで、別のリポジトリから届いた。Biome の `useExhaustiveDependencies` は、effect の deps に書かれているが使われていない値もエラーにする。「X が変わったらリセットする」effect が新しく赤になり、unsafe fix をかけると dep が消える (ソースのみ)
- 2026-11-23の仕分けで、別のリポジトリから届いた。Biome の `suspicious/noEmptyBlockStatements` は、空のブロック文だけでなく空の関数 (`() => {}`) も赤にする。eslint の `no-empty` の対応先として入れると、テストの mock の空の関数が大量に赤になる。あるリポジトリでは191件が全部テストのファイルだった (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。Biome 2.6.8では `linter.rules.recommended: true` が deprecated で info の診断が出る。同じ意味の `preset: "recommended"` を使う (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。`biome migrate eslint` を `--config-path` で写しの設定へ向けても、cwd の本体の `biome.json` まで書き換えられた。migrate は cwd ごと写しの中で回す (実測)。`--config-path` がディレクトリを受け取る件はこの節の上の項にある
- 2026-11-23の仕分けで、別のリポジトリから届いた。Biome の style と complexity をグループごと off にすると、eslint の `prefer-const` や `no-array-constructor` の受け皿 (`useConst`・`useArrayLiterals`) まで消える。off はルール単位で当てる (実測)

### mise の lock

2026-10-31に仕分けた分で届いた。

- mise.toml を TOML として自前で解釈せず、`mise ls --local --json -C <repo>` で mise 自身のパーサの結果を読む。--local でグローバルの設定が混ざらない (実測)
- `mise lock --platform linux-x64,macos-arm64` は install せずに両方のプラットフォームの URL と sha256 を書くので、macOS で作った lock でも Linux の CI で照合できる (実測)
- 版を上げて mise install すると lock の全プラットフォームの行が新しい版に書き換わるので、手順は「mise.toml を直して mise install し、lock の差分も一緒にコミットする」で足りる (実測)
- 既定の locked=false の mise.lock は、版を上げて lock を作り直し忘れても rc=0で入れ、lock を黙って新しい hash で書き換える。--locked か MISE_LOCKED=1なら rc=1 (実測)
- lock の hash を1文字変えて新しくダウンロードさせると Checksum mismatch で rc=1になり何も入らないので、赤の対照に使える (実測)
- 入れ済みのツールは lock を照合し直さない。入れた後で lock を壊しても already installed で rc=0になり、cache から戻したツールは素通りする (実測)
- `locked = true` を mise.toml の settings に置くと、lock に無いツールの `mise exec tool@版` まで rc=1で止まるので、mise.toml の外のツールを mise exec で使うリポジトリでは置けない (実測)
  - 2026-11-10の仕分けで、別のリポジトリから射程の報告が届いた。`locked = true` は、プロジェクトの設定に書いてもグローバルの道具にまで効き、lock に無い道具で毎回警告が出る。範囲を絞る `locked_scopes` はプロジェクトの設定からは「セキュリティのため無視」される (実測)
- jdx/mise-action (v5.1.1) はリポジトリに mise.lock があると mise install に --locked を自動で足すが、その1回だけで MISE_LOCKED を後の step へ流さない。cache の key は mise.lock を含む (action のソースを読んだ。実行はしていない)
- 報告者の提案: CI の照合は自動の --locked に任せ、手元の作り直し忘れは lock の差分と CI の赤で捕まえる
- jdx/mise-action は version を指定すると mise の本体を埋め込みの minisign の公開鍵で検証し、cache から戻した mise も照合する。sha256 の入力を渡すと、minisign の検証が外れる (追加ではなく置き換え) (ドキュメントのみ。action のソースも読んだ)

### pre-commit と lefthook

2026-10-31に仕分けた分で届いた。

- pre-commit は hook がファイルを変えるとコミットを止め、lefthook の stage_fixed のように黙って stage し直さない。format の自動修正を確かめてから add し直す流れになる (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ挙動の別の面が届いた。整形の hook がファイルを直すとコミットが止まるのに、`git commit ... | tail -1` で結果を見ると止まったことに気づけない。コミットの後に git log で着地を確かめる (実測)
- lefthook が置く git hook は、本体が見つからないと警告を出して exit 0で終わるので、依存から外すだけだと gitleaks などの検査が緑のまま消える。外す前に lefthook uninstall を打つ (実測)
  - 2026-11-26の仕分けで、別のリポジトリから同じ機構の2件目が届いた (届いたのは2026-11-24)。書き捨ての置き場に作った git worktree では、lefthook の本体が見つからず `Can't find lefthook in PATH` と出るだけで pre-commit が黙って飛ばされ、コミットは rc=0で通った (実測)。本文は ISSUE-133 の「シェルとコマンド」節の、git worktree から push する項の子にある。仕分けたセッションの解釈: 版の記録は今回も無い
- 報告者の提案: lefthook から移る手順に、これを入れる
- pre-commit install は既存の他のツールの hook を .legacy へ退避して連鎖で実行するので、本体の無い lefthook の hook が退避されると exit 0のまま残る。--overwrite で置き換えると避けられる (実測。移行モードが既定であることはドキュメントのみ)
- lefthook から移した後も、prepare-commit-msg が lefthook のものとして残ることがある。pre-commit install --overwrite は default_install_hook_types の種類しか置き換えないので、ソースの読解で「作られない」と結論したレビューより手元の実物を優先し、消す前に中身を確かめた (実測。古い版が置いたというのは推測)
- `.pre-commit-config.yaml` に stage していない変更があると、pre-commit はコミットを拒否する。`-q` と出力の grep で絞っていたため気づかず、stage 済みのファイルが次のコミットへ混ざった。設定を変えるときは、設定の変更を stash してから他のコミットを作るか、設定のコミットを先にする。コミットの rc を必ず見る (実測)。unstaged の退避の挙動は ISSUE-88 の INS-72 にある
- 2026-11-15の仕分けで、別のリポジトリから届いた。gitleaks の pre-commit の recipe が `--redact` で検出の場所を出さないとき、ツールを直に叩かずに、候補の断片を `git hash-object -w` と `git update-index --cacheinfo` で index にだけ一時的に置き、同じ recipe を回して二分探索した (実測)。作業ツリーを汚さず、決められた recipe だけで検出の句まで絞り込めた。単位、欄、文、句の4段で1件に届いた (実測)。誤検知した句を記録へ引用しない件は ISSUE-133 の「セキュリティ」節に置いた

### PostgreSQL

- 「他の表を読まない」の pin は `pg_stat_xact_user_tables` の seq_scan + idx_scan で数えると効いた。`pg_stat_get_xact_numscans` は表の seq_scan しか数えず索引経由の読みを見落とす (実測、変異で確認)
- 空の表を外側に置く hash join は内側の表を開かないので、「読む」変異を join の形で作ると読みが起きない。読む変異は相手の表を起点に読む形で作る (実測)
- 並列の2セッションの検査で、B 側の SQL に「返った結果の語が期待と違えば独自の SQLSTATE で raise する」do ブロックを置くと、B の成否だけで返り値まで判定できる。判定の順序を入れ替える変異で赤になり、「例外は出ないが間違った値を返す」退行を捕まえた (実測)
- 2つの周期ジョブが同じ状態を逆向きに書く設計では、altitude の観点のレビューが「列は同じでも意味が違う」と根本を指した。意味をそろえると、周期の調整と特別な分岐がまとめて消えた (実測)
- PostgreSQL 16以降は lc_ctype と lc_collate が設定のパラメータではなく、current_setting('lc_ctype') はエラーになる。値は pg_database の datctype と datcollate から読む (実測)
- psql の \if と psql の変数で評価の切り替えを渡し、各切り替えの効き目を「その切り替えでだけ結果が変わるクエリ」で対照してから集計した (実測)
- RLS が有効でポリシーが0本の表は、GRANT を持つロールでも BYPASSRLS が無いと DELETE が例外なしに0行で終わる。前提の検査には GRANT と BYPASSRLS の両方を並べる (実測)
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。RLS 有効でポリシー0本の表を数える監査の道具は、件数と同じ実行で接続ユーザの rolbypassrls と表の owner・relrowsecurity を出すと、0行を「無い」と読める根拠になる。本番の環境で0行を報告するときの対照に使えた。陽性の対照は、行があるはずの env で別の既存の道具が数えた値と一致することで取った (実測)。仕分けたセッションの解釈: 親の項の、前提の検査に GRANT と BYPASSRLS を並べる形を、監査の0件を読むときの対照に使った形
- RLS のポリシーで引数の無い stable の関数を (select f()) で包む書き換えの検査は、deparse の正規表現ではなく、pg_node_tree を括弧の深さで読み、FUNCEXPR の祖先に SUBLINK があるかで決めた。総数を pg_proc 側の集計と突き合わせ、節の数を2通りで数えて読み落としを例外にした (実測。式ごと包む形も数えられた)。別の報告では、RLS のポリシーの中の関数の呼び出しを、deparse した文ではなく pg_policy の式木 (pg_node_tree) の :funcid から数え、既知の2件を持つポリシーを対照にして数え方が死んでいないことを確かめた。式木に出るのは直接の呼び出しだけで、関数の本体からの間接の呼び出しは別に追う (実測)
- 報告者の提案: RLS を主な層にするリポジトリで、この検査をテストに固定する
- 書き換えの等価性は、後の deparse から包みを外すと前の deparse と一字一句同じになることで示せた。ロール・コマンド・permissive も前後でバイト比較した (実測)
- インデックスが選ばれる読み方では、stable の式は包む前から Index Cond として文ごとに1回だけ評価されるので、包んでも速くならない。効くのは Filter に落ちる読み方と、行ごとに呼ばれる関数の本体から届く呼び出しだけ (実測)
- migration の `ENABLE ROW LEVEL SECURITY` を grep して RLS 必須の表を導出する方法は、表の改名 (RENAME TO) を拾えず古い名前を残し続けた。RLS のポリシーの期待値を持つ検証スクリプトの表を canonical にする方がよい (実測)
- migration で関数を置き換えたときの照合として、migration の範囲の最後の create の本体の md5 と DB の md5(prosrc) を比べた。期待値の取り出しの正しさは、適用済みの環境で「後の側と一致し、前の側と不一致」を対照に確かめた (実測)
- HEAD の全 migration で状態を作るベンチは、後から入る migration のたびに状態の検査や fixture が壊れ、気づかれないまま止まっていた (無関係な FK の追加で止まっていた)。比べる版に固定すると壊れない (実測)
- 既存の migration を最終状態の DB へ流し直す冪等性のゲートを持つリポジトリで列を drop すると、その列を名指しする過去の migration (列の単位の grant など) の再適用が止まる。過去の文を「今ある列だけに与える」動的な形へ書き換えると順に流した結果を変えずに通せるが、適用済みの本文を変える判断は人に聞く (実測)
- seed が migration の後に表の権限を付け直す構成では、ローカルの DB で「拒否されない」は証拠にならない。migration の grant だけを当て直して測り、事後に relacl を事前と一致させる (実測)
- 書き手を問わず列を null にする BEFORE INSERT のトリガを足すと、テストの fixture でも「その列に値を持つ既存の行」を作れなくなり、既存の行を書き換える関数のテストが常に0件を返す。既存の行の書き換えは migration の述語つき UPDATE にして、テストはトリガの挙動だけを pin する形にした (推測。計画段階で advisor が指摘)
- テーブル単位の `pg_dump --schema-only` の diff は、列・制約・index・RLS の有効化・COMMENT・GRANT を1回でまとめて比べられ、手書きのカタログ問い合わせより取りこぼしが少ない。カタログ側の diff は作り直したオブジェクトの OID だけが変わるので、OID の列を伏せてから比べる (実測)
- pg_dump 18系の出力には `\restrict <鍵>` / `\unrestrict <鍵>` の行が入り、鍵が実行のたびにランダムに変わる。そのまま2回の dump を diff すると、スキーマが同じでも必ず差分が出る。`grep -v -E '^\\(un)?restrict '` で外してから比べる (実測。クライアント18.6、サーバ17.6)。報告者の提案は、DB のスキーマ比較の手順やスクリプトを持つリポジトリでは、pg_dump の `\restrict` 行を除く処理を最初から入れておくこと (実測)
- DROP の前に「対象に依存する repo の外のオブジェクト (view・外部キー・ポリシー) が0件」を pg_depend で確かめる SQL は、存在する表 (外部キーとポリシーが出る) と、rollback する transaction の中で作った view の2つを対照にして、拾えることを先に確かめてから本番相当の環境へ当てた (実測)
- 対象を `to_regclass(名前)` で引いて pg_depend と結合する検査は、対象がもう無い (NULL) と結合が空になり、依存0件と同じ形の空を返す。存在の有無と行数を同じ回で別に採ってから0件を読む (実測)
- 本番 DB へ Cloud SQL Proxy で入る手順で、proxy は `127.0.0.1:<port>` (IPv4) だけで待ち受け、同じポートをローカルのコンテナ (OrbStack) が `::1` (IPv6) で待ち受けていた。psql の `localhost` は IPv6 から試すので、本番ではなくローカルの DB へつながった。起動スクリプトは「ポート使用中」を警告したが、非対話モードで続行した。DB 名が違ったので落ちて気付けたが、名前が同じなら「本番を読んだつもりでローカルを読む」になる (実測)。報告者の提案は、DB へ proxy で入る起動スクリプトは、ポートの使用中を警告で続行せず止める側に倒し、接続先を `127.0.0.1` に固定すること (実測)。ポートの選び方は ISSUE-133 の「ホスト環境」節にある
- 実装役の「Postgres で default now() の列追加は表の書き換えを伴う」という主張を、同じ版の Postgres のコンテナで pg_relation_filenode の前後を比べて反証できた。now() (STABLE) では filenode が変わらず、対照の clock_timestamp() (volatile) では変わった。既定値の列追加の重さは、版と関数の volatility で決まるので、主張を見たら対照つきで測る (実測)
- pg_trgm の類似度を使う検索のテストで、乱数の短い16進の語を fixture にすると、語どうしの trigram の偶然の一致で閾値を越え、約10%の flaky になりうる (近似シミュレーションと実際の失敗1回。実物の PostgreSQL での頻度は未測定)。対照の行が q の一部をそのまま持つときは、q の trigram を増やして底上げの比率を下げる (推測を含む)。仕分けたセッションの解釈: fixture の値の選び方で結果が揺れる型は ISSUE-88 の INS-8 の (b) と同じ族
- 2026-11-30の仕分けで、別のリポジトリから届いた (届いたのは2026-11-27)。読み取りだけの診断 SQL を、データを書き換える migration の直後の状態 (ハーネスがその migration の直前に fixture を置いて流す位置) に当てると、手で作る fixture より強い「そろった状態」の対照になる。migration と診断で同じ抽出を2回書いているときに、緩すぎる方向の食い違いが0件で出る (実測)。仕分けたセッションの解釈: 対照の状態を手で作らず、本物の migration が作った状態から取る形。検査の作り方としては ISSUE-88 の範囲にも入る
- 2026-11-30の仕分けで、別のリポジトリから届いた (届いたのは2026-11-27)。PostgreSQL の `begin read only` の中では、一時ビュー (`create temporary view`) も作れない。read only のトランザクションでは、一時表への書き込みは許されても CREATE / ALTER / DROP は全部禁止になる。診断の SQL は1本の CTE にまとめて、行の順を並べ替えのキーで固定した (実測。`cannot execute CREATE VIEW in a read-only transaction` で落ち、CTE は通る)。PostgreSQL の版は報告に書かれていない。dotfiles で確かめたこと (2026-11-30、worktree 04db704): PostgreSQL は手元で回していない。`home/.claude/references/` に `read only`・`read-only`・`postgres` (大文字小文字を区別しない) を含む行は0件で、対照の `Supabase` は `references/host-environment.md` の42行目に当たった
- 2026-12-02の仕分けで、別のリポジトリから届いた (届いたのは2026-12-01)。DB の読み取りの make ターゲットに psql の `--csv` を付ける引数を足し、出力を別のコマンドで読めるようにした (実測)。psql の `--csv` で受け、見出しの行より前 (`SET` のコマンドタグ) を読み飛ばすと、罫線つきの表を正規表現で読むより壊れにくい。proxy の起動スクリプトが `exec >&2` で全部 stderr に出していたので、stdout へのリダイレクトに混ざらなかった (実測)
  - dotfiles で確かめたこと (2026-12-02、origin/main 9d5e5e2): docs/issues と home/.claude を `git grep` で引くと、`--csv`・「コマンドタグ」・`exec >&2`・「罫線」は0件で、対照の `psql` は4ファイルの6行に当たった。`rules/testing-practices.md` は、テストから他のスクリプトや設定のデータ構造を検証するときに regex での text-parse を避ける項を持つが、射程はテストで、DB のクライアントの出力を読む話ではない
  - 仕分けたセッションの解釈: 道具自身が出す機械向けの形で受けて正規表現の読みを避ける点は、ISSUE-134 の「その他のツール」節の `just --dump --dump-format json` の項 (ISSUE-88 の INS-57 と同じ手法) と同じ向きで、対象が DB のクライアントの出力。proxy の起動スクリプトが、この節の本番 DB へ proxy で入る手順の項と同じ種類のものかは報告に書かれていない
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。SQL の述語関数が同じ型 (timestamptz) の位置引数を複数受ける形を、テーブルの行型を1つ受ける形へ書き換え、呼び出し元の plpgsql で行を1回の読みのまま渡す (実測)。plpgsql で `select d.col as org, p as props into v_row` のように record 変数1つへ行を1列として読むと、スカラーと行を1回の読みで取れ、`v_row.props` をそのまま行型の引数へ渡せた。行が無いときは record が全部 null になり、`(...) is true` でくくった述語は false を返す。PostgreSQL 17で確認した (実測)。plpgsql の `select a, p into v_scalar, v_rowtype` (行型の変数をスカラーと同じ into の並びに置く) は "is not a scalar variable" で落ちる。`p.*` にしても同じ。record 変数1つに読む形で回避した (実測)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。pg_db_role_setting の役の設定を読むとき、`pg_roles.rolconfig` は `setdatabase = 0` の行と同じ値なので、データベースに限った設定は `setdatabase <> 0` で別に読まないと、2本の問い合わせが同じものを2回出すだけになる (実測)

### サーバレスの監視と長く持つ接続

2026-12-01の3回目の仕分けで、別のリポジトリから届いた (届いたのは2026-12-01)。

- scale-to-zero のサーバレスに uptime check を足すと、インスタンスが縮まなくなり、長く持つ接続の「期限切れから立ち直れない」不具合が初めて表に出る。監視を足したら、長寿命の接続の振る舞いも一緒に疑う (実測)
  - 報告者の提案: 監視を足す変更のチェックリストに「インスタンスが縮まなくなる副作用」と「長く持つ接続の期限」の1行を入れる (実測)。同じまとめの、生存確認の口が依存先に触らない件と、インスタンス ID で並べて見えた障害の件は ISSUE-133 の「観測」節に、期限で壊れる再現テストの対照の件は ISSUE-88 の INS-165 に置いた
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-02)。本番の不具合の修正 (接続が期限切れのセッション状態を握ったまま詰まる型) を、存在しない値で認証の口を叩く遅延プローブと、ホスティングのログのインスタンス ID の連続性で確かめた (実測)。仕分けたセッションの解釈: 親の項の「期限切れから立ち直れない」不具合と同じ型の不具合を直し、その修正を確かめた続報にあたる (推測を含む。親の項と同じ不具合かは報告に書かれていない)。インスタンス ID を時刻と並べて読む点は、ISSUE-133 の「観測」節の「緑の監視」の裏の障害をインスタンス ID と時刻で並べて見つけた項と同じ手当て
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-02)。Cloud Monitoring のログ一致のアラートは、ポリシーを作った47秒後に書いたログでは鳴らず、約14分後に書いたログで鳴った (メールは1分以内)。作った直後に試験の1行を書いて「届かない」と判定すると、チャネルの故障と誤診する (実測。効き始めるまでの正確な時間は測っていない)。仕分けたセッションの解釈: ISSUE-97 の再発見の節の、ログに一致する条件のアラートを作る前に過去の既知の障害を引いて陽性の対照にした項は条件の当たり方を見ていて、作ってから効き始めるまでの遅れには触れていない

### Rust と依存の脆弱性

- Rust の依存は Dependabot のアラートだけでは足りない。GitHub の Advisory DB が RustSec の項目を全部は取り込んでおらず、Dependabot が1件しか出していない lockfile に cargo audit は22件を出した。直した証拠は件数ではなく advisory ID の集合で取り、期待した残りの集合と comm で両方向の差0を確かめた (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ型の報告が届いた。Rust の依存は Dependabot と別に cargo audit で数え直す。Dependabot は GitHub がレビューしていない advisory には alert を立てず、RUSTSEC の多くはそこに入っていない。GHSA の alias を持つものでも `gh api /advisories/<GHSA>` が404を返した。あるリポジトリで Dependabot の open が0件の Cargo.lock に cargo audit が16件を出した (実測)
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-07)。main の古い lock で cargo audit を回すには、`git show <sha>:<dir>/Cargo.lock > <tmp>` で取り出して `cargo audit -f <tmp> --json` に渡せば、worktree を作らずに前後の ID 集合を並べられた (実測)。仕分けたセッションの解釈: 親の項の、直した証拠を advisory ID の集合で取る手当てのうち、直す前の集合の取り方にあたる
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-09)。GitHub の Dependabot alerts の open 件数0を「依存に既知の脆弱性は無い」の根拠にできなかった。同じ日に cargo audit (RustSec の advisory DB) が、2〜3日前に公開された serde_json の advisory 3件と yanked の serde を報告した。Dependabot はまだ拾っていなかった。PR の外の見張りを Dependabot だけにすると、RustSec に先に載った advisory との時差のあいだは何も鳴らない (実測)。仕分けたセッションの解釈: 親の項は GitHub の DB が RustSec の項目を取り込まない側、こちらは取り込まれる前の公開の時差の側で、機構が別 (推測)
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-11)。advisory DB の問い合わせが「0件」を返したとき、過去に実際に alert になった advisory を同じ問い合わせで引いて非0を見てから、対象の0件を「DB に無い」と読んだ。RustSec の advisory (発行から5日) は GitHub の DB に0件で、Dependabot も alert を作っていなかった。PR の時に回す cargo audit だけが拾っていた (実測)。仕分けたセッションの解釈: 親の項と同じく、GitHub の DB に無い RustSec の advisory を cargo audit だけが拾った再報告。0件を読む前に必ず当たる advisory を同じ問い合わせで引いた確かめ方の型は、ISSUE-97 の再発見の節にも置いた
- 本番のバイナリに載るかを `cargo tree -i <crate> --edges normal` で見るときは、`--target <本番のトリプル>` を付けないと手元のホストのターゲットで解決される (実測)
  - 2026-11-10の仕分けで、別のリポジトリから同じ型の報告が届いた。実行時に載るかの判定は、Cargo なら `cargo tree --invert <crate> --edges normal --target <本番の triple>`。`--target all` だと本番では引かれないプラットフォーム固有の依存 (Linux 以外でだけ引かれるルート証明書の crate など) まで「載る」に見える (実測)
  - 2026-11-10の仕分けで、さらに別のリポジトリから、`cargo tree -e features` は辺の種類を置き換えず足すので normal・build・dev が混ざったまま出る、という報告が届いた。これだけを見て「dev-dependencies だけだから無害」と結論しかけた。本番で引くかは `-e normal` で別に見る (実測)。feature で API の有無が決まる脆弱性は、`-e normal` と `-e features -i` の2段で判定した
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-10)。Rust の依存の勧告が実行時に届くかの仕分けで、勧告が前提にする crate の feature が、最終バイナリで有効かを依存の registry の Cargo.toml から確かめた (実測)。serde_json の RUSTSEC-2026-0650 / 0649 は `raw_value` feature が有効なときだけ魔法のキーが特別扱いされる。自分の crate が頼んでいなくても sqlx-core 0.8.6 / sqlx-postgres 0.8.6が有効にするので、sqlx を使う Rust のサービスは全体で露出する。feature は1つのバイナリで合流するため、「自分のコードは RawValue を使っていない」は根拠にならない (実測)。報告者の提案: Rust の勧告の仕分けの手順に「勧告が feature を前提にするなら、依存木のどの crate がその feature を有効にするかを確かめる」を足す。`cargo tree -e features -i <crate>` 相当の Makefile のターゲットか共通スクリプトがあると、registry を手で読まずに済む (registry の Cargo.toml から feature の有効化を確かめた観測が根拠、推測)。仕分けたセッションの解釈: この項の下にある、feature で API の有無が決まる脆弱性を `-e normal` と `-e features -i` の2段で判定した報告と同じ判定を、registry の Cargo.toml を読んで取った形
- `cargo update -p A` が「available: 新しい版」と言いながら手前の版で止まることがある。A の新しい版が別の推移依存の新しい版を要求していると resolver が手前で止める。先に要求される側を上げてから A を当て直すと届いた。rc 0 は届いた証拠にならないので lock の版を読む (実測)
  - 2026-11-24の仕分けで、別のリポジトリから同じ症状の報告が届いた。素の `cargo update -p <crate>` は semver の範囲内の新しい版を「available」と出しながら上げず、`--precise` だけが上げた。理由は特定できていない (実測)
- 報告者の提案: Rust を持つリポジトリでは、依存の脆弱性の定期点検に cargo audit (か cargo deny の advisories) を入れる
  - 2026-11-10の仕分けで、別のリポジトリから同じ提案が届いた。依存の脆弱性の棚卸しの手順に「Rust は Dependabot の件数を根拠にせず cargo audit で数え直す」と「Dependabot の件数は manifest と lock の重複を除く」の2点を入れる (実測)。重複の除き方は「GitHub の CLI とリポジトリの管理」節にある
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-09)。報告者の提案: 依存の advisory の見張りに Dependabot alerts を使っているリポジトリでは、cargo audit などの RustSec 系の検査も定期実行 (スケジュールの CI など) に入れ、2つの DB の時差を埋めることを検討してほしい。報告者が挙げた根拠は、Dependabot alerts の open が0件の日に cargo audit が2〜3日前に公開された advisory を報告し、Dependabot はまだ拾っていなかったという観測 (推測)。仕分けたセッションの解釈: 親の提案と同じ向きで、新しいのは理由が取り込まれない項目ではなく公開の時差である点
- Rust の `std::time::Instant` は macOS ではスリープ中に進まない。同じ処理で、Instant で測った秒数と wall clock の差がスリープの区間と一致した。Instant を使うタイムアウトはスリープで誤発火しない代わりに、測った時間は wall clock より短く出る (実測)
- sqlx の query! を変える変異で、backend を権限の狭いロールの DATABASE_URL でオンラインビルドすると、他のクエリの describe が権限不足で落ちる。変異した SQL のキャッシュだけ owner のロールで prepare してオフラインでビルドすると、実行時のロールを変えずに回せる (実測)
- actix-web 4.x の Logger は、内側の middleware が Err を返すとアクセスログの行を出さないので、middleware が Err(ErrorUnauthorized) で返す401はアクセスログから消える。ログで数えたいなら req.error_response(..) などの応答として返す (ソースの LoggerResponse::poll を読んだ。実行はしていない)
- Cloud Logging では、Rust の tracing の JSON の行のメッセージが jsonPayload.fields.message に入り、textPayload の条件では一致せず0件になる。0件のとき、必ず当たるはずの過去の行 (時刻を絞った対照) も0件だったので、条件の誤りと分かった (実測)
  - 2026-12-02の仕分けで、別のリポジトリから届いた (届いたのは2026-12-01)。親の項と同じ JSON の出力では、等級は `jsonPayload.level` に入り、`severity` は大半の行で空だった。サーバレスのコンテナ実行環境のログを `severity>=ERROR` で絞ると0件になり、等級の欄ごとの件数を数えてから絞り直した (実測)。仕分けたセッションの解釈: 親の項はメッセージの欄、こちらは等級の欄で、どちらも欄の置き場が条件と合わずに0件になる形。0件を「見ていない」と読む規範の側の再発見は ISSUE-97 の再発見の節に置いた
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-10)。構造化ログ (Rust の tracing の JSON 出力) をクラウドのログ基盤のフィルタで数え、配信の前後のエラー件数を比べる (実測)。そのログ基盤の `severity>=ERROR` は、アプリが severity を写さない構造化ログでは常に0件を返し、何も見ていない検査になった (実測)。仕分けたセッションの解釈: 親の項と同じログ基盤と構造化ログの組と読める (推測)。親の項の下にある、等級が `jsonPayload.level` に入り `severity>=ERROR` で絞ると0件になった報告と同じ型の再報告
- Rust で型がその trait を実装していないことを、impl の曖昧さで E0283 にして止められる。`const _: () = { ... };` の中で trait ごと作れば同じ型に何度呼んでもぶつからず、テストのモジュールに置くとカバレッジに未到達として数えられない (実測。仕組みの impl を外すと通ることまで確かめ、型の doc が実装しないと書いた trait を一覧に載せると載せ漏れの型が見つかった)
- rustdoc の警告を CI のゲートに入れるときは --document-private-items を付ける。付けないと非公開の項目の doc のリンク切れが -D warnings でも exit 0で通り、公開しない crate ではゲートが実質何も見ない (実測。付けると unresolved link で exit 101になり、壊したリンクの探針で赤を確かめた)
- private_intra_doc_links は [workspace.lints.rustdoc] に allow と書けば全 crate で1か所で黙る (各 crate が lints.workspace を継ぐ前提)。--document-private-items でも消えず、broken_intra_doc_links は warn のまま -D warnings で落ちる (実測)
- 報告者の提案: rustdoc のゲートの作り方を Rust の rules に足す
- Rust の std::env::VarError::NotUnicode(OsString) の Display は環境変数の生の値を出すので、thiserror の #[from] VarError や {0} で起動エラーへ埋め込むと、UTF-8 でないシークレットが値ごと起動ログに残る。変数名だけを持ち値を持たない独自のエラー型を返す読み取りの関数1か所に寄せて塞いだ (実測。修正前は単体テストの出力に値のバイト列がそのまま出た)
- 報告者の提案: Rust の規範 (panic 禁止、thiserror) に「VarError をそのまま通さない」を足す
- Rust の usize::from_str は先頭の + を受けるので、Content-Length のように数字だけを許す値は、解析の前に数字だけかを見る。テストに +1 が無いと、検査を外しても緑になる (実測)
- テストで expect() を使ったら、通常の test では通るのに、lint の段 (-D clippy::expect-used をコマンドラインで渡す) で初めて落ちた。unwrap_or_else(|e| panic!(..)) で文言を保った (実測)
- Result::unwrap_or_else の closure は Err を受けるので、Ok の値を panic に出す意図では型が合わずコンパイルが通らない。expect_err(&format!(..)) を使う (実測)
- エラーの判定を Display ではなく enum の payload で行った。ユーザー向けの文言にするため payload を Display に載せない variant があると、Display の部分一致は黙って外れる (実測)
- serde の #[serde(alias = "X")] で大文字と小文字の綴りを1つの欄に受ける形は、応答が両方の鍵を同時に持つと duplicate field で親ごと deserialize が落ち、1件でも両方を持つと配列全体が読めない。綴りごとに別の欄 (rename) で受けてから1つにまとめると直った (実測)
- Option<&dyn Trait> を await をまたいで持つと future が Send でなくなり、multi_thread の runtime で使う呼び出し側がコンパイルできない。dyn Trait + Sync の境界が要る (実測)
- embedded replica で「transaction の中の読みが primary に行くか」を、read-your-writes で毎文 pull する接続の上で判別した。毎文のあとにローカルへ pull する接続では件数の比べ方は判別力を失い、pull で消えない差 (ローカルにだけある TEMP 表、transaction の中の自分の未コミットの行、BEGIN の後に別の接続がコミットした行) を見ると経路が判別でき、対照を本命より先に assert した (実測)
- libsql の1本の Connection を RwLock の読みロックで共有して複数のスレッドから読むと、文の形によって毎回 SIGSEGV になった。下層が serialized を保証していても、ラッパの層で同じ接続を並行に使うのは安全ではない (実測。Mutex で直列にすると9/9緑、読みロックに戻す変異で3/3 SIGSEGV。正確な機序は未特定)
- 報告者の提案: 接続を直列にするか、分ける規約にする
- Windows ARM の検証 VM でしか見ていなかった非決定的なクラッシュが、Mac のストレステスト (32タスク×300回、1〜2秒) で決定的に再現した。再現テストは、そのまま回帰テストとして残せる (実測)
- 静的にリンクして配るアプリで、標準ライブラリが内部で取り込む crate を、rust-src の `library/` を同梱の `library/vendor/` へ向けた `cargo metadata --offline --locked --filter-platform <triple>` で列挙した。`library/` の Cargo.toml は nightly の cargo-features を宣言するので、stable の cargo では `RUSTC_BOOTSTRAP=1` が要る (実測)
- 標準ライブラリの依存の解決だけでは一覧が合わない。配布物は `backtrace` の feature 付きで組まれており、feature を付けないと addr2line・gimli・object・miniz_oxide などが解決から消える。逆に、ワークスペースの feature の統合で、rlib の無い crate (例: hashbrown の既定の hasher) が解決に出る。rustup が配った `lib/rustlib/<triple>/lib/*.rlib` の実物を正とし、解決と両側から突き合わせると決まる。rlib の側に在って解決にも既知の「リンクされない rlib」(test、getopts、proc_macro など) にも無いものが出たら止める (実測。feature を外す変異で、6 crate を名指しして止まった)
- ライセンスの一覧の照合 (`--check`) を、rust-src の無い CI でも回る形に保てた。標準ライブラリの一覧は toolchain の版の関数なので、生成物に版を pin し、版の一致を見るだけで済ませる (実測)
- cargo の古いライセンスの綴り `MIT/Apache-2.0` (斜線) は、SPDX の `OR` だけを読む選び方では扱えない式に化け、生成が止まる。標準ライブラリが取り込む crate の中に、今もこの綴りがある (実測)
- 報告者の提案: 静的にリンクする成果物のライセンス表示を生成するリポジトリでは、cargo の依存に加えて、標準ライブラリの vendor の crate を、配られた rlib との突き合わせで数える手順を共通の手当てにする。生成物の中身を守るテストの穴は ISSUE-88 の INS-82
- cargo-audit は `.cargo/audit.toml` の `[output] deny = ["warnings"]` で unmaintained / unsound でも止められる。ignore から1件外すと ID を名指しして exit 1になることで、設定が読まれていることを確かめられる (実測)。cargo-audit 0.22.0は `[output]` を置くと `quiet` を必須にし、無いと設定の parse で落ちる。上流の example の設定ファイルにはその注記が無い (実測)
- 依存の既知の脆弱性の検査 (cargo-audit と pnpm audit) を just のターゲットにし、上流を上げる前のツリーで赤を記録してから上げる順で陽性対照を作った (実測)
- cargo llvm-cov の JSON から未到達の region を拾うとき、関数の写しごとに拾うと数十件に見える。同じ (開始行, 開始列, 終了行, 終了列) を持つ region の実行回数を全ての関数の写しで合算してから0のものを拾うと、ゲートの報告と同じ件数 (1件) になった。region の種類 (配列の8番目) が0のものだけを数える (実測)。報告者の提案は、この手順を references に置くなら「region の座標ごとに全ての写しの回数を合算してから0を拾う」を前提として書くこと (実測)
- 依存先のリポジトリの [patch.crates-io] は依存する側に効かないので、必要な patch (zed なら async-task の fork) はルートの Cargo.toml に写し、Cargo.lock で fork の rev に解決されたことを確かめる (実測)。GPUI の取り込みは GPUI の節にある
- Cargo の feature を `--all-features` で回す check がある構成で、新しい feature の中で `env!` を使うと、その環境変数を設定しない check が全部コンパイルで落ちる。値はソースの定数に置き、外の道具はソースから読む形にした (推測。実装前)
- 依存の監査 (cargo audit と pnpm audit) の exit 1 が、脆弱性ではなく監査データベースへの接続の瞬断だったことがある。ログで理由を確かめ、接続が戻ったのを見てから通しで回し直した (実測)
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。preflight の audit-deps が、依存の yanked (外の事情) と、advisory のデータベースの取得の失敗 (一時的な通信の問題) で止まり、後ろのゲートが1つも回らないまま rc 1になった。原因を切り分けてから preflight を丸ごと回し直した。yanked は別の小さな PR で先に直した (実測)。仕分けたセッションの解釈: データベースの取得の失敗の側は親の項と同じ形で、新しいのは preflight の先頭で止まると後ろのゲートが1つも回らない点。yanked を別の小さな PR で先に直した側は、ISSUE-133 の「依存とツールの導入」節の、依存の監査が外の世界の変化で赤になったら main から切った小さな PR で先に入れる項と同じ手当て
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-07)。cargo audit の advisory DB が今日の値かは、ローカルの DB の HEAD と `git ls-remote https://github.com/rustsec/advisory-db.git refs/heads/main` を突き合わせて確かめられた。cargo-audit の版によって DB は `~/.cargo/advisory-db` と `~/.cargo/advisory-dbs/<hash>/` の2か所にあるので、両方の HEAD を見る (実測)。仕分けたセッションの解釈: 親の項は DB の取得に失敗して監査が止まる側、こちらは取得できた DB が古くないかを確かめる側
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-10)。serde 1.0.229の yank の理由はセキュリティではなく MSRV のメタデータのずれ (serde-rs/serde の issue の3141・3088・3136)。lock にある yanked の版はそのまま使える (ドキュメントのみ)。仕分けたセッションの解釈: 親の項の下にある、preflight の audit-deps が依存の yanked でも止まった報告と組で読む。yanked で止まったときは yank の理由を読むと、直すまで lock の版を使い続けてよいかが決まる (推測)
- Rust の workspace で、テスト専用の構築子を自クレートへの dev-dependency (`features = ["test-support"]`) で有効にする形を採り、出荷のコードから見えないことをクレート単位の `-p <crate> --lib --bins` の clippy の段で守ろうとした (実測)。この形は resolver 3 でも `cargo clippy --workspace --all-targets` で feature が揃い、他のクレートの出荷の lib から test-support の item を呼んでも緑で通る。穴を開けるのは `--all-targets` ではなく `--workspace` (同じ起動でそのクレートのテストを作ること) で、`-p` の絞り込みが塞ぐ (実測)。テスト専用の口は feature にせず `#[cfg(test)] pub(crate)` に閉じ、それを使うテストを crate の中の `#[cfg(test)]` モジュールへ移すと、他のクレートからはどのビルドでも見えなくなり、守るためのゲートが要らなくなった。他のクレートの lib から呼ぶ変異でコンパイルが落ちることで確かめた (実測)。独立に走らせた simplify の Efficiency と Altitude の2体が同じ根本原因 (feature を作ったこと自体) を指し、当て物のゲートを外す判断の根拠になった (実測)。報告者の提案は、Rust の規範に「テスト専用の API は feature で公開せず `#[cfg(test)] pub(crate)` にして、使うテストを crate の中に置く。自クレートへの dev-dependency で feature を有効にする形は `--workspace` のビルドで unify され、出荷のコードから参照しても検出されない」を足すこと (実測)。塞ぐために足したゲートが CI の入口から届いていなかった件は ISSUE-88 の INS-120 に置いた。dotfiles で確かめたこと (2026-11-13): `rules/cargo-build-practices.md` の21〜22行目は既に、feature による除外が成立するのは1回の build invocation の中だけで、同じ feature を立てる member が1つでも居れば `--workspace` のゲートは和集合を払うと書いている。`#[cfg(test)] pub(crate)` に閉じる手当ては rules と references に無かった
- tracing-actix-web 0.7は既定の feature `emit_event_on_error` で、誤りの応答のたびに誤りの型の Debug を error (5xx) / warn (4xx) の event として出す。応答の detail を伏せても元の文言はログに残る一方、誤りの型の Debug や Display に秘匿値を入れるとそのままログへ出る (実測)。この節の、actix-web 4.x の Logger が middleware の Err でアクセスログの行を出さない項と、VarError の Display が環境変数の生の値を起動ログに残す項の隣にあたる
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。Rust で依存 crate が `#[tracing::instrument]` を引数の除外なしで付けていると、引数 (リクエストの本文など) が span のフィールドに記録され、`tracing_subscriber::fmt().json()` が各イベントに `span` と `spans` を付けて出すので、その span の中で出た warn の1行ごとに本文が2回ずつログへ載る。自前のログ行の grep では見つからず、ログ側を JSON のパスで数えて初めて見つかった (実測)。lock 済みの依存のソースを走査し、引数を除外していない `#[tracing::instrument]` と手書きの span を数えた (実測)。仕分けたセッションの解釈: 親の項と同じく依存の tracing の既定の振る舞いで秘匿値がログへ出る形で、こちらは誤りの型の Debug ではなく関数の引数が span のフィールドとして出る
- 2026-11-15の仕分けで、別のリポジトリから toolchain を上げた報告が届いた。Rust の toolchain を rust-toolchain.toml の channel で1.97.1から1.100.0へ上げた。clippy は workspace の lints で pedantic を warn にし、`-D warnings` で回している構成 (実測)。版を上げたときの clippy の新しい指摘は、`cargo clippy --workspace --all-targets --keep-going --message-format=short -- -D warnings` で全 crate の件数を一度に数えると、crate ごとに止まって何周もせずに済んだ (実測)。同じまとめの lint ごとの書き方は、この節の続きの項に置いた
- 2026-11-15の仕分けで、上の項と同じまとめから届いた。Rust 1.98 の clippy の pedantic `unused_async_trait_impl` (`.await` の無い `async fn` で trait を実装すると指摘) は、port の trait が `fn ... -> impl Future<Output = T> + Send` で宣言されていれば、実装も同じ形にして同期で求めた値を `std::future::ready(..)` で包むと `#[allow]` 無しで通る。早期 return は `if` の式にして `ready(if .. { Err(..) } else { Ok(..) })` にできる。trait が `async fn` で宣言されていても、実装を `fn ... -> impl Future<Output = T>` と書けば合う (`+ Send` を足すと宣言より狭くなるので付けない)。cloudflare の worker crate の `#[durable_object]` の実装でも wasm32 のビルドが通った (実測)。この lint の追加で古びたコメントの件は ISSUE-133 の「依存とツールの導入」節にある
- 2026-11-15の仕分けで、上の項と同じまとめから届いた。Rust 1.99 の clippy の pedantic `assert_is_empty` は `assert!(x.is_empty())` を `assert_eq!` で値が見える形にするよう求める。提案は `[] as [T; 0]` だが、`Vec::<T>::new()` と比べる形のほうが読みやすく、同じく通る (実測)
- 2026-11-15の仕分けで、上の項と同じまとめから届いた。Rust 1.100 の cargo の `unused_dependencies` (既定で warn) が、lib 本体は使わず tests/ だけが使う依存に出た。dev-dependencies へ移せば消え、lib へ一時的に書く `#[cfg(test)]` のコードからも dev-dependencies は見える (`cargo test --lib` はテスト用に lib を組むため) (実測)
  - 2026-11-23の仕分けで、別のリポジトリから同じ lint の別の面が届いた。Rust の workspace で、ある crate の依存を `cfg(target_os = "macos")` のコードからしか使っていないと、Linux のビルドでだけ cargo の `unused_dependencies` の manifest の警告が出る (cargo 1.100.0)。`-D warnings` は manifest の警告を error にしないので clippy は rc=0で通り、macOS の手元では見えない。warning の行そのものを赤にするラッパーと、Linux のコンテナでの確かめで拾えた。直し方は、その依存を target ごとの依存の表へ移すこと (実測)。報告者の提案は、Rust と macOS だけの UI crate を持つリポジトリの preflight の手順に、Linux (CI と同じアーキテクチャ) のコンテナでの warning 0の確かめを merge の前に入れること。cfg で切った依存の警告は macOS の手元で原理的に見えない (実測)
- 報告者の提案: Rust の規範へ、版つきで次の3つを足す候補にする。どれも clippy の pedantic を warn にした workspace で `-D warnings` を回すと落ちる形で、toolchain を上げたときにまとめて出る。Rust 1.98 以降は、port の trait が `impl Future` を返す形なら、await の無い実装は `async fn` ではなく `fn ... -> impl Future<Output = T>` と `std::future::ready` で書く (clippy `unused_async_trait_impl`) (実測)。Rust 1.99 以降は、空かどうかの assert は `assert_eq!(x, Vec::<T>::new())` / `assert_ne!(s, "")` で値を見せる (clippy `assert_is_empty`) (実測)。Rust 1.100 以降は、lib 本体が使わずテストだけが使う依存は dev-dependencies に置く (cargo `unused_dependencies`、既定で warn) (実測)
- 2026-11-15の仕分けで、上の項と同じまとめから届いた。Rust 1.98.0・1.99.0・1.100.0 のリリースノート (RELEASES.md、公式ブログの告知、clippy の CHANGELOG) を版ごとに読み、書き方の推奨が変わる項目を挙げた。読んだのは WebFetch の要約越しで、逐語ではない (ドキュメントのみ)。その1つが Rust 1.100 の never 型 `!` の安定化で、`Result<T, !>` のように戻り値以外の位置にも書ける。`std::convert::Infallible` は `!` の別名になり、never 型のフォールバックは全 edition で `!` になった。新しく「失敗しない」実装の Error 型を書くなら `Infallible` の代わりに `!` と書ける。edition 2024 はもともとフォールバックが `!` なので、既存のコードの書き換えは要らない (ドキュメントのみ)
- 2026-11-15の仕分けで、同じリポジトリの2つのまとめから届いた。Rust 1.100 の cargo の `[registry] global-min-publish-age` (.cargo/config.toml。公開されてからその期間が経っていない版をリゾルバが選ばない) を、サプライチェーン対策の候補として検討する。`cargo install` には効かず、index に公開時刻の無い版は抑止されないので、単独では防御にならない (ドキュメントのみ)。もう1つのまとめは、仕様を一次資料 (cargo の config リファレンス、resolver の章、リリースの告知、1.100.0 のタグのテスト) だけで調べ、反証役に URL と引用を開き直させた (ドキュメントのみ)。`cargo install` は registry から入れるとき `--locked` の有無に依らず `global-min-publish-age` を見ない (cargo の1.100のリリースの告知と PR 17335。RFC 3923 の本文は反対のことを書いており古い)。pnpm の `minimumReleaseAge` と揃えてサプライチェーンの待ち期間を入れるときは、道具の導入の経路は別に版を固定する必要がある (ドキュメントのみ)。pnpm の待ち期間は「pnpm」節、mise のツールへのクールダウンは ISSUE-133 の「依存とツールの導入」節にある
- 2026-11-15の仕分けで、別のリポジトリから届いた。Rust 1.98 の互換性の注記「UNSAFE_CODE の lint がすべての unsafe 属性で出るようになった」。`unsafe_code = "forbid"` と、マクロが unsafe な属性を生成する crate (uniffi の `setup_scaffolding!` など) を併用しているなら、版を上げたときに lint が通るかを確かめる。uniffi 0.32.2 と Rust 1.100.0 の組では通った (実測)
- 2026-11-15の仕分けで、別のリポジトリから届いた。Rust 1.100.0 の cargo では、テストのバイナリが `target/<dir>/debug/deps/` ではなく `build/<package>/<hash>/out/` に置かれる (`deps/` 自体が無くなった)。cargo-llvm-cov 0.6.19 は新しい並びを探さず、「not found object files」の警告のあと `llvm-cov export` が「No filenames specified!」で落ちる。新しい並びへの対応は cargo-llvm-cov 0.8.6 から入っており、0.9.1 で測れた。Rust の toolchain を上げるときは、cargo-llvm-cov の版も合わせて上げる。CI でカバレッジを回すなら道具の版の固定も見直す (実測)
- 2026-11-15の仕分けで、別のリポジトリから届いた。Rust 1.97.1 から1.100.0 で、カバレッジの region の切り方が変わった。同じソースを両方の版で測って突き合わせると、`unwrap_or_else(|_| ..)` のクロージャと `if let Err(e) = f()` の束縛は2 region から1 region にまとまり、ネイティブでは組まれない async 関数の中のクロージャは、実行回数0の関数として新しく記録されるようになった。ファイルごとの未到達の件数を exact で pin しているなら、toolchain を上げると触っていないファイルでも赤くなる。直す前に、旧版と新版で同じ木を測って region を行と列で突き合わせ、コンパイラの変化か新しい未到達の枝かを見分ける (実測)。この節の、cargo llvm-cov の JSON から未到達の region を座標ごとに合算して拾う項と組で読む
- 2026-11-15の仕分けで、別のリポジトリから届いた。サブディレクトリだけが持っていた rust-toolchain.toml を消し、リポジトリ直下の1つへ寄せた。rustup は親へ遡って宣言を探すので、サブディレクトリでも直下の版が選ばれる (実測。rustup show active-toolchain と、編集後の hook が起動する rustfmt の版で確認)
- 2026-11-23の仕分けで、別のリポジトリから届いた。actix-web の backend で、どの route にも当たらないリクエストは tracing の span (path の行) が付かず、logger の `"GET /path"` の行にしか残らない。漏れたリクエストを数えるときは span の行ではなく logger の行を数える。正常なら非空になる対照を先に置いていたので偽陰性に気付けた (実測)。この節の、actix-web 4.xの Logger が middleware の Err でアクセスログの行を出さない項と組で読む
- 2026-11-23の仕分けで、別のリポジトリから届いた。rusqlite の bundled (libsqlite3-sys 0.40.0、SQLite 3.54.1) は -DSQLITE_USE_URI でビルドされ、open のフラグに SQLITE_OPEN_URI を付けなくても `file:` で始まるパスを URI として解釈する。ファイル名の末尾 (拡張子) で開いてよいかを判定するコードは `file:<別のファイル>?x=/a.<拡張子>` で抜けられ、0バイトの別のファイルに書き込みが起きた。絶対パスであること (先頭が `/`) を先に要求し、最後の要素がシンボリックリンクなら断ることで塞いだ。SQLITE_OPEN_NOFOLLOW は macOS の /var → /private/var のような途中のリンクも断るので単独では使えない (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。`cargo update -p <crate>` (`--precise` でも) は、範囲の広い要求 (例: `>=0.3, <0.5`) を持つ無関係の crate の依存の版を選び直すことがある。Cargo.lock の差分を行で数え、範囲外の1行は手で戻して `cargo metadata --locked` が受け入れることを確かめた (実測)。報告者の提案は、依存の更新の手順に「Cargo.lock の差分を行で数え、範囲外の行を戻す」を足すこと (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。Rust の依存のセキュリティ更新を「直った最初の版、連鎖も要求される最小の版、どれも公開から2週間以上」で選び、束ごとにコミットを分け、各束の前に変わるはずの名前と版を書いて lockfile の差分と突き合わせた (実測)。cargo が連鎖で選ぶ「最新」は、2週間のクールダウンの規約に引っかかることがある (公開から10日の版を選んだ) (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。上の項と同じまとめから来た。lockfile の差分の検査は (名前, 版) の集合だけでなく、両方にある package の依存の辺まで比べる。cargo update / --precise で連鎖を上げてから下げると、一族の外のクレートの辺 (socket2 や windows-sys の版の付け替え) が解き直されるが、版の集合は変わらないので集合の比較では0件に見える。辺を正規化して比べる検査に直し、問題のコミットで非空・同一の版どうしで0件の両方の対照を確かめた (実測)。cargo の解き直しが収束しないときは cargo に選ばせない。土台の lockfile に、必要な package のブロックだけを cargo が作ったブロックで差し替えて組み直し、依存を解き直すビルドの前後で Cargo.lock のハッシュが変わらない (不動点) ことを確かめる。cargo は書き方の正規化 (版が1つになった依存の版の省略) だけを書き換えることがあるので、正規化後にもう一度不動点を確かめる (実測)。報告者の提案は、lockfile を書き換える作業 (依存の更新) の手順に「辺まで比べる差分」と「組み直した後の不動点の確認」を入れること (実測)
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-10)。`cargo update -p <crate>` は指定した crate 以外の版を変えなくても、Windows 向けの依存の辺 (windows-sys の版の参照) を lock の中の別の版へ付け替えることがある。本番のターゲットに載らないかは `cargo tree --invert <pkg>@<ver> --edges normal --target <本番の triple>` で確かめ、対照に全ターゲットの結果を並べる (実測)。仕分けたセッションの解釈: 親の項の、版の集合を変えずに辺が付け替わる形の再報告で、新しいのは付け替わった辺が本番に載るかを target を絞った `cargo tree` で確かめる手当て
- 2026-11-23の仕分けで、別のリポジトリから届いた。上の項と同じまとめから来た。本体の pin を上げる前に、連鎖を先に最小の版へ --precise で上げておくと、「最新まで連れて上がってから下げる」副作用の大半を避けられた (実測)。一方、同じ `cargo update -p X --precise V` を繰り返しても、鍵を外した依存の寄せ先 (lockfile に既にある複数の版のどれか) が毎回揺れ、3回で3通りに分かれた。繰り返しで収束を待つのは無駄 (実測)。この節の、`cargo update -p A` が手前の版で止まる項と組で読む
- 2026-11-24の仕分けで、別のリポジトリから届いた。依存の監査をローカルの事前ゲートだけで回し CI で回さない構成では、ブランチと無関係な新しい advisory が出た日に事前ゲートが止まり、main も同じく赤になる。直った版が公開から日が浅く、パッケージの待ち期間の規約に届かないときは、到達しないことを陽性対照つきで確かめ、消す条件を書いて除外した。cargo audit は不要になった除外を知らせないので、持ち越しの一覧へ必ず載せる (実測)。仕分けたセッションの解釈: 「pnpm」節の、pnpm audit が advisory の追加で翌日に赤くなり、外す時機を依存の更新を待つ Issue のタスクに持たせた項と同じ手当てを cargo audit で取った形。同じまとめの `cargo update -p` の件は、この節の `cargo update -p A` が手前の版で止まる項の子に置いた
  - 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-25)。cargo-audit の `.cargo/audit.toml` の ignore に残った要らない ID を検出する検査を、依存を増やさずに足した。cargo-deny への移行は採らなかった (実測)。cargo-audit 0.22.0は要らなくなった ignore を exit 0で警告も出さずに通す。設定ファイルを読ませないフラグも無い。cwd の `./.cargo/audit.toml` を探し、無ければ `$CARGO_HOME/audit.toml` を読む (同版の src/commands.rs) ので、設定の見えない一時ディレクトリから `-f <lock>` で走らせた `--json` の当たりと、tomllib で読んだ ignore の一覧の差を取れば検出できる。設定なしの報告の `settings.ignore` が空でなければ止める守りを置く (実測)。当たりは `vulnerabilities.list` と `warnings.*` の両方から集める。ignore は警告側 (unmaintained・unsound) にも置けるので、脆弱性だけを見ると正しい設定で赤になる。yanked の警告は `advisory` が null で来る (rustsec 0.31の Warning に skip_serializing_if が無い) (実測)。設定ファイルに `$CARGO_HOME` のような退避先があるツールを「設定なし」で走らせたいときは、一時ディレクトリに空の設定ファイルを置くと退避そのものを止められる。置かずに一時ディレクトリへ逃がすだけだと、ホームの設定 (別の DB の置き場など) が比較に混ざり、報告に出ない差は検出できない (実測)。仕分けたセッションの解釈: 親の項の「cargo audit は不要になった除外を知らせない」を機械で検出する手当てにあたる。同じまとめの、設定を読ませた結果を一覧に使う設計が、cwd がずれると0件で黙って緑になる件と、cwd に依存する組み立てを振る舞いで pin した件は ISSUE-88 の表、`if w.get("advisory")` の件は「Python」節に置いた
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。日次の技術情報のトリアージは、依存の advisory の見張りの代わりにならない。その日の知らせに載った advisory しか拾わず、lock を advisory DB と突き合わせる走査ではないため。preflight にだけ advisory の検査を置いたリポでは、PR が無いあいだの見張りが別に要る (実測。問い合わせた先のリポのセッションが workflow と設定を読んだ報告)。確かめ方は、他のリポに入れた「日次の技術情報のトリアージ」(reusable workflow で当日の技術情報の Issue を LLM が分類する仕組み) が依存の advisory の見張りの代わりになるかを、そのリポのセッションに問い合わせる形だった (実測)。報告者の提案: preflight にだけ依存の advisory の検査を置く構成を勧めている箇所があれば、「PR の外の見張りは別に要る」ことを添える (実測)。仕分けたセッションの解釈: 親の項は同じ構成で新しい advisory が出た日に事前ゲートが止まる側、こちらは PR が無いあいだ誰も見ていない側。この節の、依存の脆弱性の定期点検に cargo audit を入れる報告者の提案とも同じ向き
- 2026-11-27の仕分けで、別のリポジトリから届いた (届いたのは2026-11-26)。reqwest のクライアントの既定のタイムアウトより長い要求ごとのタイムアウト (RequestBuilder::timeout) が既定を上書きするかを、std の TcpListener で応答を遅らせる手作りのサーバで確かめた (実測)。reqwest 0.13.3 では要求ごとの timeout が client の既定より長い方向にも効く。既定の client が同じ遅いサーバで5秒で切れる対照と、経過時間の下限の assert を並べて pin した (実測)
  - 接続プールを共有したまま値だけ差し替える `with_timeout(&self) -> Self` の形にすると、プールの共有の設計を崩さずに経路ごとのタイムアウトを持てる。延ばす値は配線ではなくアダプタの new() の中で当てると、付け忘れの余地が無くなり getter で単体テストできる (実測)
  - mockito 1.7.2 の `with_body_from_request` に sleep を入れると応答 (ヘッダも) を遅らせられる。ただし1つのサーバーは要求を直列に捌くので、並列の観測には別のサーバーを立てる (実測)
  - dotfiles で確かめたこと (2026-11-27): references・グローバル CLAUDE.md・rules に reqwest、with_timeout、with_body_from_request はどれも0件だった。対照として mockito は references の2ファイルに当たり、どちらも応答の遅延の話ではない (testing-fakes.md の fixture の項と、testing.md の expect_at_least の項)
- 2026-11-30の仕分けで、別のリポジトリから届いた (届いたのは2026-11-30)。Rust で「match にワイルドカードの腕を書かない」という散文の規約を、clippy の lint を deny にして機械で守らせた (実測。ただし計ったのは subagent で、controller は再現していない)
  - `clippy::wildcard_enum_match_arm` に加えて `clippy::match_wildcard_for_single_variants` も deny にすると、`_` の腕が列挙子を1つしか覆わない場合も止まる。subagent が変異注入で確かめた (実測。subagent の報告で、controller は再現していない)
  - `clippy::wildcard_enum_match_arm` を単独で deny にしても、残りの列挙子が1つのときの `_` は通ってしまう。「ワイルドカード禁止」を1つの lint だけで守っているつもりになると、そこが穴になる (実測。subagent の報告で、controller は再現していない)
  - 報告者の提案: Rust のリポジトリで「match にワイルドカードを書かない」を規約にするなら、共有の lint の設定に2つの lint をまとめて入れ、変異注入で両方の場合が赤くなることを確かめた版を添える (推測。上の 2 行の観測が根拠)
  - dotfiles で確かめたこと (2026-11-30、この開発機の clippy 0.1.97): 列挙子が3つの enum に、`_` が2つを覆う match と1つだけを覆う match を書いた書き捨てのクレート (session の scratchpad に置き、確かめた後に消した) で、`-D clippy::wildcard_enum_match_arm` だけを渡すと2つを覆う側の1件だけが error になり、1つだけを覆う側は通った。`-D clippy::match_wildcard_for_single_variants` だけでは1つだけを覆う側の1件だけ、両方を渡すと2件とも error になった。`home/.claude/references/`・`home/.claude/rules/`・`home/.claude/CLAUDE.md` に2つの lint の名前は0件で、対照の clippy は `rules/rust-practices.md` の9行目と `references/premises.md` の21行目に当たった
  - 仕分けたセッションの解釈: 報告者の観測 (単独では1つだけを覆う `_` が通る) は、この開発機の clippy で再現した。確かめた版を添える提案は、グローバル CLAUDE.md の49行目 (ライブラリや toolchain の振る舞いを根拠にしたコメントには確かめた版を添える) と同じ向きで、premises.md の21行目は clippy の lint の追加で根拠のコメントが偽になった実例を持つ
- 2026-11-30の仕分けで、別のリポジトリから届いた (届いたのは2026-11-27)。外部 API の応答の欄に serde の `#[serde(default)]` だけを付けると、欄の欠落は受けるが、欄があって値が `null` や別の型のときは deserialize が落ちる。計画で型を指定するときに「欠落」と「null・別の型」を別の入力として並べないと、レビューまで見落とす。`deserialize_with` で object 以外を空に倒し、null・文字列・数値・配列の4形をテストで縛った (実測)。dotfiles で確かめたこと (2026-11-30、worktree 04db704): `rules/rust-practices.md` の14行目は、未知のバリアントと未知のフィールドの受け皿を持たせて deserialize を hard-fail させないことを書いている。欄が在って値が null や別の型の場合は書いておらず、同じファイルに `null` は0件だった。仕分けたセッションの解釈: この節の、serde の alias で2つの綴りを1つの欄に受けると両方の鍵を持つ応答で deserialize が落ちる項と同じく、応答の形の揺れを受け皿が受けきれずに落ちる形で、こちらは欄の有無ではなく値の型の揺れ
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。tracing の target は既定で `module_path!()` なので、パッケージ名ではなく `[lib] name` から始まる。パッケージ名のハイフンをアンダースコアにしただけの名前とは一致しないことがある (実測: パッケージ名 `foo-bar-baz` で `[lib] name` が `bar_baz` の crate では、target は `bar_baz::<モジュール>` だった)。`EnvFilter` の指令で依存の span を止める案は、target 名を取り違えると当たらない指令になり、エラーも警告も出ずに黙って無視されるので、何も止めないまま緑に見える。フィルタの修正のテストには、フィルタが無ければ本文が span に出ることの対照が要る (ドキュメントのみ + 実測で target 名の食い違いを確認)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。cargo-mutants 27.0.0は crate のディレクトリだけを写しへ複製するので、crate の外のファイル (リポジトリの別のディレクトリの SQL など) を `include_str!` で読むテストターゲットがあると、変異の無いベースラインがビルドに落ちて1件も回らない (実測)。`--cargo-arg=--lib` を渡して lib の単体テストだけに絞ると、クレートの外を `include_str!` で読む統合テストのターゲットを持つ crate でも回った。同じ crate で、渡さないとベースラインが1件も回らなかったこととの対比で確かめた (実測)。その場合、統合テストは変異を殺す数に入らないので、統合テストの有効性は手の変異注入で別に見る (実測)。cargo-mutants を1ファイルと関数名の正規表現に絞って回すタスクランナーのターゲットを足し、新しい純粋関数の生き残りの変異を数えた (実測)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。trait のメソッドが本番の呼び出し元を失っても、実装と spec から呼ばれていれば dead code の警告は出ない。内部のルートも match の腕として生きて見える。品質ゲートの Altitude の観点が見つけ、定義元から呼び出しを辿って確かめた (実測)。仕分けたセッションの解釈: 原文は言語を書いていないが、trait と dead code の警告から Rust と読んでこの節に置いた (推測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-10)。serde_json の RUSTSEC-2026-0650 が届くのは、信用できない JSON を `serde_json::Value` か Value を含む型へパースする箇所。リクエスト DTO の Value の欄が入口になる。外部のサービスの webhook を受けるある crate は、署名を検証してから serde_json ではない別のパーサでパースするので、その crate を通る webhook の経路は外れる (実測、ソースを読んだ)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-10)。actix-server 2.9.1 / actix-rt 2.11.0はワーカーを `stack_size` 無しの `std::thread::Builder` で立てるので、ワーカーのスタックは std の既定 (2MiB、RUST_MIN_STACK で変わる)。スタック溢れの再現テストは同じ値を明示したスレッドで回すと環境に左右されない (実測、ソースを読んだ)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-10)。serde_json 1.0.157は RUSTSEC-2026-0650 を深さの数え直しではなく、特別なキーの入れ子そのものを `Category::Data` の `unsupported nesting of RawValue` で拒む形で直している。1.0.151では2MiB のスタック (debug ビルド) で12段・約4.7KB の本文から SIGABRT になった。nextest はテストごとに別プロセスなので、スタックの溢れの再現テストを書いても他のテストを巻き込まない (実測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-10)。`cargo audit --json` の出力を 2>&1 で同じファイルに入れると、advisory-db のロック待ちの警告が先頭に混ざって jq が parse error になる。`sed -n '/^{/,$p'` で JSON の行から読むか、stderr を分ける (実測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-09)。別ブランチの git worktree で、本体と同じ CARGO_TARGET_DIR を共有して Rust のゲートを回し、worktree を消した後に本体側のブランチでビルドした (実測)。worktree と本体で CARGO_TARGET_DIR を共有すると、cargo はワークスペースの crate の成果物のハッシュを workspace からの相対パスで作るため、両方の checkout が同じファイル名の rlib/rmeta を書き合う。後から書いた側の mtime が新しいので、もう一方の checkout では fingerprint が fresh と判定され、作業ツリーにある定義が「無い」というコンパイルエラー (E0432/E0599/E0609) になる。症状だけ見るとマージの失敗に見える (実測)。共有 target の汚染に気づいた後、ワークスペースの追跡下の .rs をすべて touch して (`git ls-files -z '*.rs' | xargs -0 touch`) cargo に作り直させると、正しい中身でビルドが通った。追跡ファイルの内容は変わらないので git の差分は出ない (実測)。報告者の提案: worktree で Rust のゲートを回す手順や skill に、「CARGO_TARGET_DIR を本体と共有しない。共有したなら、本体へ戻る前にワークスペースの .rs を touch して作り直させる」を足す。根拠は、共有した target で fingerprint が fresh と判定され作業ツリーの定義が無いと言われた観測 (実測)。仕分けたセッションの解釈: ISSUE-133 の、全件ゲートと pre-push の hook が同じビルドの出力ディレクトリを同時に使ってテストバイナリを消し合う項は同時実行の形で、こちらは時間をずらした2つの checkout の書き合いで fingerprint が誤って fresh になる形
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-09)。Rust の tracing でログを読むテストに `tracing::subscriber::set_default` (スレッドに付ける購読) を使うと、並列実行で確率的に event が落ちる (数回に1回)。tracing-core 0.1.36では、購読が1つ以下のあいだ callsite の関心は最初に通ったスレッドの購読で決まって覚えられるので、購読の無い別のテストのスレッドが先に同じ callsite を通ると never になる (`callsite.rs` の Rebuilder::JustOne / has_just_one)。対照の印のログは出るのに、狙いの warn だけが出ない形で現れる (実測。機序はレビュー役が registry の source で確かめた)。テストバイナリごとに1つの global の購読 (`set_global_default`、直後に `tracing::callsite::rebuild_interest_cache()`) を付け、書き込み先だけを thread_local で振り分けると、並列実行で安定した (3つのテストバイナリをそれぞれ20回回して0失敗) (実測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-10)。Rust の xshell 0.2の Cmd::run() は子プロセスに空の stdin を渡すので、確認の入力を読む子コマンドを包む入口では入力が届かない。std::process::Command で stdin を継ぐ形にした (ドキュメントのみ。実装役の報告で、手元では未実行)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-11)。Tauri の desktop を、検証用の VM へ送るために、ホストで .app としてビルドした (実測)。Tauri の debug ビルドは、`env!("CARGO_MANIFEST_DIR")` などコンパイル時のホストの絶対パスに依る分岐を持つアプリだと、そのパスが実行ファイルに焼かれ、別のマシン (VM) ではデータの置き場を解決できない。別のマシンで動かすビルドは release にし、`strings` で絶対パスが0件であることを数えて確かめる (実測)
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-12)。手元で作った Rust の release バイナリには、依存の crate のソースの絶対パス (`~/.cargo/registry/src/...`、`~/.cargo/git/checkouts/...`、build script の `out/` の生成ファイル) が panic の場所として数百件入り、ホームディレクトリのユーザー名が載る。「焼き込んだホストのパスが0件」を確かめるつもりで単純に home のパスを grep すると、この既定の混入で非0になる。判定はアプリ固有のパス (データの置き場など) で絞る。手元のビルドは外へ配らない (実測)。仕分けたセッションの解釈: この節の、別のマシンで動かす Tauri のビルドを release にして `strings` で絶対パスが0件であることを数える項は、絶対パス全般で数えるとこの混入で非0になるので、判定をアプリ固有のパスへ絞る補正にあたる (推測)

### GPUI

2026-11-10に仕分けた分で届いた。

- GPUI は zed の公式リポジトリのリリースの rev を git 依存で固定し、toolchain をその rev の rust-toolchain.toml と同じ版にするとビルドが通った。crates.io の gpui は2025-10から止まっていて、gpui_platform は publish = false で crates.io に無い (実測)。crates.io・第三者の出し直し・公式の git rev の3つを比べた。patch が推移的に効かない件は Rust の節にある
  - 2026-11-15の仕分けで、別のリポジトリから逆向きの確かめが届いた。上流の依存 (rust-version を宣言しない git 依存) の rust-toolchain.toml に「同じ版」で合わせていた決まりを、上流より新しい版へ上げても通るかを、隔離した target ディレクトリで丸ごと clippy にかけて確かめた (実測)
- GPUI は前面にない窓を既定で33.3ms (30fps) に間引く (WindowOptions::inactive_frame_interval)。ターミナルから起動した窓は前面に来ないので、描く仕事が軽くても30fps しか出ない。測るときは inactive_frame_interval を None にするか、終了時に is_window_active を出して条件を記録する (実測)。報告者の提案は、GPUI を使うプロジェクトの測定の手順に「窓が前面か (is_window_active) と inactive_frame_interval を結果に書く」を入れること (実測)
- uniform_list の processor は、行の高さを測るために先頭の1行 (範囲 0..1) だけで呼ばれることがある。processor の range を「見えている範囲」と取ると毎フレーム揺れる。見えている範囲はスクロールの offset と viewport の高さから自分で計算する (実測)
- GPUI のアトラスは RenderImage の Arc を捨てても空かない。Window::drop_image を呼ばないとメモリが増え続ける (実測)
- 2026-11-15の仕分けで、別のリポジトリから届いた。Parallels の macOS VM で、ホストでビルドした GPUI のアプリ (起動時に Metal でシェーダーをコンパイルする形) が動くかを、スナップショットで原状を守って試した (実測)。ssh から GUI アプリを起動するとき、素のバイナリを `launchctl asuser` で起動すると権限で断られる。最小の `.app` (Contents/MacOS と Info.plist だけ) に包んで `open -n <.app> --args ...` で起動すると、GUI のセッションで窓が開く。ホスト側の `prlctl capture` で撮れ、GPUI の窓と日本語の描画が写った (実測)。macvm の skill への提案は ISSUE-132 に置いた
- 2026-11-23の仕分けで、別のリポジトリから届いた。GPUI (zed c84af5b) の `img` は、縦横比を明示しないと画像自身の比を要素の比にする。そのため `size_full()` の正方形の升でも、縦長の画像の要素は升の2倍の高さになってはみ出す。`.aspect_square()` (升の比) を明示して `ObjectFit::Contain` で収める。`debug_selector` と `VisualTestContext::debug_bounds` で要素の大きさを exact で pin でき、元の形では186x372で赤になった (実測)。報告者の提案は、画面のテストで GPUI の `img` を使う箇所には、縦長と横長の画像で要素の大きさを `debug_bounds` で pin するテストを置くこと (実測)

### Supabase CLI と外部サービスの CLI

- Supabase CLI の stack モードのネイティブのランタイム (Docker なしのローカル実行) についての報告 (ドキュメントのみ) は、コンテナランタイムの移行の前提に触るので ISSUE-118 に置いた
- 報告者の提案: CI のために Supabase を立てる目的なら、Docker のランタイムの `supabase start` の費用を先に見積もる。ネイティブは費用を下げる手段で、CI で Supabase を立てる前提を新しく作るものではない (ドキュメントのみ)
- 一晩置いた開発環境で、Stripe CLI の `stripe listen` が OAuth トークンの期限切れで終了していた。E2E の前提チェックが待受の生存を見ていたので気づけた。再ログインにはブラウザでの承認が要るので利用者に頼む (実測)
- Supabase CLI の config.toml の `port = "env(VAR)"` は整数として読まれ、整数でない値も未設定も CliConfigParseError で止まる (fail-closed)。supabase/.env も自動で読むが、範囲外の値は読み込みの段では止まらない (実測。隔離したコピーに supabase status --workdir を当てて読み込みの段だけを確かめた)
- Supabase で Data API を OFF にすると、PostgREST が番兵の schema 名で schema cache を読みに行き、postgres_logs に 3F000 の ERROR が毎時数件出続ける。害は無く、消すには schema の公開が要るので放置が妥当で、ログ監視の除外条件の候補になる (推測。ログの属性から読んだもので、周期の原因は未確認)
- Supabase の hosted で postgres は一部のシステム表の持ち主ではないが、supautils.policy_grants がそのポリシーの作り直しを許している。持ち主の判定だけで作り直せないと結論せず、この設定を読む (実測)
- Supabase の Management API の billing/addons で計算資源を変えた直後に PITR を選ぶと、400 Project is not in a healthy state で返る (再起動中)。変更と PITR の選択は分け、PITR は数分おきに再試行する。add-on の変種の識別子は .variant.id に入る (実測)
- Supabase の Management API の OpenAPI は各 operation に x-fga-permissions (fine-grained token の権限名) と x-oauth-scope を持つので、陰性の対照に使う GET がどの権限群に属するかを推測でなく引ける。Auth の設定の書き込みに project_admin_write が要るので、構築用の PAT は事実上プロジェクトの管理者になる (実測。内側のリストを AND と読むのは仮説で未確認)
- 報告者の提案: PAT を権限で絞る作業では、対応表を書く前に OpenAPI を引く
- テスト用のメール受信サービスで確認コードを取る処理が「待ち受けの起動の数秒前より後のメール」だけを見る形だと、人が先に送信すると永遠に拾えない。待ち受けを先に起動してから、合図して押してもらう順序に固定する (実測)
- ある認証サービスで、ユーザーを Backend API で削除したあと端末の資格情報でフロントの API を叩くと、client の取得は401ではなく200でセッションが空になり、所属の一覧は401になった。端末からは普通のサインアウトと区別できないので、「アカウントが消された」は secret を持つ backend で確かめる (実測。dev のインスタンスで1回ずつ)
- Resend の送信の一覧の API は full_access の鍵が要り、送信専用の鍵では401 restricted_api_key になる。読み取りだけの権限が無いので、人の目視に倒した (ドキュメントのみ)
  - 2026-11-13の仕分けで、別のリポジトリから測り方の報告が届いた。外部の API で結果を読む計画を立てる前に、存在しない id を引く副作用の無いプローブで鍵の権限を測った。送信専用の鍵だと分かったので、人に読んでもらう段を先に用意できた (実測)。仕分けたセッションの解釈: 同じサービスかは原文に書かれていない。下の箇条の報告者の提案 (鍵の権限をドキュメントで見る) に対して、こちらは実物を副作用なしに測る形
- 報告者の提案: 道具を作る前に、API が要る鍵の権限をドキュメントで見る
- `supabase db push` は未適用の migration を全部流すので、1つの PR の中で「フロントを出してから revoke」のように配信の段を分けられない (実測)。計画の並列レビューで前提を疑う観点だけが出した穴で、レビューの形は ISSUE-133 の「Claude Code の hook と委譲」節に置いた
- ローカルの Supabase Realtime は、E2E の beforeAll で psql から入れた行を、ページの購読の後に配ることがある (届く件数は実行ごとに変わる)。届いた行がクライアントの状態に入り、画面の判定 (「データあり」) が変わって、取得の失敗を見るつもりの E2E が偽の緑になった。理由は報告者の推論で、共有のレプリケーションのスロットをポーリングしているためと見ている。行が届いたこと自体は実測 (実測)。報告者の提案は、E2E を作る手順に「DB へ直接入れた fixture は Realtime で後から画面に混ざりうる」を足すこと (実測)
- Supabase CLI (2.122.0) の supabase start は、config.toml の [studio] と [analytics] を enabled = false にすると12個のコンテナが8個になる (studio・pg_meta・analytics・vector が消える)。その状態でも supabase gen types --local は動き (CLI が一時的に別のコンテナを立てる)、Edge Function の console のログは docker logs <edge_runtime のコンテナ> で見える。supabase status は STUDIO_URL を出さなくなるので、それを案内する文書は直す。切る前後で E2E と EF のテストの ID の集合を比べて確かめた (実測)
- Stripe CLI の転送 (`stripe listen` 系) はグローバルな login に依存していて、別のプロジェクトのアカウントに login し直すと、CLI は「Ready」を出したまま別アカウントのイベントを聞き続け、ローカルの webhook が黙って届かなくなる。見た目が正常なので、E2E が「DB の状態が変わらない」タイムアウトとして落ちるまで気づけない (実測)。報告者は、CLI の転送ログで転送の行が0件であることと、テストの鍵と CLI が聞くアカウントの ID の比較 (値ではなく ID だけを出す) で切り分けた (実測)。仕分けたセッションの解釈: この節の、`stripe listen` が OAuth トークンの期限切れで終了した項とは別の面で、こちらはプロセスが生きたまま別のアカウントを聞く形
- Stripe CLI の転送は、グローバルな login のアカウントではなく、プロジェクトのテスト鍵を環境変数 (`STRIPE_API_KEY`) で渡すとアカウントを固定できる。引数ではなく環境変数で渡せば ps の引数に鍵が出ない (実測)。報告者の提案: 転送を起動する共通の手順 (Makefile のターゲットなど) を持つリポジトリでは、グローバルな login に頼らずテスト鍵を環境変数で渡してアカウントを固定し、テスト鍵の接頭辞 (テストモードの鍵であること) を確かめてから起動する形を勧める (実測)
- Stripe CLI を API 鍵で固定すると、webhook の署名鍵が login 経由のときと別の値になる (再起動しても安定)。バックエンドが検証に使う署名鍵を秘密管理に持っている構成では、そちらも新しい値へ更新しないと署名の検証で落ちる (実測)
- Stripe CLI の転送ログを tail で読むと、起動時の行に webhook の署名鍵がそのまま出ている。調査で読むときは grep で行を絞るか伏せ字にしてから読む (実測)
- 2026-11-15の仕分けで、別のリポジトリから届いた。Supabase CLI の `project_id` を変えると、古い名前の volume (supabase_db_<旧名> など) が残る (実測)。ホストの掃除の件は ISSUE-133 のホスト環境の節にある
- 2026-11-27の仕分けで、別のリポジトリから届いた (届いたのは2026-11-26)。リリースの後の確認用の一時的な E2E の spec で、Supabase の SSR の cookie (`sb-<ref>-auth-token`、`base64-` の前置、`.N` への分割) から access token を取り出し、backend を直接叩いた (実測)。報告に書かれているのは試したことまでで、取り出し方の詳細は無い。同じまとめの、拒否の層を本文で見分ける件は ISSUE-97 の再発見の節にある
- 2026-11-30の仕分けで、別のリポジトリから届いた (届いたのは2026-11-27)。Supabase CLI 2.122.0の `supabase db push --db-url` は、migration のファイルごとにトランザクションで包む。手元の素の Postgres に3本 (通る・2文目で落ちる・後続) を当てると、落ちた本は表を作った文まで戻って記帳されず、前の本は残り、後の本は流れなかった。ファイルをまたいだ停止は戻らない。手元の TLS 無しの Postgres へ当てるときは URL に `sslmode=disable` が要る (無いと DbConnectError) (実測。hosted の pooler 経由では未測定)。仕分けたセッションの解釈: この節の、`supabase db push` が未適用の migration を全部流す項と同じコマンドで、こちらは途中の1本で落ちたときに、どこまで残ってどこから流れないかの形。dotfiles で確かめたこと (2026-11-30、worktree 04db704): `home/.claude/references/` に `db push` と `sslmode` を含む行は0件で、対照の `Supabase` は `references/host-environment.md` の42行目に当たった
- 2026-11-30の仕分けで、別のリポジトリから届いた (届いたのは2026-11-27)。gcloud の既定のプロジェクトが別のリポジトリのプロジェクトを指していた。`--project` を省くと、別のプロジェクトの「0件」を作業中のリポジトリの結果として読むところだった。プロジェクト ID は追跡ファイルから変数に読み、値を表示せずに毎回 `--project` で渡した (実測)。報告者の提案: クラウドの CLI を複数のプロジェクトで使う環境では、読み取りでも `--project` を必須にする規範を置く。根拠は、既定のプロジェクトが別のリポジトリのものを指していた件 (実測)。dotfiles で確かめたこと (2026-11-30、worktree 04db704): `home/.claude/` の CLAUDE.md・rules・references で `gcloud` と `--project` は0件で、対照として `gh api` は `references/tool-claude-code.md` などに当たった。このホストの gcloud の設定は、プロジェクト ID を表示しうるので読んでいない。仕分けたセッションの解釈: この節の、Stripe CLI がグローバルな login のまま別のアカウントを聞き続けた項と同じく、CLI のグローバルな既定が作業中のリポジトリと別の相手を指す形で、こちらは読み取りの結果が別のプロジェクトの0件として返る。グローバル CLAUDE.md の65行目 (検査が何を何件見たかを確かめる) の実例でもある。同じまとめの、IaC の0件を実環境の0件と読まない件は ISSUE-97 の再発見の節に置いた
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-07)。クラウドの CLI (gcloud) で、IaC で入れた設定が live に適用済みかを、--project を付けずに条件の句を数えて確かめた (実測)。gcloud の既定プロジェクト (gcloud config) はマシン全体で共有されるので、別のリポジトリの作業で切り替えた値が残る。--project なしの照合は別のプロジェクトを見て0件を返し、「未適用」の偽陰性になりかけた (実測)。IaC の変数定義 (tfvars) から対象のプロジェクト ID を引き直し、--project を明示して数え直すと、期待した句がそれぞれ1件ずつ見つかった (実測)。報告者の提案: クラウド CLI で live の状態を確かめる手順 (references や skill) に、--project / --account などの対象の明示を必須として書き、既定の設定に頼った0件を判定に使わないことを足す。根拠は、マシン全体で共有される既定プロジェクトに別のリポジトリの値が残り、--project なしの照合が別のプロジェクトを見て0件を返した件 (実測)。仕分けたセッションの解釈: 既定のプロジェクトが別のリポジトリのプロジェクトを指し、`--project` を省くと別のプロジェクトの0件を読みかけた形の再報告。新しいのは、既定がマシン全体で共有される `gcloud config` にあること、IaC の変数定義から ID を引き直して数え直したこと、提案が `--account` まで含むこと
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。Supabase の pg_cron から pg_net で Edge Function を呼ぶ構成では、関数の応答の本文が `net._http_response` に残る (観測した環境では約6時間)。読み取りだけの SQL で応答の summary を読めるので、ログの権限を持たないトークンでも周回の結果と、新旧どちらの関数が動いたか (応答のキーの集合の違い) を確かめられた (実測)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。Supabase の Logs Explorer で「関数名で絞った」結果は、Postgres の層 (pg_cron の起動の SQL) や edge function の層 (HTTP のステータス) を返し、関数の中の console 出力 (function の層) ではなかった。失敗のログを見たいときは層を指定する。また、関数の中の認可を検証する道具 (認証なしで要求を送り401を期待するもの) は、そのまま edge function の層の warning として残るので、時刻で道具の実行と突き合わせないと異常に見える (実測)。仕分けたセッションの解釈: この節の、Supabase CLI の supabase start で Edge Function の console のログを docker logs で見る項はローカルのコンテナの話で、こちらは Logs Explorer の層の選び方の話
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。Supabase の Auth (GoTrue) の版は、project の `<project URL>/auth/v1/health` を anon key の `apikey` ヘッダーで GET すると `{version, name, description}` で読める。Management API の `/v1/projects/{ref}/health` は PAT に `project_admin_read` が要り、最小権限の PAT では403になる (実測)。hosted の Supabase の Auth の版と設定、DB の前提を、書き込みをせずに読む道具 (シェル + 応答の許可リストの取り出し + read only の SQL) を作り、3つの環境で回した (実測)。報告者の提案: Supabase を使うリポジトリの hosted の読み取りの道具は、Auth の版を Management API の health ではなく project の `/auth/v1/health` から読む形を既定にする。最小権限の PAT で動くため (実測)。仕分けたセッションの解釈: この節の、Management API の OpenAPI が各 operation に x-fga-permissions を持つ項と同じく、Management API の操作ごとに要る権限の話
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。PostgREST の設定 (role の pgrst.* の設定) の読み直しを確かめる変異で、明示の `notify pgrst, 'reload config'` を外しても緑のままだった。Supabase のイベントトリガー pgrst_ddl_watch が DDL のたびに 'reload schema' を通知し、PostgREST v16.5は schema の読み直しのときにも設定を読み直すため。DDL を含まない手順では notify を外すと赤になった (実測)。仕分けたセッションの解釈: 片方を外す変異がもう片方に覆われて緑になる一般形は `rules/testing-practices.md` の「多層防御や同じ役目の処理が2か所にあると」で始まる項が持つ。新しいのは、覆う側の経路が Supabase のイベントトリガーとして既定で居る点
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-07)。GoTrue (Supabase Auth) は site_url と同じホスト名への redirect_to を、ポートが違っても許可リストなしで通す。generate_link (recovery) の action_link を curl で開いて Location を見ると、別ポートは戻り、別ホストは site_url へ倒れた。許可リストを読むだけだと「site_url のポートしか許していない」と誤読する (実測)

### Vercel

2026-11-10に仕分けた分で届いた。Vercel CLI の engines の解釈は GitHub Actions と Node の版の節にある。

- Custom Environment に紐づく環境変数は、API 上 `target` が空で `customEnvironmentIds` だけを持つ。管理画面で見つけにくいのはこのためで、REST なら `target` が空かつ `customEnvironmentIds` が1つだけの行で絞れる (実測)
- 変数が複数の env にまたがっている行を対象から外す (target がちょうど1つの行だけを消す) と、消すことで別の env を巻き込む事故を構造的に避けられる (推測)
- team で Member の権限だと、アクセストークンの scope に team が出ず、project 単位でしか作れなかった。しかも1つのトークンに複数の project を載せられず、project ごとに1本ずつ要った。REST のスクリプトは project ごとにトークンを使い分ける形にする必要がある (実測)
- CLI の認証ファイルのトークンは数日で403になっていた。CLI を依存から外したリポジトリでは、REST を手元から叩くたびに短期のトークンを作り直す運用になる (実測)。原文は事業者名を書いていないが、同じ報告の文脈からここに置いた

### LLM を組み込む機能

2026-10-31に仕分けた分で届いた。

- LLM の生成機能の回帰評価に命令に見える入力のケースを足すと、乗っ取りは0件でも、偽の区切りで入力を取り落とす形と「出力は空でいい」に半分従う形が出た。乗っ取りの有無だけでなく、出力が壊れる形も数えると守りの穴が見える (実測)
- LLM の審査役は攻撃の文面も読むので欺かれうる。出力に system プロンプトの20文字以上の文が逐語で出たかの照合を別に持つと2層目になり、その照合の段が変異注入で pin されているかを確かめると、1つ目の書き方では抜けていた (実測)
- 入力を素の文字列ではなく JSON の文字列の値として user メッセージに載せ、system で値は全部対象と定めた (推測を含む。効果は再評価の結果待ち)
- 報告者の提案: LLM へ利用者の入力を渡す機能の規約に、「入力の側から閉じられない符号化で渡す」と「回帰評価に命令に見える入力を持つ」を足す

### 正規表現の計算量

- `/\s*[\r\n]\s*/g` のような「空白の並び、区切り、空白の並び」の正規表現は、区切りを含まない長い空白で位置ごとに後戻りして、長さの2乗の時間になる (64,000文字で7秒台)。先頭に後読み `(?<!\s)` を足して照合の始まりを空白の並びの先頭に限ると線形になり、結果は変わらない (実測)。入力の検査より前に正規化を置く変更の観点は ISSUE-133、処理時間の上限の pin の形は ISSUE-88 の INS-21
- JS の正規表現で Unicode の範囲を書くとき、`\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Han}` と `u` フラグで書くと、16進のエスケープを使わずに済み、Edit ツールでもそのまま残る。範囲の意図も読める (実測。書き換え後のファイルを grep して確かめた)。16進のエスケープが Edit ツールで生の文字に化ける件は ISSUE-133

### Windows と MSI

2026-10-31に仕分けた分で届いた。

- 同じ版数の MSI の上書きは、MajorUpgrade で ProductCode が毎回変わるので旧製品の削除から新しい ProductCode でのコピーになり、REINSTALLMODE=amus で同じ版でも置き換わる。証拠はインストール先の exe のハッシュが前のビルドと違うことで、1638は ProductCode が一致したときだけ出る (実測。exe のハッシュと詳細ログで確かめた)
- 操作の前に取ったクラッシュダンプとイベントの件数をベースラインにし、操作の後に増えていないことで異常終了しないと判定し、プロセスの起動時刻が変わらないことで途中の再起動を除いた (実測)
- オフラインの起動で「ある処理が走らない」ことの判定は、ネットワークを戻す前にゲストの中のスクリプトでログを数えると、まだ走っていないだけの場合と区別できる (実測)
- ssh の既定のシェルが cmd の Windows のホストに `pwsh -Command "... | ..."` を送ると、パイプを cmd が解釈して壊れる。スクリプトのファイルを送って `pwsh -File` で走らせると確実 (実測)
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。bash の単一引用符の中に PowerShell の `''` (単一引用符のエスケープ) を書くと bash が消す。リモートの検証コマンドも .ps1 ファイルに書いて送る (実測)。仕分けたセッションの解釈: 親の項と同じ手当て (スクリプトのファイルを送って走らせる) に、リモートの cmd のパイプの解釈ではなく手元の bash の引用の解釈という別の壊れ方から着いた形
- PowerShell で `$home` を変数名に使うと、読み取り専用の自動変数 `$HOME` と大文字小文字を区別せずにぶつかる (実測)
- PDB の無いリリースビルドのクラッシュを、イベントログのフォールトのオフセットと exe の逆アセンブル (llvm-objdump、ImageBase + オフセット) で調べ、落ちた命令の並びの形から埋め込みの DB の割り当て関数を特定した。最寄りのシンボル名は無関係な名前が付くので信じない (実測)
- 報告者の提案: PDB を artifact に残さないリリースビルドでも、命令の形で特定できない場合に備えて、PDB を別の保管先 (CI の非公開の artifact など) に残す運用を検討する (推測)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。2台目の端末が要る QA を、同じ Windows VM の別のローカルユーザーで代用した。keyring と %LOCALAPPDATA% がユーザーごとに分かれ、2セッションで1プロセスずつ動いた (実測)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。別の Windows ユーザーの起動を待つとき、プロセスの有無と当日のログのファイルの有無のどちらかで発火する1分ごとのポーリングにした。起動直後に自分で再起動するアプリでも取りこぼさなかった (実測)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。`Get-ChildItem` の Length は、ほかのプロセスが書き込み中のファイルで古い値 (0) を返した。長さと中身は FileShare.ReadWrite で開いて読む (実測、Windows 11)

### Tauri と WebView2

2026-11-10に仕分けた分で届いた。E2E で Tauri のアプリの WebView2 へ Playwright を CDP でつなぐ経路の報告で、後の報告が前の報告の結論を覆している。

- Tauri 2のアプリは WebView2 に自分の引数 (`--disable-features=msWebOOUI,msPdfOOUI,msSmartScreenProtection`) を渡すので、環境変数 `WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS=--remote-debugging-port=...` を付けて起動してもポートは開かない。WebView2 のブラウザのプロセスの引数を `Win32_Process.CommandLine` で読んで確かめた。CDP で E2E をつなぐなら、アプリ側の `additional_browser_args` に足すビルドの構成が要る (実測)。最後の結論は下の HKCU の policy の項が覆している
- Tauri v2 (wry 0.55) の WebviewWindowBuilder::additional_browser_args は、値を渡すと WebView2 の既定の引数に足すのではなく置き換える (wry の webview2/mod.rs の unwrap_or_else)。CDP のポートだけを渡すと既定の無効化が黙って外れる (ソースの読みのみ)
- 環境変数 WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS は、親のプロセスで設定して直接起動しても効かなかった (Microsoft の文書は環境変数とレジストリを並べて「追記される」と書いているが、環境変数の側は外れた)。HKCU の policy (`Software\Policies\Microsoft\Edge\WebView2\AdditionalBrowserArguments` に、値の名前を実行ファイル名、値を `--remote-debugging-port=<N>`) は、Tauri の既定の引数の後ろに追記されて CDP が開いた (実測、Windows 11 ARM の WebView2 156)
- 報告者の提案: E2E の生成の手順の参照に、Tauri (WebView2) のアプリへ Playwright を CDP でつなぐ経路として「HKCU の WebView2 の policy で開く。環境変数は効かない。additional_browser_args は既定を置き換える」を足す。Tauri のアプリを持つリポジトリで同じ遠回りを踏みうる (原文に根拠の札は無い)
- 2026-11-23の仕分けで、別のリポジトリから届いた。裏にある WKWebView のウィンドウを HMR の直後に screencapture すると、前の描画のまま写ることがあった。撮った画像の中身で切り替わったことを確かめてから判定する (実測)
- 2026-11-27の仕分けで、別のリポジトリから届いた (届いたのは2026-11-26)。macOS の System Events の entire contents では、Tauri の WKWebView の中身 (ボタン等) が AX の木に出てこず、AXPress で狙えなかった (実測)。ホストの画面で目視の確認のために操作しようとした件で、座標クリックの件は ISSUE-133 の「ホスト環境」節に置いた。仕分けたセッションの解釈: 「その他のツール」節の、`prlctl send-key-event` では WKWebView の Tab がボタンへ移らなかった項と合わせると、WKWebView のボタンを外から押せなかった報告がキーボードと AX の2経路で届いたことになる
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。Tauri の updater の版の後退を `version_comparator` や `allowDowngrades=false` で止める案は効かない。comparator には latest.json の自己申告の版しか渡らず (tauri-plugin-updater 2.10.1の updater.rs:530)、minisign の署名はバイト列だけを縛るので、同じ鍵で署名した過去の資産は全部「本物」として通る。allowDowngrades は出荷済みの古い MSI の側に焼かれた設定で決まる。版を縛るには署名の trusted comment の版を読むか、配信の書き込み経路をリポジトリの外 (workload identity の連携の条件・ruleset・vault) で縛る (実測。コードを読んで確かめた)

### その他のツール

- 1Password CLI の `op read 'op://<vault>/<item>/<日付の欄>'` は、画面の表示ではなく UNIX 時刻の秒 (10桁の整数) と改行を返す。期限を判定するコードは秒の整数を読む前提で書く。値の形は実物を1回読んで `od -c` で確かめる (実測)
  - 2026-11-10の仕分けで、別のリポジトリから、`op read` は末尾に改行を付けるので `gh secret set` へパイプで渡すときは `op read -n` を使う、という報告が届いた。改行が値に入るかは未確認で、安全側に倒した (推測)。`op read -n` を `gh secret set` へ渡して値を出さずに入れる形は ISSUE-133 の秘密の値を出さない箇条の子にある
- 依存の柵 (特定のライブラリを import してよいのは1パッケージだけ) は、設定ファイルの文字列ではなくビルドツールが出す依存グラフの JSON (辺ごとに source / test の種類つき) で検査できる。標準ライブラリに同梱されたパッケージは依存グラフの JSON に現れないので、それへの直 import は柵で見えない (実測)
- mise の `github:` backend で入れた単体バイナリの CLI が npm パッケージを `deno compile` したもので、gRPC クライアントが Deno の node:http2 互換層の上で動いていた (実測。導入時の確かめ方は ISSUE-133)
- pnpm 10の「Ignored build scripts: <pkg>」の警告は、install に `--ignore-scripts` を付けると消え、lockfile も変わらない。設定ファイルの側 (package.json) で消す方法もあるが、その package.json をキャッシュの指紋に入れていると長い検査をやり直すことになるので、フラグの方を選んだ。消せることは、付けない対照で1件出て、付けた形で0件になることで確かめた (実測)
- 1Password CLI の読み出しが authorization timeout で2回続けて落ち、デスクトップアプリのアンロックをユーザーに頼むと通った (実測)
- 1Password でアーカイブしたアイテムは `op read op://...` では読めず、失効の確認にならない。`op item get <item-id> --vault <vault> --include-archive --fields <field> --reveal` なら読めるので、失効の確認は読めた長さと HTTP のコードだけを出す形にする (実測)
- 報告者の提案: 秘密を扱う手順書に、アーカイブしたアイテムの読み方を載せる
- 1Password のアイテムは vault をまたいで移すと ID が変わりうるので、`op://<vault-id>/<item-id>/<field>` の参照が「どこにも無い」になったら、まず別の vault でタイトルを引く (推測。ID が変わった経緯は確かめていない)
  - 2026-11-10の仕分けで、別のリポジトリから公式ドキュメントによる裏付けが届いた。item を別の vault へ移すと item の ID が変わり、ID で書いた op:// 参照は全部切れる。service account の vault の権限は作成後に変えられず、後から読める vault を絞るには作り直しになる (ドキュメントのみ。1Password の公式ドキュメント)
- `op item get` の失敗の出力を jq に渡すと、空入力で jq が rc 0を返し、`|| echo not found` の分岐に入らなかった (実測)
- S3 互換のストレージの DELETE が存在しない key に204を返すかは、curl の --aws-sigv4 で1本叩き、同じ認証での一覧の取得 (200) を対照に並べて確かめられる (実測)
- just はレシピの直前の最後のコメントの行を `just --list` の説明に使うので、理由のコメントを書くと説明の欄が崩れる。要約は `[doc("...")]` の属性に分け、コメントは理由だけにした (実測)
- justfile の構造は `just --dump --dump-format json` で取れ、recipe ごとの依存 (priors 付き) と本体の行が返るので、regex で text-parse しなくて済む。CI に just が無いなら taiki-e/install-action で公式のリリースを入れる (実測)。ISSUE-88 の INS-57 と同じ手法
  - 2026-11-10の仕分けで、別のリポジトリからこの手法の落とし穴が届いた。`just --dump --dump-format json` はレシピ本文の `\` で続けた行を別々の行として持つ。行単位で「この呼び出しの行が X を含む」と見る検査は、続きの行に置かれた X に届かず緑のまま通った。本文全体で見る形に変えると赤になった (実測)
  - 2026-11-15の仕分けで、別のリポジトリから依存の辿り方の罠が届いた。dump の dependencies をそのまま辿る閉包は、`&&` の後置 (本体の後に走る依存) に置いたガードも「先に通る」と数える。本体より先に走るのは先頭の priors 件だけなので、`dependencies[:priors]` で切る必要がある (実測。後置に移しても全テストが緑のままだった)
  - 2026-11-15の仕分けで、上の子と同じまとめから解釈系の読み方の罠が届いた。本文からコメント行を除いて語を探す読み方では、shebang (`#!/usr/bin/env node`) のレシピを取りこぼす。dump は shebang を本文の1行目に `#!` のまま載せるため。`[script("...")]` 属性の解釈系は本文ではなく attributes に載る。どちらも本文の語とは別に、basename で解釈系を読む必要がある (実測)
  - 2026-11-15の仕分けで、別のリポジトリから shebang のレシピの本文を検査する形が届いた。`just --dump --dump-format json` で名前と必須の引数の数を取り、`just --dry-run --no-deps <名前>` が stderr に出す本文を shellcheck にかけると検査できる。dry-run は実行せずに `{{ }}` を置き換える (just 1.59.0、macOS と Linux の runner で同じ件数) (実測)。ただし dry-run は backtick で値を作る変数を評価せず backtick の式のまま出すので、取り出した本文が本物と食い違う。本文の `{{ }}` に backtick 由来の変数を使わない決まりにすると、破ったときは SC2006 で赤になる (実測)
- CJK の Markdown で閉じない太字を探すとき、正規表現ではなくリポジトリが使う CommonMark の実装で描画し、残った太字の記号を旧版と新版で数え比べた。壊れるのは、太字の内側の端が約物で外側に文字が続く形だけだった (実測。正規表現は誤検出だらけで、描画なら対照付きで判定できた)
- 報告者の提案: CJK の文書を扱うリポジトリ向けの検査の候補にする
- 有界の探索で状態の上限に達したときに precondition で process ごと落とすと、同じ実行の他のテストの結果と要約の行が消える。印を立てて探索を止め、Issue.record でそのテストだけを落とす (実測)
- macOS の Parallels VM のアプリを人手なしに動かすには、ホストの `prlctl send-key-event` (PC のスキャンコード) が使えた。ホストの仮想キーボードとして届くのでゲストの TCC (アクセシビリティ) の許可は要らない。ゲスト内の osascript / System Events はこの許可が要る (実測)
- `prlctl send-key-event` にマウスのイベントは無い。WKWebView の Tab はテキスト欄と select にしか止まらず、Alt (0x38) を押しながらの Tab でもボタンへ移らなかった。ボタンを押す操作は人手が要った (実測。Option が届いていないのか WKWebView が見ないのかは未切り分け)
- 仕分けたセッションの解釈: 上の2件は agentic-coding-tools の macos-vm-verification の skill に関わる。報告者は skill への提案をしていない
- 1Password の API Credential 型の項目は、値のフィールド名が `credential` になる。参照は `op://<vault>/<item>/credential` で、`op read ... > /dev/null` の終了コードで値を出さずに存在を確かめられる (実測)
- fontTools (varLib.instancer と pyftsubset) の出力は書き出した時刻を含むので、SOURCE_DATE_EPOCH を固定すると作り直してもバイト列が一致する (実測)
- `ast-grep scan` は severity が error 以外のルールの違反を見つけても exit 0で終わる。`--error` を付けると全ルールを error として扱う (実測)
- `jq empty` は空のファイルと、値を2つ並べたファイルを通す。`jq -n '[inputs] | length'` が1であることを見る (実測)
- APM でサブディレクトリの skill を巨大なリポジトリから取ると、初回は190秒かかったが、残るのは124KB だった。2回目はキャッシュで0.2秒 (実測)
- MoonBit 0.10.19で String / StringView の `view(start_offset=, end_offset=)` が非推奨になり、`--deny-warn` の check が赤くなる。旧 `view` は範囲外で abort するので、意味を保つ置き換え先は `exact_view(start=, end=)`。`clamped_view` は端へ丸めるので、テストの前提が崩れたときに黙って通す (実測)。報告者の提案は、MoonBit を使う他のリポジトリで toolchain を0.10.19以上へ上げるときは、`view(start_offset=` / `view(end_offset=` / 引数なしの `.view()` を事前に grep して `exact_view` へ移す手順を、toolchain の更新の手順に添えること (実測)
- 1Password CLI の `op run --env-file` は、外から渡した同名の環境変数よりテンプレートの値を優先した。テンプレートが持つ変数を起動時の環境変数で上書きする設計は取れない (実測)
  - 2026-11-23の仕分けで、別のリポジトリから同じ型の再報告が届いた。シェルに別環境の向き先 (URL と鍵) が残ったまま `op run --env-file=<テンプレート>` 越しにローカル向けのテストを回すときの変数の優先順位を、真偽だけ出す node の probe で確かめた (実測)。`op run --env-file` はテンプレートに書いた変数だけをシェルの値より優先し、op:// の参照だけでなく平文の値 (`KEY=value`) と空の値 (`KEY=`) も上書きとして効いた。書いていない変数はシェルの値がそのまま子プロセスへ素通りする。修正前は向き先の判定が全部 false、テンプレートに平文の行を足したあとは true に変わった (実測)。報告者の提案: テンプレート経由で環境変数を注入する仕組み (op run など) を使うリポジトリでは、ローカル向けのテンプレートに向き先の変数 (BASE_URL・API の URL・鍵・Basic 認証) をローカルの値か空で明示して、シェルに残った別環境の値の素通りを塞ぐ。ただしテンプレートを通らない入口 (lint やユニットテストの target、直接のテストランナー) は塞がらないので、コード側で fail-closed に照合する層と組にする (実測)
  - 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-08)。1つの値しか使わない補助のターゲットを `op run --env-file=<テンプレート>` で包むと、テンプレートの op:// の参照を全部解き (承認ダイアログが毎回出る)、使わない秘密まで子プロセスの環境に載せる。使う値が平文の固定値なら sed でテンプレートから読み、空か op:// のときに止めるほうがよい。レビューのレーンが指摘して実測で確かめた (実測)。仕分けたセッションの解釈: この項の既存の子はテンプレートとシェルの変数の優先順位の話で、こちらはテンプレートで包む範囲が使う値より広いときの、承認の回数と秘密の露出の話
- 2026-11-15の仕分けで、別のリポジトリから届いた。just のレシピの中から just を呼び直すと、利用者の環境変数 (JUST_COLOR=always) が内側に効いて出力に色のエスケープが混ざる。内側の呼び出しには --color never を付け、確認付きのレシピに備えて --yes と /dev/null の標準入力も渡す (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。`aa extract` は、対象の型が既定の集合に無いエントリを黙って飛ばし、rc=0で0件を返す。展開の後は出力のファイルを数える (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。jq で違反の配列を `A + B + (式) as $x | C` のように `+` でつなぐと、`as` の束縛がそれまでの `+` の連なり全体を取り込み、前の違反の和が捨てられて C だけが残る。検査は緑のまま通る。`+ ((式) as $x | C)` と括弧で閉じて直した。fixture の赤の場合を行数まで pin したテストで見つかった (実測)
- 2026-11-23の仕分けで、別のリポジトリから届いた。GUI の測りで「窓が前面にある」ことを画面収録の許可なしで確かめるために、`lsappinfo front` を0.1秒ごとに記録した (実測)。`lsappinfo info -only name "$(lsappinfo front)"` は許可のダイアログ無しで最前面のアプリの名前を返し、測る回ごとに対象のアプリが前面に来たかの記録に使える (実測)
- 2026-11-26の仕分けで、別のリポジトリから届いた (届いたのは2026-11-24)。開発モードのデスクトップアプリが自己再起動すると、開発サーバ (UI の配信元) が開発ツールの終了と一緒に止まり、再起動した窓が真っ白になった。本番のビルドは UI を同梱するので起きない。実機の確認の手順では、自己再起動の後の画面を見るなら本番のビルドを使う必要がある (実測)。仕分けたセッションの解釈: 報告はデスクトップアプリのフレームワークの名前を書いていないので、特定のフレームワークの節ではなくここに置いた
- 2026-12-02の仕分けで、別のリポジトリから届いた (届いたのは2026-12-01)。`op run -- <コマンド>` は shell の関数や alias を呼べない (子プロセスとして exec するため)。関数で包んだコマンドは `op run ... -- zsh -ic <関数名>` で対話の shell に読み込ませて呼ぶ。注入した環境変数はそのまま引き継がれる (実測、Hidari が起動して動作を確認)
  - dotfiles で確かめたこと (2026-12-02、origin/main 9d5e5e2): docs/issues と home/.claude で `op run` は4ファイルの6行に当たり、どれも `--env-file` の優先順位や 1Password からの注入の話で、関数や alias を呼べない件は無かった。alias と関数の語 (「エイリアス」「シェルの関数」「関数.*(exec|子プロセス)」) で引いた当たりにも op の件は無かった
  - 仕分けたセッションの解釈: この節の `op run --env-file` の項とは別の面。`zsh -ic` は ISSUE-69 で、Bash ツールのシェルと対話の zsh で PATH の版が違う件の確かめに出てくる
- 2026-12-02の仕分けで、別のリポジトリから届いた (届いたのは2026-12-01)。ある外部の HTTP API は、id で引く呼び出しの「無い」を404、一覧の絞り込みの引数の値が無いのを400で返し分ける。SDK の HTTP クライアントは400を WARN として出すので、アプリがエラーの code (資源が無いことを表す値) で正しく受けていても、ログだけでは失敗に見える (実測)
  - dotfiles で確かめたこと (2026-12-02、origin/main 9d5e5e2): docs/issues と home/.claude で、原文の code の値は0件、400と404を同じ行に含む行も0件だった (対照の `ISSUE-97` は docs/issues で53件)
  - 仕分けたセッションの解釈: ステータスの数字や見え方ではなく本文の code で見分ける点は、ISSUE-97 の再発見の節の「401や404のステータスの数字だけでは拒否の層を区別できず」で始まる項と同じ向き。新しいのは、呼ぶ側の SDK のログの等級が、アプリが受けて処理した応答を失敗に見せる点
- 2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-09)。静的サイトジェネレータの zola で、見出しのアンカーを挿す設定のもとで h3 を足すと、サイトの CSS が h3 を想定していないためリンクの見た目で描かれた。Q&A は太字と改行で組み直した (実測)

### 地理データの処理 (osmium)

2026-11-10に仕分けた分で届いた。

- osmium tags-filter で候補を先に切り出すと、2.5GB の国単位の pbf でも数十秒で31MB の pbf になり、その後の export と集計はホストを圧迫しない大きさになる (実測)。export と集計はメモリ上限付きのコンテナで回した
- osmium export の geojsonseq は、閉じた way を LineString と MultiPolygon の両方で出す。そのまま数えると面の件数が二重になる。LineString を落としてから数える (実測)

### Quint と仕様のモデル化を支援するツール

2026-11-10に仕分けた分で届いた。後半の項目は、仕様言語のモデル化を支援するツール (デスクトップのウィンドウと MCP サーバーの2経路を持つ) の、報告の時点の版の話。

- Quint 0.33の `--backend rust` は初回に評価器を checksum なしで GitHub から取ってくるが、`~/.quint/rust-evaluator-v<版>/quint_evaluator` に先に置けば取りに行かない (プロキシを壊した HOME で確かめた)。typescript の backend は25倍遅く、仕様4本で160秒かかった (実測)
- そのツールを初めてリポジトリに当て、ウィンドウからのスキャンと MCP からの run の開始の両方を通した (実測)
- ウィンドウで始めた run はダッシュボードに running と出るが、MCP の run の一覧には出ない。進み具合はツールのデータディレクトリにあるサーバーのログが唯一確かな観測点で、tail -F に grep をかけて Monitor で見張れる。ただし intent 段階は1ファイルごとに進行の行が1行出るので、それを除外しないと通知が溢れて抑制される (実測)
- MCP から始めた run は、ウィンドウの run が Anthropic のモデルで動いていても、データディレクトリのモデル割り当てが空だと別の提供元 (Codex) へのサインインを要求して即座に失敗する。決定的なので再試行は無意味。設定の画面で推奨のモデルを選び直しても、保存されるのは空の上書きで、MCP の経路は変わらず失敗した。画面に推奨と出るモデルは表示時に計算される既定値で、空の上書きをウィンドウの経路は Anthropic に、MCP の経路は Codex に解決している様子 (報告者はツール側の不具合の疑いと書いている)。回避はウィンドウから run を始めて、結果を MCP で読むこと (実測)。報告者の提案は、そのツールを他のリポジトリへ展開する前に、MCP の経路で run が1回通ることを確かめる手順を足すこと。Codex を使わない環境では、現状 run はウィンドウから始める運用になる (実測)
- 同じツールの CLI の status は、ウィンドウのサーバーが正常に動いている状態でも、サーバーの実行ファイルを見つけられずに No such file or directory のエラーで provider と usage の行を出せなかった。実行ファイルはデータディレクトリの bin/ にあり、CLI がそれを見つけられていない様子 (報告者はツール側の不具合の疑いと書いている) (実測)
- そのツール向けの skill は、手順 (setup → ランク付け → run の開始) と troubleshoot の表が丁寧で、エラー文言から該当行を引ける。一方で「ウィンドウの経路は動くが MCP の経路だけ provider で落ちる」状態は表に無く、自分で両経路を通すまで分からなかった (実測)
- コンポーネント1つのモデル化を始めても、最後のスキャンからツリーが変わっていれば、先にリポジトリ全体のスキャンと intent 抽出がやり直される (その報告では intent の reader が約450、agent のセッションが1秒で80超)。開発中の作業ツリーで裏で回すとそのたびに全体を読み直すので、ツリーが落ち着いた時点 (PR の前など) に回すのが向く (実測)
- スキャンが作るコンポーネントマップは、テストファイルを本体と別のコンポーネントへ割り当てることがある (例: backend のエンドポイントのテストが desktop 側のコマンドのコンポーネントに入った)。ランク付けに使う前に、変更の多いコンポーネントに割り当てられた本体とテストのパスの一覧を目視する (実測)
- 2026-11-15の仕分けで、別のリポジトリから届いた。quint-connect 0.1.2 (Quint のトレースを Rust の実装に流して比べる crate) が、pin している Quint 0.33.1 で動くかを、同梱の例のテストと変異注入で試した (実測)。例のテストは、件数ではなく、例の実装の1か所を壊して「State invariant failed」で赤くなることで、トレースと状態を本当に比べていると確かめた (実測)。ISSUE-88 の INS-95 (Quint の検査に陽性対照を並べる) の隣
- 2026-11-23の仕分けで、別のリポジトリから届いた。Quint 0.33.1の rust の評価器は Set の fold を、文字列の昇順ではない固定の順 (seed やプロセスに依らない) でたどる。仕様の fold の結果が順に依存すると、実装とトレースで突き合わせるテストが食い違う。仕様に順を List で明示し、その List が集合を過不足なく覆うことを invariant にした (実測)
- 2026-11-30の仕分けで、別のリポジトリから届いた (届いたのは2026-11-27)。Quint 0.33.1の字句は日本語の識別子を受けない (`run <日本語の名前> = ...` で QNT000 token recognition error)。テスト名を日本語にする規約のプロジェクトでも、Quint の run の名前は ASCII にして、中身は日本語のコメントで書くしかない (実測。委譲先の実装役が確かめた結果で、私は再現していない)。報告者の提案: テスト名の言語をプロジェクトで決める規約に、「Quint の識別子は ASCII だけ (0.33.1)」の例外を足す。根拠は、日本語の run の名前が QNT000 で落ちた件 (実測)。dotfiles で確かめたこと (2026-11-30、worktree 04db704): このホストの quint の shim は版が設定されておらず (mise の No version is set)、字句の挙動は確かめていない。`home/.claude/` の CLAUDE.md・rules・references で「テスト名」を含む行は3件 (`references/testing-mutation-harness.md` の15行目、`references/observation-checks.md` の28行目、`references/observation.md` の144行目) で、どれも変異の結果やテストの ID の読み方の話だった。テスト名の言語を決める規約は無い。仕分けたセッションの解釈: グローバル CLAUDE.md の188行目がプロジェクトごとに確定させるのはログとコメントの言語で、テスト名の規約は報告元のリポジトリの側にあると読める (推定)。同じまとめの、`quint test` が名前の末尾で run を拾い0件でも rc=0で終わる件は ISSUE-97 の再発見の節に置いた

### CodeSandbox で上流への再現を作る

2026-11-04に仕分けた分で届いた。上流の OSS への Issue の Bug Report テンプレートが求める「動かせる最小再現へのリンク」を、CodeSandbox に API で作った報告。旧系統の define API と、SDK API の `POST https://api.codesandbox.io/sandbox` の両方を試している。

- SDK API の `POST /sandbox` に `{title, privacy, template, files: {path: {code}}}` を送ると、API トークンが紐付くチームのワークスペースにサンドボックスができる。define API で作ったものは匿名になり、チームの一覧に出なかった (実測)
- ブラウザで動かすだけの再現は `template: "static"` と import map で esm.sh の版を固定するのが確実だった。bundler に依存しないので、Preview を開いた瞬間に結果が出る。作る前に手元で `python -m http.server` で配信して、実ブラウザで同じ結果になるのを確かめてから1回で作った (実測)
- 再現の台本はバグの実行と、原因の手順だけを外した対照の実行の2本を並べて出す形にした。メンテナが一目で原因の手順を特定できる (実測)
- `POST /sandbox` で `template: "vanilla"` を渡すと500 (Internal Server Error) になった。Vanilla テンプレートの内部名は `parcel` (実測)
- API で作るときは `sandbox.config.json` の template が無視され、本文の `template` だけで決まる。未指定だと package.json の scripts から nodebox と推定され、台本が実行されない (実測)
- `parcel` テンプレートは CodeSandbox 側の babel-transpiler の worker が NetworkError で読めず、Preview が止まった。CodeSandbox 側の問題か閲覧側の問題かは切り分けていない (実測。原因は推測)
- define API で `"template": "node"` を指定しても Browser Sandbox になり、ターミナルが無い。Browser Sandbox から VM Sandbox へ変換する節は公式ドキュメントでコメントアウトされていた (実測 / ドキュメントのみ)
- CodeSandbox の API にはサンドボックスを消す手段が無く、試作のたびにダッシュボードで手で消す手間が出る (ドキュメントのみ。OpenAPI に DELETE が無い)
- codesandbox.io の UI と公開 API は WebFetch や curl だと Cloudflare の403になる。ドキュメントは GitHub の `codesandbox/docs` のソース、API の仕様は `codesandbox/codesandbox-sdk` の `openapi.json` から読める (実測)
- 報告者の提案: 上流への Issue の再現を作る手順 (チームに作る API、static + import map、手元で確かめてから1回で作る、バグと対照を並べる) を、OSS へのバグ報告を支援する skill の候補として検討する (実測)。skill を作るなら置き場は agentic-coding-tools になる (仕分けたセッションの解釈)
- Preview の確認に claude-in-chrome を使った報告は「Playwright Test Agents とブラウザの MCP」節に置いた

### macOS のディスクイメージと外付けのファイルシステム

2026-11-15に仕分けた分で届いた。

- 2026-11-15の仕分けで、別のリポジトリから届いた。外付けディスク (APFS と exFAT) を前提にした SQLite の検証を、物理ディスクの代わりに hdiutil の sparse のディスクイメージを /Volumes にマウントして回した (実測)。ディスクイメージはファイルシステムのドライバを本物の外付けと同じ経路で通すので、ロック、WAL の -shm の有無、kill -9 からの戻りのようなファイルシステム側の振る舞いの検証には使える。fsync の速さや抜いたときの耐え方は中身の置き場 (内蔵 SSD) のものになるので、デバイス側の検証の代わりにはならず、結果は節を分けて書くのがよい (実測)。報告者の提案: 外付けストレージの検証が要るとき、物理ディスクを待つ前にディスクイメージでファイルシステム側だけ先に片付け、デバイスにしか無い性質 (fsync の速さ、抜いたときの耐え方) だけを物理ディスクの手作業に残す進め方を、検証の手当ての参照に足す (実測)。SQLite の -shm の有無を対照つきで確かめる項は ISSUE-133 の観測の節にある
- exFAT のディスクイメージは `hdiutil create -size 1g -layout NONE -type SPARSE` で空のイメージを作り、`hdiutil attach -nomount` で出た device が `diskutil info` で Virtual: Yes と大きさの一致を確かめてから `diskutil eraseDisk ExFAT <名前> MBR /dev/diskN` をかけると作れた (実測)。`hdiutil create -fs ExFAT` は「その操作は許可されていません」で失敗した。理由は切り分けていない (実測)。`diskutil eraseDisk ExFAT` はボリューム名が長いと「valid volume name ではない」で失敗し、14文字で失敗して9文字の大文字で通った (実測)
- macOS 26 では exFAT は FSKit のドライバでマウントされ、mount の属性に fskit と出る。SD カードでもディスクイメージでも同じだった (実測)
- exFAT のディスクイメージでは SQLite の synchronous=NORMAL の書き込みが824tx/sと遅かったが、同じ FSKit の exFAT の実物の SD カードでは5,600tx/s出た。ディスクイメージの速さをファイルシステムの速さと読まない (実測)
- exFAT は拡張属性を持てないので、macOS がファイルごとに4KBの `._<名前>` (AppleDouble、中身は com.apple.provenance) を作る。exFAT のフォルダを一覧・監視するコードは `._` を除く必要がある (実測)
- SD カードでは SQLite の synchronous=FULL と FULL + fullfsync の速さが変わらず、fullfsync がカードのキャッシュまで届いているかは速さからは分からない (実測)
- ディスクイメージを外すときは `hdiutil info` の image-path と device の対応を見て `hdiutil detach /dev/diskN` で外すと、保護しているマウント先のパスをコマンドに書かずに済む (実測)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。macOS 26で、APFS と exFAT のディスクイメージ上の renamex_np(RENAME_EXCL) と getattrlist の VOL_CAP_INT_RENAME_EXCL を C の書き捨てで測った (実測)。macOS 26の exFAT (mount に fskit と出る) は VOL_CAP_INT_RENAME_EXCL を valid=1、capability=0 と申告する。renamex_np(RENAME_EXCL) は、行き先が無いと ENOTSUP で何も動かない。行き先があるときは EEXIST が返るが、能力の申告が「持たない」なので、確かめと置き換えが1手である証拠にはならない。上書きしない移動を exFAT でもしたいなら、mkdir で行き先を排他に取ってから、自分が作った空のフォルダへ rename する形などの代わりが要る (実測)。報告者の提案: ファイルを動かす機能の設計の参照に「macOS の exFAT は RENAME_EXCL を持たない (macOS 26の実測)」を足す。上書きしない移動を前提にした設計は、外付けで崩れる (実測)。仕分けたセッションの解釈: この節の、macOS 26では exFAT が FSKit のドライバでマウントされ mount の属性に fskit と出る項の続き
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。「確かめてから rename」の隙は、APFS の2スレッドの競争で20,000回中18,941回、空のフォルダを黙って置き換えた。renamex_np(RENAME_EXCL) では0回だった (審査役と設計役の実測)。審査役が設計役の主張を実際に動かして反証した。たとえば「上書きしない rename なら事前の確かめは要らない」に対し、行き先が元と同じ場所だと RENAME_EXCL でも0 (成功扱い) が返ることを見つけ、事前の確かめを残す結論に直した (実測)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。macOS 26の exFAT では、0バイトのファイルの ino が u64::MAX から順に下がる作り物の値になり、同じファイルを指す印として使えない。中身のあるファイルとフォルダの ino は、rename の前後とマウントし直したあとで保たれた。ファイルの同一性を ino で見る設計は、exFAT の空のファイルで崩れる (実測)
- 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。別のボリュームへの renamex_np(RENAME_EXCL) は、行き先に同じ名前があると EXDEV より先に EEXIST を返す。読み取り専用のボリュームでは EROFS (実測)

### macOS の画像の色と ICC

2026-11-15に仕分けた分で届いた。

- 2026-11-15の仕分けで、別のリポジトリから届いた。ICC の無い sRGB の JPEG に、画素を変えずに sRGB の ICC を埋め込んで、ビューアの色の扱いを切り分けた (実測)。JPEG に ICC を埋め込むときは、SOI の直後に `FF E2` の APP2 セグメント (`ICC_PROFILE\0` + 通し番号1 + 総数1 + プロファイル本体) を差し込むと、画素を1ビットも変えずに埋め込める。埋め込めたかは APP2 の ICC_PROFILE の数で確かめる (実測)
- macOS で同じ写真の sRGB 版と Display P3 版を ColorSync (`sips -m`) で変換してから画素の差を数え、目の判定の代わりにした (実測)。色の正しさの判定は、目ではなく ColorSync で変換した画素と比べる数字で行うと揺れない (実測)
- macOS の `sips --embedProfile` と `sips -m` は、sRGB のプロファイルを渡すと JPEG を再圧縮するだけで ICC を書かない (APP2 が0件のまま、画素は平均0.7/255ずれる)。`sips -g profile` は埋め込みが無くても sRGB と答えるので、それでは確かめられない (実測)。報告者の提案: macOS の画像ツールでの ICC の埋め込みは sips に頼らず、APP2 を直接差し込むか別の道具を使い、APP2 の数で確かめる手順を、画像を扱うリポジトリ共通の参照に置く (実測)。仕分けたセッションの解釈: `sips -g profile` が埋め込みの有無ではなく既定の解釈を答える形は、dotfiles のメモリの「自己申告は設定を答える」と同じ型
- macOS のプレビュー.app は ICC の無い JPEG を sRGB として扱わず、同じ画素に sRGB の ICC を埋めたコピーとは違って見えた。「ICC 無し = sRGB」とみなすアプリ (ブラウザと同じ扱い) の表示は、プレビューと食い違う (実測、目視)

### macOS のファイル名の Unicode 正規化

2026-11-15に仕分けた分で届いた。

- 2026-11-15の仕分けで、別のリポジトリから届いた。Finder から窓へドロップされたファイルのパスは NFD で渡ることがある (濁点が結合文字に分かれる)。パスやファイル名を文字列で比べるところは正規化をそろえないと、見た目が同じでも一致しない (実測)。報告者の提案: ファイルのパスを比べるコードには NFC / NFD をそろえる規約を、macOS を対象にするリポジトリ共通の注意として置く (実測)

### macOS の名前解決 (.local と mDNS)

2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-12)。

- /etc/hosts から `.local` の名前の `::1` の行を消すと、名前を引くたびに約5秒待つようになった。`.local` は mDNS の名前空間なので、hosts に AAAA の答えが無いと macOS が mDNS のマルチキャストで探しに行く。`::1` の行には AAAA を即答して止める隠れた役目があった (実測)

### macOS のファイルの監視 (notify と FSEvents)

2026-11-23に仕分けた分で届いた。

- 2026-11-23の仕分けで、別のリポジトリから届いた。notify 8.2.2の macOS FSEvents (APFS) は、ファイルを書いている間にイベントを出さず、作成時と閉じたときの2回だけだった。「最後のイベントから一定時間静か」のまとめ方では書きかけを読む。代わりに観測時に更新日時を見て「書かれている途中」を判定した (実測、委譲先の測り)。同じ環境で、監視を始める20ms未満前の変更が始めたあとにイベントとして届いた。監視のテストは時間待ちでなく、合図のファイルの束を待ってから操作する形にすると安定した (実測、委譲先の測り)。notify 8.2.2の FSEvents の callback は FFI の境界で panic を受け止めず、UTF-8 でないパスや未知のフラグで panic すると run loop のスレッドだけが死に、watcher の drop が戻らなくなる (実測、委譲先の測り)。止める側は手放しを別スレッドで行い、待たない形にした

### macOS のファイルの来歴 (com.apple.provenance)

2026-12-19の仕分けで、別のリポジトリから届いた (届いたのは2026-12-12)。

- macOS のファイルの拡張属性 `com.apple.provenance` の ID を `/var/db/SystemPolicyConfiguration/ExecPolicy` の `provenance_tracking` (root が要る) で引くと、そのファイルを作ったアプリの bundle id と署名が分かる。上書きでは更新されないので、最後に書いた主ではなく作った主を示す (実測)。仕分けたセッションの解釈: 「macOS のディスクイメージと外付けのファイルシステム」節の、exFAT では macOS が com.apple.provenance を `._<名前>` (AppleDouble) に持つ項と同じ属性

### Terraform の plan と state

2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-04)。

- terraform plan の判定を「差分が狙った resource の1か所だけ」にしておくと、コードにも live にもあるのに state にだけ無い resource のような前からのずれが apply に紛れ込まない (実測)
  - 仕分けたセッションの解釈: 前後の差分を狙ったものだけに絞って判定する考え方は、この Issue の「GitHub の CLI とリポジトリの管理」節の、必ず変わるキーを jq の walk で落としてから diff し残った差分だけを読む項と同じ向き

## タスク

- [ ] 項目ごとに、dotfiles の references へ入れる価値があるか (どのリポジトリの作業で読まれるか) を決める。入れないものは理由を書いて落とす
- [ ] 入れるものは references のどのファイルに置くかを決め、版や仕様に依存する記述には届いた日付を残す
- [ ] 技術領域ごとの references を dotfiles に持つか、各リポジトリの CLAUDE.md や skill に持たせるかを決める (ISSUE-97 の配る対象の棚卸しと重なる)
- [ ] private のリポジトリの Pages と gh-pages の残りを確かめる手順を、どこかの棚卸しに入れるかを決める
- [ ] グローバルの gitignore に `.playwright-mcp/` を足すかを決める
- [ ] 「Cloudflare Workers のログと API のトークン」節の2026-11-24の項の報告者の提案 (アカウント単位の Audit Log を見張る仕組みを個々のリポジトリの外に置く) を、別の Issue として起票するかを決める。仕組みの新設なので references の候補とは別に扱う

## 関連

- ISSUE-133: 同じ受け箱から届いた、技術領域に閉じない知見
- ISSUE-97: 集めた知見を磨いて配る工程
- ISSUE-88: 検査と変異注入の知見。このファイルの項目のうち pin の作り方にあたる部分は ISSUE-88 の INS にあり、各項目から番号で参照している
- ISSUE-118: コンテナランタイムの移行。Supabase CLI のネイティブのランタイムの報告を置いた
- ISSUE-136: global の mise に `.node-version` を読ませるか
- ISSUE-101: apm の pin の遅れの告知。github-actions の ecosystem で Dependabot の cooldown が使えない件を参照した
- ISSUE-124: apm-install-guard の誤検知。Python の shlex の項から参照した
- ISSUE-123: chrome-devtools の take_screenshot の filePath。chrome-devtools-mcp の evaluate_script の項から参照した
- ISSUE-132: 受け箱に届いた skill の改善提案。`gh pr checks --watch` の項 (CI の待ち方) と、GPUI の節の macvm で GUI アプリを起動する項から参照した
- ISSUE-140: settings.local.json の配置。`disabledMcpjsonServers` の項から参照した
- ISSUE-131: node のセキュリティ修正が pin へ届かない件。node の security の照合の項から参照した
