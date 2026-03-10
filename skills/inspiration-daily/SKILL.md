---
name: inspiration-daily
description: Fetch the latest tech and AI blog posts plus Arxiv papers with Inspire CLI, then turn them into a clean inspiration report. Use this whenever the user asks for a daily scan, inspiration digest, recent tech trends, AI research roundup, RSS plus paper reading, or any similar workflow involving curated feeds and academic paper discovery.
---

# Inspiration Daily Skill

Use this skill as the bridge to the local Inspire CLI project. The project is good at two jobs:

- pulling fresh items from curated RSS feeds and Arxiv categories
- rendering those items into Markdown reports from the local SQLite store

Prefer the raw pipeline unless the user explicitly asks for AI scoring or deep interpretation.

## Workflow

1. Confirm you are inside the project root.
2. Read [`references/cli-workflow.md`](./references/cli-workflow.md) for the exact command flow.
3. If the user wants the normal daily scan, use [`scripts/run_daily_raw.sh`](./scripts/run_daily_raw.sh) instead of retyping commands.
4. If the user asks what the report contains or how to summarize it, read [`references/output-guide.md`](./references/output-guide.md).
5. Deliver either:
   - the latest generated Markdown file, or
   - a concise summary focused on the user's requested slice such as papers only, RSS only, or top items.

## Rules

- Use the embedded virtualenv Python at `./venv/bin/python`.
- Run `fetch` before claiming the report is fresh.
- Treat `fetch` windows as `--days` and `digest` windows as `--hours`.
- Prefer reading the generated report file over reconstructing output from memory.
- If no data is available, say that clearly and suggest running the fetch step.

## Outputs

Common outputs:

- latest digest path
- short user-facing summary
- papers-only or RSS-only extraction from the generated report

Keep the response grounded in the generated file, not in assumptions about live content.
