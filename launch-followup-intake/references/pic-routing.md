# PIC Routing

Use this reference when deciding who receives each reminder.

## Core Rule

PIC means the person responsible for taking the action in the task. It is not always the person mentioned after "request", "send to", or "coordinate with".

## Routing Table

Map reminder-task `PIC` values to product-level columns in `에이전트 관리용`.

| Reminder PIC value contains | Product-level PIC column |
|---|---|
| `MD`, `담당 MD`, `대표`, `프리미엄 리뷰` | `MD / 프리미엄 리뷰 PIC` |
| `물류`, `입고`, `출고`, `3PL` | `물류 PIC` |
| `쿠팡`, `그로스`, `상품 등록`, `바코드` | `쿠팡/그로스 등록 PIC` |
| `디자인`, `상세페이지`, `이미지` | `디자인 Contact Point PIC` |
| `가리뷰`, `리뷰` | `가리뷰 PIC` |
| `광고`, `프로모션`, `마케팅` | `광고/프로모션 PIC` |
| `트래픽` | `트래픽 PIC` |

When several keywords match, prefer the most specific operational role over generic `MD`.

## Request Tasks

If the task is phrased as "A requests B to do X", the PIC is A because the action being tracked is the request.

Examples:

- `MD -> designer contact point: 상세페이지 제작 요청` routes to `MD / 프리미엄 리뷰 PIC`.
- `쿠팡/그로스 담당자가 상품 등록` routes to `쿠팡/그로스 등록 PIC`.
- `디자인 산출물 수령 확인` routes to `디자인 Contact Point PIC` if the contact point owns follow-up.

## Unknowns

Use `확인필요` instead of guessing when:

- The product-level PIC cell is blank.
- Multiple people are listed but no primary PIC is clear.
- The task owner is ambiguous after applying the request-task rule.
- The external vendor is named but the internal contact point is missing.

Use `채널 확인필요` when the person is known but the reminder channel is not.

## External Vendors

Do not route reminders directly to an external designer or vendor from the public skill. Route to `디자인 Contact Point PIC` unless the private operating policy explicitly allows direct vendor contact and defines the sender, channel, and approval state.

## Approval State

Suggested `자동발송 상태` meanings:

- `승인필요`: drafts only.
- `승인완료`: ready for planned sending after the owner approves the specific flow.
- `자동발송`: allowed by the private automation policy.
- `보류`: do not send until the blocker is resolved.
- `중지`: do not send.

The public scripts treat `승인필요`, `확인필요`, `채널 확인필요`, `보류`, and `중지` as auto-send blockers.
