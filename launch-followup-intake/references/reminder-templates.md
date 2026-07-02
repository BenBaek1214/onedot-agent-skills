# Reminder Templates

Use this reference when rendering reminder drafts. Keep messages short, direct, and easy to approve.

## Principles

- Address the recipient by the display name or mention supplied by the private environment.
- State the product, task, date basis, and requested action.
- Do not include internal IDs unless they help the recipient act.
- Do not mention private approval logic in the recipient-facing message.
- Do not use `@channel`, `@here`, or broad mentions by default.
- If a value is missing, render a draft warning instead of guessing.

## Standard Draft

```text
[{product_name}] 런칭 팔로업 리마인드입니다.

- 업무: {task}
- 기준: {date_basis}
- 예정일: {reminder_date}
- 요청: {action_request}

확인 후 진행 상황 업데이트 부탁드립니다.
```

## Start Reminder

Use when `리마인드 유형` is `시작`.

```text
[{product_name}] {task} 시작 리마인드입니다.

- 시작 기준일: {task_start_date}
- 마감 예정일: {task_due_date}
- 담당: {recipient}

오늘부터 진행 필요한 업무라 확인 부탁드립니다.
```

## Due Reminder

Use when `리마인드 유형` is `마감`.

```text
[{product_name}] {task} 마감 리마인드입니다.

- 마감 예정일: {task_due_date}
- 담당: {recipient}
- 상태: {task_status}

마감 전 진행 상황 확인 부탁드립니다.
```

## Same-Day Reminder

Use when `리마인드 유형` is `당일/마감` or the planned reminder date equals the due date.

```text
[{product_name}] {task} 당일 마감 리마인드입니다.

오늘 마감 기준으로 잡힌 업무라 진행 여부 확인 부탁드립니다.
```

## Approval Review Block

When the workflow is still in approval-first mode, send the owner a review block rather than sending to the recipient.

```text
승인 검토용 런칭 팔로업 초안입니다.

- 상품: {product_name}
- 대상: {recipient}
- 채널: {channel}
- 업무: {task}
- 발송 예정일: {reminder_date}

본문:
{message_body}
```

## Missing Data Block

```text
발송 보류: 런칭 팔로업 데이터 확인이 필요합니다.

- 상품: {product_name}
- 업무: {task}
- 누락/확인 필요: {warnings}
```
