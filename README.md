# pycrosmd

`AGENTS.md` と `CLAUDE.md` を統合管理し、双方向同期を行うCLIツールです。

## 機能

- **初期化 (`init`)**: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` をテンプレートから作成します。
- **ステータス確認 (`status`)**: ファイルの存在確認と、同期状態（Sync/Out of Sync）を確認します。
- **双方向同期 (`sync`)**: 3つのファイルの「Agents」セクション（`<!-- AGENTS_SYNC_START -->` と `<!-- AGENTS_SYNC_END -->` で囲まれた部分）を同期します。コンフリクト時は対話的に解決します。

## インストールと実行

このプロジェクトは `uv` を使用して管理されています。

### 実行方法

```bash
# 初期化
uv run a2c init

# ステータス確認
uv run a2c status

# 同期
uv run a2c sync
```

### コマンドとしてインストールする場合

```bash
# ツールをインストール
uv tool install .

# 実行
a2c status
```

## ファイル構成

- `AGENTS.md`: エージェント定義ファイル
- `CLAUDE.md`: Claude用のルールファイル（Agentsセクションを含む）
- `GEMINI.md`: Gemini用のルールファイル（Agentsセクションを含む）
