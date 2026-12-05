"""合成ユースケース限定のオフライン計画。提案は操作や実環境の証拠ではない。"""


def plan(request: str) -> dict:
    if not isinstance(request, str) or not request.strip() or len(request) > 2000:
        return {"status": "invalid_request", "reason": "1〜2000文字の課題を指定してください。"}
    text = request.strip()
    lowered = text.casefold()
    meeting = "会議室" in text or ("meeting" in lowered and "room" in lowered)
    booking = any(term in lowered for term in ("予約", "貸出", "booking", "book", "reserv"))
    if not meeting or not booking:
        return {
            "status": "needs_clarification", "mode": "offline", "request": text,
            "questions": ["対象業務と達成したい結果を具体化してください。"],
            "executed_actions": [],
        }
    return {
        "status": "ok", "mode": "offline", "kind": "proposal", "request": text,
        "goal": "会議室予約の要件を確認し、実装案を比較する。",
        "constraints": ["実環境の権限・ライセンス・同時利用規模は未確認。"],
        "questions": [
            "以下の候補や受入テストはひな形です。必要なものと対象外のものを確認してください。",
            "対象利用者、予約単位、キャンセル権限を教えてください。",
            "同時予約時の整合性、通知先、監査と保存期間の要件は何ですか。",
            "既存製品、ライセンス、費用、性能の制約を確認できますか。",
        ],
        "options": [
            {"name": "Power Apps / SharePoint / Power Automate", "status": "未検証",
             "considerations": "権限・ライセンス・同時予約の整合性を要検証。"},
            {"name": "専用アプリとトランザクション対応DB", "status": "未検証",
             "considerations": "運用負荷・費用・認証と通知の実装を要検証。"},
        ],
        "acceptance_tests": [
            "空き時間を予約でき、競合する同時予約は重複確定しない。",
            "権限に応じて予約を取消でき、不正な操作は拒否される。",
            "予約と取消の通知、監査記録、指定負荷での応答を確認する。",
        ],
        "next_steps": ["要件と制約を確認する。", "候補を比較し、合成データでテストを設計する。",
                       "変更計画と復旧方法を提示し、承認済み環境での実行判断を待つ。"],
        "capability_gaps": ["実環境の調査、ライセンス検証、変更実行は未実装。"],
        "executed_actions": [],
    }
