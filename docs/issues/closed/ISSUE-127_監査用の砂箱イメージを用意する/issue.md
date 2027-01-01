---
status: closed
---

# feat: 監査用の砂箱イメージを用意する

## クローズ理由 (2027-01-02)

ISSUE-114 へまとめた。security-audit の使い方を決める作業の一部。残っていたタスクのうち引き継ぐものは、まとめ先のタスクへ移した。

## 背景

security-audit skill (ISSUE-114 で試用中) は、対象のコードを動かして境界の越えを再現したものだけを確定にする。動かすには、上流の SKILL.md の Universal execution safety 節が挙げる制御をすべて OS で強制する砂箱を要求する。

2026-10-20 に他リポジトリのセッションから届いた試用の報告では、この砂箱を用意できず、確定は0件で候補がすべて要検証で止まった (ISSUE-114 の「full audit の試用記録」節)。

- macOS の素の環境 (sandbox-exec) では、メモリとディスクの上限を強制できない (報告者が確かめた)
- コンテナなら `--network none`、`--read-only`、`--memory` などで足りる (報告者の見立てで、イメージが無く動かしていない。報告元は OrbStack の docker を想定していた)。対象の言語の toolchain をオフラインで動かせるイメージが無かった
  - 2026-11-13の仕分けで、別のリポジトリから同じ要件の報告が届いた。security-audit の skill は、対象のコードを動かすのに OS で隔離した sandbox (外への通信を切る、対象とツールチェーンを読み取り専用にする、書けるのは scratch だけ、空の環境から許可した変数だけを入れる、CPU・メモリ・プロセス・ディスク・時間の上限) を要求し、無ければソースを読むだけになって、見つけ物の実測が needs_validation 止まりになる。同じ場所は、CI (ubuntu) を手元の Linux で再現するのにも使える (ブラウザの revision が変わる依存の更新などを、push の前に Linux で確かめられる)。macOS の手元には apple/container 1.6.0 が入っているので候補になる。ただし上の条件のうち、外への通信を完全に切ることと読み取り専用のマウントを1.6.0のどのフラグで満たせるか、arm64 の Linux のイメージで Playwright の Chromium が動くかは確かめていない。報告者の提案は、作るなら4つの条件を満たせることを実測で確かめてからレシピにし、各リポは just のレシピから呼ぶだけにすること (推測)。dotfiles で確かめたこと (2026-11-13): この開発機の `container --version` は 1.6.0 で、`container run --help` の文面には `--read-only`、`--mount` の `readonly`、`-m, --memory`、`-c, --cpus`、`--tmpfs`、`--no-dns` があり、`--network` は名前を取る形で `none` という値は書かれていなかった。help を読んだだけで、コンテナは1つも動かしていない。ランタイムの選定は ISSUE-118 の結論に従う
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。security-audit スキルの full audit mode が求める OS の砂箱を、ローカルのコンテナ（docker 互換）で組んだ。目的は、前回の実行で砂箱が無く標的のコードを一度も動かせなかったのを解くこと (実測)。docker run に `--network none`、`--read-only`、`--cap-drop ALL`、`--user` 非 root、`--memory` と `--memory-swap`、`--cpus`、`--pids-limit`、`--ulimit fsize`、build の置き場を size 付きの tmpfs、ソースと依存の写しを `:ro`、書ける場所は agent ごとの scratch の bind だけ、entrypoint を `env -i` にして allowlist の変数だけを渡し、`timeout --signal=KILL` で時間を切る形で、スキルの4つの制御がそろった。探針で、外向きの接続が Network is unreachable、ソースと image と依存への書き込みが Read-only file system、ホームのディレクトリが見えないことを確かめた (実測)。砂箱から artifact を昇格する親の側のコードを、パスを開き直さずに O_NOFOLLOW と dir_fd で1段ずつ辿り、fstat で通常ファイル・リンク数1・大きさの上限を見て、行き先を O_EXCL で作る形で書いた。symlink、ハードリンク、上限超え、FIFO、symlink 越しのディレクトリ、`..`、絶対パスの7つの陰性対照を全部捨て、通常ファイルの2つの陽性対照だけを昇格した (実測)。報告者の提案: security-audit スキルを回すリポ向けに、この docker run の形（制御ごとのフラグ）と、O_NOFOLLOW と dir_fd で辿る昇格のコードを共通の道具として置くと、各リポで砂箱を組み直さずに済む。根拠はこの docker run の形と昇格のコードの実測 (実測)。仕分けたセッションの解釈: 親の項の「コンテナなら足りる」という見立て (動かしていない) を、docker 互換のコンテナで実際に組んで確かめた報告にあたる。提案は2026-11-13の子の「4つの条件を満たせることを実測で確かめてからレシピにし、各リポは呼ぶだけ」と同じ向き
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。Rust の依存は、ホストで `cargo vendor --offline --locked` を回してホストの registry のキャッシュから写し、コンテナには `:ro` で渡し、CARGO_HOME の config で vendored-sources へ置き換えると、ネットワークなしで workspace のテストが通った（2つの crate で1000件超が緑） (実測)。仕分けたセッションの解釈: タスクの「対象の言語の toolchain と依存をオフラインで持つイメージの作り方を決める」の、Rust の依存についての1つの答えになる
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。rust-toolchain.toml が target（wasm32 など）や component（clippy など）を求めるリポでは、image に同じ版の toolchain が入っていても rustup が足りない部品を取りに行き、読み取り専用の image では「could not create temp file ... Read-only file system」で止まる。RUSTUP_TOOLCHAIN で入っている toolchain の名前（版と triple）を名指しし、RUSTUP_AUTO_INSTALL=0 を渡すと取りに行かずに通った (実測)
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。手元にある rust の image が amd64 だけだと、arm64 のホストではエミュレーションで動き、小さな crate の build とテストでも1〜2分かかる。砂箱の中では取得できないので、image は前もって arm64 のものを置いておくとよい (実測。arm64 の image は試していない)
  - 2026-12-18の仕分けで、別のリポジトリから届いた (届いたのは2026-12-03)。砂箱のコンテナの中で `timeout --signal=KILL 850` を付けたのに、subagent が起動した1件が約1時間40分動き続けた（原因は特定できず、同じ形の再試では5秒で切れた）。docker run に `--name` を付け、ホスト側で `sleep 秒+60; docker kill 名前` の見張りを置くと、中の時間切れが効かなくても止まる。長い無音は ps より docker top と作成時刻で見ると早い (実測)。仕分けたセッションの解釈: タスクの「資源の上限とネットワークの遮断が実際に効くことを、超えるプローブを中で動かして確かめる」の時間の上限にあたり、コンテナの中の上限だけでは止まらない場合があることを示す

砂箱が無い限り、どのリポジトリで回しても確定まで進めない。

## タスク

- [ ] security-audit の砂箱の要件を上流の SKILL.md から読み、項目ごとに満たし方を決める
- [ ] 使うコンテナランタイムを決める。OrbStack から apple/container への移行を確かめる ISSUE-118 の結論に従う
- [ ] 対象の言語の toolchain と依存をオフラインで持つイメージの作り方を決める。言語ごとに作るか、対象のリポジトリから組み立てるか
- [ ] 資源の上限とネットワークの遮断が実際に効くことを、超えるプローブを中で動かして確かめる

## 関連

- ISSUE-114: security-audit の試用。この Issue はそこから切り出した
- ISSUE-118: コンテナランタイムの移行。砂箱のランタイムの選定はその結論に従う
