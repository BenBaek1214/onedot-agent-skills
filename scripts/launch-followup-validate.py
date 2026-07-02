#!/usr/bin/env python3
"""Validate launch follow-up product-level PIC rows from a CSV export."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


REQUIRED_COLUMNS = [
    "상품명",
    "MD / 프리미엄 리뷰 PIC",
    "물류 PIC",
    "쿠팡/그로스 등록 PIC",
    "디자인 Contact Point PIC",
    "가리뷰 PIC",
    "광고/프로모션 PIC",
    "트래픽 PIC",
    "기본 알림 채널",
    "자동발송 상태",
]

BLOCKER_VALUES = {"", "확인필요", "채널 확인필요", "승인필요", "보류", "중지"}


def read_csv(path: str) -> tuple[list[str], list[dict[str, str]]]:
    if path == "-":
        rows = list(csv.DictReader(sys.stdin))
    else:
        with Path(path).open(newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    fieldnames = list(rows[0].keys()) if rows else []
    return fieldnames, rows


def clean(value: object) -> str:
    return str(value or "").strip()


def validate_rows(fieldnames: list[str], rows: list[dict[str, str]]) -> dict[str, object]:
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in fieldnames]
    row_issues: list[dict[str, object]] = []

    for idx, row in enumerate(rows, start=2):
        product_name = clean(row.get("상품명"))
        issues: list[str] = []

        if not product_name:
            issues.append("상품명 missing")

        for col in REQUIRED_COLUMNS:
            value = clean(row.get(col))
            if col == "상품명":
                continue
            if col == "기본 알림 채널":
                if value in {"", "채널 확인필요", "확인필요"}:
                    issues.append(f"{col} needs confirmation")
                continue
            if col == "자동발송 상태":
                if value in {"", "확인필요"}:
                    issues.append(f"{col} missing")
                elif value in {"승인필요", "보류", "중지"}:
                    issues.append(f"{col} blocks auto-send: {value}")
                continue
            if value in {"", "확인필요"}:
                issues.append(f"{col} needs confirmation")

        if issues:
            row_issues.append(
                {
                    "row": idx,
                    "product_name": product_name,
                    "issues": issues,
                }
            )

    return {
        "ok": not missing_columns and not row_issues,
        "row_count": len(rows),
        "missing_columns": missing_columns,
        "row_issues": row_issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent-csv", required=True, help="CSV export of 에이전트 관리용, or '-' for stdin.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of a short text summary.")
    args = parser.parse_args()

    fieldnames, rows = read_csv(args.agent_csv)
    result = validate_rows(fieldnames, rows)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "OK" if result["ok"] else "BLOCKED"
        print(f"{status}: checked {result['row_count']} product rows")
        if result["missing_columns"]:
            print("Missing columns:")
            for col in result["missing_columns"]:
                print(f"- {col}")
        for issue in result["row_issues"]:
            print(f"Row {issue['row']} [{issue['product_name'] or '상품명 없음'}]")
            for item in issue["issues"]:
                print(f"- {item}")

    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
