#!/usr/bin/env python3
"""Render Markdown reminder drafts from a launch follow-up plan JSON file."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def clean(value: object) -> str:
    return str(value or "").strip()


def message_body(item: dict[str, object]) -> str:
    product = clean(item.get("product_name")) or "상품명 확인필요"
    task = clean(item.get("task")) or "업무 확인필요"
    reminder_type = clean(item.get("reminder_type"))

    if reminder_type == "시작":
        return "\n".join(
            [
                f"[{product}] {task} 시작 리마인드입니다.",
                "",
                f"- 시작 기준일: {clean(item.get('task_start_date')) or '확인필요'}",
                f"- 마감 예정일: {clean(item.get('task_due_date')) or '확인필요'}",
                f"- 담당: {clean(item.get('recipient')) or '확인필요'}",
                "",
                "오늘부터 진행 필요한 업무라 확인 부탁드립니다.",
            ]
        )

    if reminder_type in {"마감", "당일/마감"}:
        label = "당일 마감" if reminder_type == "당일/마감" else "마감"
        return "\n".join(
            [
                f"[{product}] {task} {label} 리마인드입니다.",
                "",
                f"- 마감 예정일: {clean(item.get('task_due_date')) or clean(item.get('reminder_date')) or '확인필요'}",
                f"- 담당: {clean(item.get('recipient')) or '확인필요'}",
                f"- 상태: {clean(item.get('task_status')) or '확인필요'}",
                "",
                "진행 상황 확인 부탁드립니다.",
            ]
        )

    return "\n".join(
        [
            f"[{product}] 런칭 팔로업 리마인드입니다.",
            "",
            f"- 업무: {task}",
            f"- 기준: {clean(item.get('date_basis')) or '확인필요'}",
            f"- 예정일: {clean(item.get('reminder_date')) or '확인필요'}",
            "",
            "확인 후 진행 상황 업데이트 부탁드립니다.",
        ]
    )


def render_item(item: dict[str, object]) -> str:
    product = clean(item.get("product_name")) or "상품명 확인필요"
    warnings = [clean(w) for w in item.get("warnings", []) if clean(w)]
    body = message_body(item)

    if warnings:
        return "\n".join(
            [
                f"## 보류: {product} / {clean(item.get('reminder_id')) or '리마인드 ID 없음'}",
                "",
                "- 누락/확인 필요:",
                *[f"  - {warning}" for warning in warnings],
                "",
                "### 초안",
                "",
                body,
                "",
            ]
        )

    return "\n".join(
        [
            f"## 승인 검토: {product} / {clean(item.get('reminder_id')) or '리마인드 ID 없음'}",
            "",
            f"- 대상: {clean(item.get('recipient'))}",
            f"- 채널: {clean(item.get('channel'))}",
            f"- 업무: {clean(item.get('task'))}",
            f"- 발송 예정일: {clean(item.get('reminder_date')) or '확인필요'}",
            "",
            "### 본문",
            "",
            body,
            "",
        ]
    )


def render_plan(plan: dict[str, object]) -> str:
    items = plan.get("items", [])
    lines = [
        "# Launch Follow-Up Reminder Drafts",
        "",
        f"- Mode: {clean(plan.get('mode')) or 'draft-only'}",
        f"- Items: {len(items)}",
        f"- Blocked: {clean(plan.get('blocked_count')) or '0'}",
        "",
    ]
    for item in items:
        lines.append(render_item(item))
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan-json", required=True, help="Plan JSON from launch-followup-plan.py.")
    parser.add_argument("--out", help="Optional Markdown output path. Defaults to stdout.")
    args = parser.parse_args()

    plan = json.loads(Path(args.plan_json).read_text(encoding="utf-8"))
    markdown = render_plan(plan)
    if args.out:
        Path(args.out).write_text(markdown, encoding="utf-8")
    else:
        print(markdown, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
