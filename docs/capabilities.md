# 能力台帳候補（2026-12-04 公開資料調査）

以下は候補であり接続済み・実機検証済みではない。

| 方式 | 候補 | 初回検証 |
|---|---|---|
| Graph API | SharePoint/Teams/Office関連データ | 最小権限、読み取り、ページング、429 |
| PAC CLI | Dataverseソリューション export/unpack/check | バージョン、合成ソリューション、差分 |
| PAC CLI MCP | 公式内蔵MCP | tools/list、スキーマ、権限・副作用レビュー |
| Playwright MCP | ブラウザ探索とテスト作成 | 隔離セッション、許可URL、画面読み取り |
| Power Platform Playwright samples | Canvas/モデル駆動等のテスト | テスト専用環境、テストデータ、回帰 |
| Copilot Studio MCP | エージェント開発候補 | 機能提供状況・権限・操作範囲 |
| Copilot Studio Computer Use | Windows上のGUI操作候補 | 管理者設定、ライセンス、専用VM、停止 |

一次資料:
- https://learn.microsoft.com/graph/overview
- https://learn.microsoft.com/power-platform/developer/howto/use-mcp
- https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution
- https://github.com/microsoft/playwright-mcp
- https://github.com/microsoft/power-platform-playwright-samples
- https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/copilot-studio-mcp
- https://learn.microsoft.com/microsoft-copilot-studio/computer-use

導入時はバージョンを固定し、提供地域・プレビュー条件・ライセンス・利用規約・データ流出経路を再確認する。MCPツールの annotations や名前だけでは安全性を保証しない。
