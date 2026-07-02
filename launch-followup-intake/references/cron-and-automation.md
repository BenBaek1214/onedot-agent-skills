# Cron And Automation

Use this reference before changing scheduled jobs, send modes, or automation scripts.

## Automation Stages

1. `draft-only`
   - Validate the SSOT.
   - Generate reminder plans.
   - Render message drafts.
   - No external sending.

2. `approval-first`
   - Generate drafts for each due reminder.
   - Ask the workflow owner to approve target, channel, and body.
   - Send only through a private, approved sender path.

3. `auto-send`
   - Allowed only after the first two full product launch flows are reviewed and the workflow owner explicitly enables no-approval sending.
   - Keep a dry-run mode and audit log.
   - Keep blockers active for missing PIC, missing channel, paused status, and unknown product key.

The public repo implements stage 1 only.

## First Two Product Pilot

The pilot approval unit is a full product launch flow, not two individual reminder messages. During the pilot, every reminder generated for the product should be reviewable by the workflow owner.

## Cron Design

Recommended private cron flow:

1. Export or read the SSOT.
2. Validate product-level PIC rows.
3. Generate today's reminder routing plan.
4. Render drafts.
5. If `draft-only` or `approval-first`, place drafts in the approved review surface.
6. If `auto-send`, perform a sender identity preflight and send only non-blocked reminders.
7. Write an audit log with product key, reminder ID, recipient, channel, mode, and timestamp.

## Required Gates Before Real Sends

- Sender identity is a bot or approved automation account, not a human OAuth account.
- Target channel or DM is explicitly configured.
- Message body has no secrets, private contact details, or broad mentions.
- Product row has no `확인필요`, `채널 확인필요`, `보류`, or `중지` blocker.
- The workflow owner has approved the transition from pilot to no-approval sending.

## What Not To Put In This Public Repo

- Cron secrets, service env files, OAuth tokens, cookies, API keys.
- Live Google Sheet IDs, Drive folder IDs, or Slack IDs.
- Direct Slack/email send scripts.
- Private audit logs or product-sensitive exports.

Keep those in a private operations repo or local environment.
