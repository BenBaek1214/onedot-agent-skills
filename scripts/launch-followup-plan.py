#!/usr/bin/env python3
"""Build a launch follow-up reminder routing plan from SSOT CSV exports."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Iterable


AUTO_SEND_BLOCKERS = {"", "확인필요", "채널 확인필요", "승인필요", "보류", "중지"}

ROLE_RULES = [
    ("MD / 프리미엄 리뷰 PIC", ("프리미엄 리뷰", "담당 MD", "대표", "MD")),
    ("물류 PIC", ("물류", "입고", "출고", "3PL")),
    ("쿠팡/그로스 등록 PIC", ("쿠팡", "그로스", "상품 등록", "상품등록", "바코드")),
    ("디자인 Contact Point PIC", ("디자인", "상세페이지", "이미지")),
    ("가리뷰 PIC", ("가리뷰", "리뷰")),
    ("광고/프로모션 PIC", ("광고", "프로모션", "마케팅")),
    ("트래픽 PIC", ("트래픽",)),
]


def clean(value: object) -> str:
    return str(value or "").strip()


def read_csv(path: str) -> list[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def product_key(row: dict[str, str]) -> tuple[str, str]:
    product_no = clean(row.get("빅플 상품번호"))
    if product_no:
        return ("product_no", product_no)
    return ("product_name", clean(row.get("상품명")))


def build_agent_index(rows: Iterable[dict[str, str]]) -> dict[tuple[str, str], dict[str, str]]:
    index: dict[tuple[str, str], dict[str, str]] = {}
    for row in rows:
        key = product_key(row)
        if key[1]:
            index[key] = row
    return index


def fallback_agent(agent_rows: list[dict[str, str]], reminder: dict[str, str]) -> tuple[dict[str, str] | None, list[str]]:
    key = product_key(reminder)
    warnings: list[str] = []

    direct = build_agent_index(agent_rows).get(key)
    if direct:
        return direct, warnings

    reminder_name = clean(reminder.get("상품명"))
    matches = [row for row in agent_rows if clean(row.get("상품명")) == reminder_name]
    if len(matches) == 1:
        warnings.append("joined by 상품명 fallback; add 빅플 상품번호 for stable routing")
        return matches[0], warnings
    if len(matches) > 1:
        warnings.append("multiple product rows matched 상품명; 빅플 상품번호 required")
        return None, warnings

    warnings.append("no matching product row in 에이전트 관리용")
    return None, warnings


def role_column(pic_value: str) -> str | None:
    normalized = pic_value.replace("->", " ").replace("→", " ")
    for column, keywords in ROLE_RULES:
        if any(keyword in normalized for keyword in keywords):
            return column
    return None


def plan_item(agent: dict[str, str] | None, reminder: dict[str, str], join_warnings: list[str]) -> dict[str, object]:
    warnings = list(join_warnings)
    pic_value = clean(reminder.get("PIC"))
    column = role_column(pic_value)
    recipient = ""
    channel = ""
    auto_status = ""

    if not column:
        warnings.append(f"PIC role not mapped: {pic_value or 'blank'}")
    elif agent:
        recipient = clean(agent.get(column))
        if recipient in {"", "확인필요"}:
            warnings.append(f"{column} needs confirmation")

    if agent:
        channel = clean(agent.get("기본 알림 채널"))
        auto_status = clean(agent.get("자동발송 상태"))
        if channel in {"", "확인필요", "채널 확인필요"}:
            warnings.append("기본 알림 채널 needs confirmation")
        if auto_status in AUTO_SEND_BLOCKERS:
            warnings.append(f"자동발송 상태 blocks auto-send: {auto_status or 'blank'}")

    return {
        "product_name": clean(reminder.get("상품명")),
        "product_no": clean(reminder.get("빅플 상품번호") or (agent or {}).get("빅플 상품번호")),
        "order_no": clean((agent or {}).get("빅플 주문번호")),
        "reminder_id": clean(reminder.get("리마인드 ID")),
        "category": clean(reminder.get("카테고리")),
        "task": clean(reminder.get("업무")),
        "pic_value": pic_value,
        "pic_column": column or "",
        "recipient": recipient,
        "channel": channel,
        "reminder_type": clean(reminder.get("리마인드 유형")),
        "date_basis": clean(reminder.get("D 기준")),
        "reminder_date": clean(reminder.get("리마인드 예정일")),
        "task_start_date": clean(reminder.get("업무 시작일")),
        "task_due_date": clean(reminder.get("업무 마감일")),
        "task_status": clean(reminder.get("업무 상태")),
        "auto_send_status": auto_status,
        "blocked": bool(warnings),
        "warnings": warnings,
    }


def build_plan(agent_rows: list[dict[str, str]], reminder_rows: list[dict[str, str]]) -> dict[str, object]:
    items = []
    for reminder in reminder_rows:
        management_status = clean(reminder.get("관리구분"))
        task_status = clean(reminder.get("업무 상태"))
        if management_status and management_status not in {"실행", "진행", "active"}:
            continue
        if task_status in {"완료", "취소", "중지"}:
            continue
        agent, warnings = fallback_agent(agent_rows, reminder)
        items.append(plan_item(agent, reminder, warnings))

    return {
        "version": 1,
        "mode": "draft-only",
        "item_count": len(items),
        "blocked_count": sum(1 for item in items if item["blocked"]),
        "items": items,
    }


def write_json(data: dict[str, object], out_path: str | None) -> None:
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if out_path:
        Path(out_path).write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent-csv", required=True, help="CSV export of 에이전트 관리용.")
    parser.add_argument("--reminder-csv", required=True, help="CSV export of 리마인드용.")
    parser.add_argument("--out", help="Optional output JSON path. Defaults to stdout.")
    args = parser.parse_args()

    plan = build_plan(read_csv(args.agent_csv), read_csv(args.reminder_csv))
    write_json(plan, args.out)
    return 0 if plan["blocked_count"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
