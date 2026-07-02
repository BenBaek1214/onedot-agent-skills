# onedot-agent-skills

Public, sanitized Codex skills and helper scripts for agent-assisted operations workflows.

This repository intentionally contains only portable workflow instructions and dry-run utilities. It does not contain credentials, live Google/Slack IDs, internal document links, private exports, or real send scripts.

## Included

- `launch-followup-intake/`: Skill for turning a newly purchased launch product into product-level PIC routing and reminder drafts.
- `scripts/launch-followup-validate.py`: Validate product-level PIC CSV exports.
- `scripts/launch-followup-plan.py`: Join product PIC rows with reminder task rows and produce JSON routing plans.
- `scripts/launch-followup-render-reminders.py`: Render Markdown reminder drafts from plan JSON.

## Safety Boundary

The scripts in this repo are local and read-only against external systems. They accept CSV/JSON files and write plans or drafts to stdout/files. They do not call Google APIs, Slack APIs, email APIs, or any other network service.

Keep environment-specific values in private configuration:

- Google Sheet IDs and Drive folder IDs
- Slack channel IDs, user IDs, and tokens
- OAuth credentials, cookies, API keys, service account files
- Product-sensitive exports and audit logs

## Typical Flow

1. Export the SSOT tabs as CSV from the private workbook.
2. Validate the product-level PIC rows.
3. Generate a routing plan from agent and reminder CSVs.
4. Render approval-first reminder drafts.
5. Use the private operating environment for any approved external sends.

```bash
python3 scripts/launch-followup-validate.py --agent-csv agent.csv
python3 scripts/launch-followup-plan.py --agent-csv agent.csv --reminder-csv reminders.csv --out plan.json
python3 scripts/launch-followup-render-reminders.py --plan-json plan.json --out drafts.md
```

No license is declared yet. Do not reuse outside approved contexts until a license is chosen.
