# SSOT And Tabs

Use this reference when creating, editing, exporting, or validating the launch follow-up workbook.

## Workbook

Default workbook title:

`(SSOT) 런칭상품 Follow up`

Do not hard-code workbook IDs, Drive folder IDs, or document links in public skills or scripts. Keep those values in private configuration or handoff notes.

## Tab Roles

`에이전트 관리용`
: Product-level PIC map. This is the agent-readable source for who should receive reminders for each product.

`리마인드용`
: Task-level reminder schedule. This contains each launch workflow task, planned reminder date, reminder type, task start/end dates, and task status.

`워크플로우`
: Canonical launch workflow template. Use this to regenerate task rows when the workflow changes.

`입출고 일정 입력`, `입력 가이드`, `드롭다운 기준`
: Supporting tabs. Do not treat them as the PIC routing source unless the workflow owner explicitly changes the design.

## 에이전트 관리용 Headers

Use one row per product. If a marketplace order contains multiple products, keep the same order number and separate products by product number when available.

Recommended headers:

```text
상품명
빅플 주문번호
빅플 상품번호
MD / 프리미엄 리뷰 PIC
물류 PIC
쿠팡/그로스 등록 PIC
디자인 Contact Point PIC
가리뷰 PIC
광고/프로모션 PIC
트래픽 PIC
기본 알림 채널
자동발송 상태
예외/메모
```

Field rules:

- `상품명`: Required.
- `빅플 주문번호`: Optional at intake; add later if unknown.
- `빅플 상품번호`: Optional at intake but preferred as the stable product key.
- PIC columns: Required before automatic reminders. Use `확인필요` instead of guessing.
- `기본 알림 채널`: Required before automatic sending. Use `채널 확인필요` if unknown.
- `자동발송 상태`: Use controlled values such as `승인필요`, `승인완료`, `자동발송`, `보류`, `중지`.
- `예외/메모`: Use for product-specific exceptions, external vendor notes, or temporary routing context.

## 리마인드용 Headers

The reminder schedule should not contain a separate "current recipient" column when routing is now PIC-based. The recipient should be computed from `PIC` plus the product-level `에이전트 관리용` row.

Expected core headers:

```text
관리구분
상품명
담당 MD
상품 구매일(1일차)
판매 개시일(D-day)
상품 상태
원본 No.
리마인드 ID
카테고리
업무
PIC
실제 리마인드 대상
리마인드 유형
기준 일차
D 기준
리마인드 예정일
업무 시작일
업무 마감일
업무 상태
```

If the sheet still contains a legacy `현재 수신자` column, remove it or ignore it in exports. The routing source is `PIC` plus `에이전트 관리용`.

## Row Unit

- `에이전트 관리용`: one product per row.
- `리마인드용`: one reminder task per row.
- Prefer `빅플 상품번호` as the join key when both sheets contain it.
- If `빅플 상품번호` is missing, join by exact `상품명` only as a temporary fallback and mark the plan with a warning.

## Update Order

1. Add or update the product row in `에이전트 관리용`.
2. Confirm every role-level PIC and the default reminder channel.
3. Generate or verify `리마인드용` rows from the launch workflow.
4. Validate with `scripts/launch-followup-validate.py`.
5. Generate a plan with `scripts/launch-followup-plan.py`.
6. Render drafts with `scripts/launch-followup-render-reminders.py`.
7. Ask for review while the approval policy still requires it.
