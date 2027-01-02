# この Brewfile が宣言する範囲 (canonical はここ。ほかの場所には書き写さず、ここを参照する)
# - リポジトリの検査とテストに要るコマンド (欠けると config_guard.tool_provisioning が報告する)
# - bootstrap.sh が設定を配っているアプリのうち、bootstrap.sh が別の経路で入れないものの本体
# - そのほか、公開してよいマシン共通のツール
# 実機の brew 依存の全件ではない。このリポジトリは PUBLIC なので、公開しない名前は載せない

# --- カスタムTap ---
tap "hidari/tap"
tap "stripe/stripe-cli"
tap "supabase/tap"
tap "microsoft/apm"

# --- 開発ツール ---
brew "git"                                # バージョン管理システム
brew "cmake"                              # クロスプラットフォームビルドシステム
brew "icu4c@76"                           # C/C++向けUnicode,国際化,地域化ライブラリ
brew "go"                                 # Go言語 (末尾の go エントリを go install する実行系)
brew "deno"                               # Denoランタイム
brew "gh"                                 # GitHub CLI
brew "libpq"                              # PostgreSQL通信するクライアントライブラリ
brew "mise"                               # ランタイム/ツールバージョン管理 (pin は .config/mise/config.toml)
brew "microsoft/apm/apm"                  # Agent Package Manager (skill/plugin の宣言的配信)
brew "powershell"                         # Windows 検証 VM 向け .ps1 の Pester テスト実行に使う
brew "pnpm"                               # Node.js パッケージマネージャ (npm/npx は使わない)
brew "uv"                                 # Python パッケージ/実行管理 (pre-commit の local hook が依存)
brew "just"                               # コマンドランナー (justfile)

# --- Platform CLI ---
brew "stripe/stripe-cli/stripe"           # Stripe決済プラットフォームCLI
brew "supabase/tap/supabase"              # SupabaseバックエンドサービスCLI
brew "awscli"                             # AWS CLIツール
brew "cloudflared"                        # Cloudflare TunnelのCLI
brew "cloud-sql-proxy"                    # Google Cloud SQLプロキシ
cask "gcloud-cli"                         # Google Cloud Platform CLI
cask "1password-cli"                      # 1Passwordコマンドラインツール

# --- コンテナ ---
brew "container"                          # Apple 公式のコンテナランタイム
brew "container-compose"                  # container の上で compose ファイルを起動する
brew "socktainer"                         # Docker Engine API を container へ橋渡しする (Supabase CLI など API を直接叩くツール向け)

# --- メディア処理 ---
brew "ffmpeg"                             # 動画・音声変換ツール
brew "imagemagick"                        # 画像処理ツール
brew "yt-dlp"                             # 動画ダウンローダー

# --- ユーティリティ ---
brew "jq"                                 # JSONプロセッサ (フィルタと変換)
brew "rsync"                              # ファイル同期ツール
brew "tree"                               # ディレクトリツリー表示
brew "ripgrep"                            # 高速・AI Friendly grep
brew "yusukebe/tap/ax", trusted: true     # The AI-era curl
brew "hidari/tap/rip"                     # zipアーカイバ

# --- コード品質 / セキュリティ ---
brew "pre-commit"                         # git pre-commit フック管理
brew "gitleaks"                           # secret / ユーザー名パス漏洩スキャナ
brew "ast-grep"                           # 構文木ベースの lint (rules/ で管理)
brew "shellcheck"                         # .sh の静的解析 (pre-commit local hook)
brew "bats-core"                          # bash のテストフレームワーク (scripts/tests/ をローカルで回す)

# --- ネットワーク解析 ---
brew "wireshark"                          # パケット解析の CLI (tshark / dumpcap, GUI は同梱しない)
cask "mitmproxy"                          # HTTPS 中間プロキシ (通信の記録と改変)
cask "wireshark-chmodbpf"                 # BPF デバイスへ権限を与える起動項目 (無いと root 以外でキャプチャできない)

# --- 設定を配っているアプリ ---
# bootstrap.sh の SYMLINK_PAIRS が設定を張る先の本体。ここに無いと、新しいマシンで設定だけが置かれる
# (Claude Code は bootstrap.sh の install_claude_code が入れるので、ここには書かない)
cask "ghostty"                            # ターミナルエミュレータ (.config/ghostty/config)
cask "raycast"                            # ランチャー (.config/raycast/scripts)
cask "codex"                              # コーディングエージェント (.codex/AGENTS.md, .codex/hooks.json)

# --- フォント ---
cask "font-hackgen-nerd"                  # ターミナル用 日本語プログラミングフォント (Hack + 源柔ゴシック, Nerd Font 内蔵)
cask "font-plemol-jp-nf"                  # ターミナル用 日本語プログラミングフォント (IBM Plex Mono + IBM Plex Sans JP, Nerd Font 内蔵)

# --- Go言語ツール ---
go "golang.org/x/tools/gopls"             # Go言語サーバー (LSP)
go "honnef.co/go/tools/cmd/staticcheck"   # Go静的解析ツール
