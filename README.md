# M365 Agent Engineering Platform

Microsoft 365 / Power Platform の調査・設計・実装・テスト・保守を AI から安全に扱うための統合基盤。

## 現在: Phase 0 (offline mock)
Python 3.12、標準ライブラリのみ。実テナントへの通信、認証、MCP接続、ブラウザ操作、変更操作はまだ実装しない。

```sh
python -m m365_agent inventory power-apps
python -m m365_agent inventory power-automate
python -m m365_agent inventory sharepoint
python -m unittest discover -s tests -v
```

出力は架空のサンプルデータ。実環境の検証結果ではない。

- [要件・設計](docs/architecture.md)
- [ツール調査・実機検証](docs/capabilities.md)
- [ロードマップ](docs/roadmap.md)
- [AI開発ルール](AGENTS.md)

このリポジトリは公開。職場のテナント情報、ログ、認証情報、ソリューション、画面キャプチャを入れないこと。ライセンスは未決定。

## オフライン要件・計画の試作

```sh
python -m m365_agent plan "会議室の予約とキャンセルを管理したい"
```

`plan` は会議室と予約のキーワードに対応した固定の提案を返すオフライン試作で、
自由な要件を理解するAIではない。提案・確認事項・未検証の候補を表示し、
変更は実行しない。入力はコマンド履歴や標準出力に残りうるため、合成文だけを使う。
