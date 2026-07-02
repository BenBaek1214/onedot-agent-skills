---
name: launch-followup-intake
description: Intake newly purchased launch products, update a launch follow-up SSOT with product-level PIC routing, validate missing owner/channel data, and prepare approval-first reminder drafts. Use when a user says a product was purchased and asks an agent to follow up, when maintaining the `(SSOT) 런칭상품 Follow up` workbook, or when preparing PIC-based launch workflow reminders without direct Slack/email sending.
---

# Launch Follow-Up Intake

## Overview

Use this skill to turn "this product was purchased; follow it up" into a controlled launch follow-up workflow. The skill keeps one product-level PIC source of truth, routes reminder tasks to the right PIC, and produces drafts or plans before any external send.

This public skill is intentionally environment-neutral. Keep spreadsheet IDs, Slack channel IDs, user IDs, credentials, and exact internal links in local configuration or the private handoff document, not in this repo.

## Workflow

1. Recognize the trigger.
   - Trigger examples: "A 상품 샀어. 팔로업해줘", "launch follow-up this order", "새 런칭 상품 리마인드 잡아줘".
   - Do not start external sending from the trigger alone.

2. Collect intake fields.
   - Required before planning: product name, purchase date, expected sales-start/D-day date, and role-level PICs.
   - Optional at first intake: marketplace order number and marketplace product number. Add them later if they are not available yet.
   - Ask for one row per product. If one order contains several products, separate them by product number when available.

3. Update the SSOT.
   - Use the workbook named `(SSOT) 런칭상품 Follow up` unless the workflow owner gives a newer source of truth.
   - Use the `에이전트 관리용` tab as the product-level PIC map.
   - Use the `리마인드용` tab as the reminder-task schedule.
   - See `references/ssot-and-tabs.md` before changing tab structure or headers.

4. Route by PIC.
   - PIC means the action owner for the task, not merely the person mentioned in the task text.
   - If a task is "MD requests another person to do X", the PIC is MD.
   - If a task is "designer contact point sends/receives X", route to the design contact point PIC, not an external vendor directly.
   - See `references/pic-routing.md` when the task owner is ambiguous.

5. Validate before drafting.
   - Run `scripts/launch-followup-validate.py` on an exported `에이전트 관리용` CSV.
   - Treat blank PICs, `확인필요`, missing channel, and paused auto-send status as blockers for automatic sending.
   - Keep validation read-only. Fix the SSOT first, then regenerate the plan.

6. Prepare reminder drafts.
   - Run `scripts/launch-followup-plan.py` with exported `에이전트 관리용` and `리마인드용` CSVs.
   - Run `scripts/launch-followup-render-reminders.py` on the plan JSON to create human-reviewable drafts.
   - Use `references/reminder-templates.md` for tone and placeholder rules.

7. Apply the approval policy.
   - First two full product launch flows: draft and ask the workflow owner to approve the reminder style/routing.
   - After the pilot is approved, automation may move from approval-first drafts to no-approval sends only if the workflow owner explicitly enables it.
   - This repo does not contain a real send script. Add sending only in a private environment with sender identity, auth, channel, and approval gates.

## References

- Read `references/ssot-and-tabs.md` before editing SSOT headers, tab roles, or row units.
- Read `references/pic-routing.md` before assigning a reminder recipient.
- Read `references/reminder-templates.md` before drafting reminder messages.
- Read `references/cron-and-automation.md` before changing scheduled jobs or moving from draft mode to automatic sends.

## Scripts

The scripts are located at the repository root under `scripts/`.

- `scripts/launch-followup-validate.py`: Validate product-level PIC rows.
- `scripts/launch-followup-plan.py`: Join product PIC rows with reminder task rows and produce a JSON routing plan.
- `scripts/launch-followup-render-reminders.py`: Render reviewable Markdown reminder drafts from the JSON plan.

All scripts use CSV/JSON files and standard library Python only. They do not call Google, Slack, email, or any external API.

## Safety Rules

- Do not commit credentials, tokens, cookies, local env files, Google file IDs, Slack IDs, channel IDs, or personal contact details.
- Do not send Slack/email reminders from this public repo.
- Do not route to a person when the SSOT says `확인필요`, `채널 확인필요`, `승인필요`, `중지`, or `보류`.
- Do not infer a PIC from memory when the SSOT is blank. Ask the workflow owner and update the SSOT.
- Do not contact external vendors directly unless the private operating policy explicitly says the sender, channel, and approval state are valid.

When unsure, stop at draft/plan output and ask for confirmation.
