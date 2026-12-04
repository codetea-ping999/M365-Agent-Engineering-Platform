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

## Phase 1A: SharePoint一覧のオフライン契約

`graph.sharepoint.list_metadata` は Graph v1.0 の [サイト内リスト一覧](https://learn.microsoft.com/en-us/graph/api/list-list?view=graph-rest-1.0) に対応する。グローバル商用クラウドの `GET /v1.0/sites/{site-id}/lists` から、リストIDと表示名だけを返す。結果の出典は固定能力IDで表す。Phase 0 CLIからは従来の合成インベントリを利用できる。

- `SharePointInventory` の組み立て時に、保守側で承認済みのテナントUUID、環境名 `sandbox`、サイトIDを設定する。要求時に3項目と能力IDがすべて一致した場合だけ `GraphReader.get` を呼ぶ。対象設定を要求側から組み立てない。
- [Graphページング](https://learn.microsoft.com/en-us/graph/paging) の継続URLは同じHTTPSホスト、同じサイトおよびリスト一覧のパス、許可したページング用クエリに限定する。最大50ページで停止する。無効な応答、途中ページの失敗、循環に対して型付きエラーを返し、途中結果による成功判定を避ける。
- 429は `throttled` を返す。実通信の実装時は [Graphの制限時の指針](https://learn.microsoft.com/en-us/graph/throttling) に沿って `Retry-After` と再試行の上限を扱う。応答のエラー本文と通信例外の詳細は利用者向け結果に含めない。

公式の一覧操作は最小権限として `Sites.Read.All` を挙げている。個人アカウントの委任は非対応。アプリケーション権限には管理者同意が必要で、委任の同意方法はテナント設定も確認する。接続前に、より狭い [サイト単位の Selected 権限](https://learn.microsoft.com/en-us/graph/permissions-selected-overview) がこの操作に使えるかを隔離テナントで確認し、利用する権限・同意者・対象製品のライセンスを記録する。権限を広げる判断は別途承認を得る。

実通信と認証は後続の作業。接続前に、適切な認証が得られたテナントと承認済みサイトの組み合わせを確認し、リダイレクトを拒否するトランスポートを用意する。隔離テナントの合成リストで一覧と継続URLを確認し、対象外サイトと権限失効時に拒否されることを合格条件とする。PAC CLI、`doctor`、実サービスの権限とライセンスは未検証。

## Phase 1A: PAC 読み取りコマンドのオフライン契約

`pac.dataverse.solution_list` は [pac solution list](https://learn.microsoft.com/en-us/power-platform/developer/cli/reference/solution#pac-solution-list) の候補で、環境IDを `--environment` に明示し `--json` を指定する。`SolutionListContract` は事前設定されたテナントID、環境ID、`sandbox` の完全一致で固定引数を返し、任意コマンドや本番環境を拒否する。コマンドの組み立てのみで、PAC実行・認証・ネットワーク接続は行わない。

設定された文字列の一致は、PACの認証先テナントや環境種別を検証した証拠ではない。実行器を追加する前に、信頼できる方法で認証先と環境種別を照合し、出力JSONの実形式、対象権限、ライセンス、タイムアウト、秘密の非出力を隔離環境で確認する。検証できない場合は実行しない。
