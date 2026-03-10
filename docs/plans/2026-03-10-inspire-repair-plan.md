# Inspire Repair And Skill Packaging Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Repair the broken fetch command, turn the bundled skill into a fuller skill package, and publish the repository to GitHub.

**Architecture:** Keep the existing CLI shape, fix the RSS fetcher contract to match the CLI, then enrich `skills/inspiration-daily` with deterministic helper resources and eval prompts. Verify through unit tests and CLI smoke checks before initializing Git and pushing.

**Tech Stack:** Python 3, `unittest`, SQLite, shell scripts, Git

---

### Task 1: Add Regression Tests For Fetch Dispatch

**Files:**
- Create: `tests/test_cli.py`
- Modify: `cli.py`

**Step 1: Write the failing test**

Write tests that patch the fetcher functions and assert:
- `fetch --source rss --days 3` calls RSS fetch with `days=3`
- `fetch --source arxiv --days 4` calls Arxiv fetch with `days=4`
- `fetch --source all --days 2` calls both

**Step 2: Run test to verify it fails**

Run: `./venv/bin/python -m unittest tests.test_cli -v`
Expected: failure showing the RSS path raises or dispatches incorrectly.

**Step 3: Write minimal implementation**

Update the RSS fetcher to accept `days` and compute its cutoff accordingly.

**Step 4: Run test to verify it passes**

Run: `./venv/bin/python -m unittest tests.test_cli -v`
Expected: all tests pass.

### Task 2: Align Documentation

**Files:**
- Modify: `README.md`

**Step 1: Update the command examples**

Change `fetch` examples and wording to use `--days`, matching the actual CLI.

**Step 2: Add a brief note about the two digest modes**

Keep the docs aligned with current behavior.

**Step 3: Re-run CLI help**

Run: `./venv/bin/python cli.py --help`
Expected: command help renders normally.

### Task 3: Expand The Bundled Skill

**Files:**
- Modify: `skills/inspiration-daily/SKILL.md`
- Create: `skills/inspiration-daily/references/cli-workflow.md`
- Create: `skills/inspiration-daily/references/output-guide.md`
- Create: `skills/inspiration-daily/scripts/run_daily_raw.sh`
- Create: `skills/inspiration-daily/evals/evals.json`

**Step 1: Refactor the skill body**

Make the top-level skill concise and point to bundled references.

**Step 2: Add deterministic helper script**

Provide one helper script for the standard fetch + raw digest workflow.

**Step 3: Add test prompts**

Create realistic eval prompts that would trigger this skill.

**Step 4: Sanity-check the skill package**

Run: `find skills/inspiration-daily -maxdepth 3 -type f | sort`
Expected: `SKILL.md`, `references/*`, `scripts/*`, and `evals/evals.json` all exist.

### Task 4: Verify End-To-End State

**Files:**
- No new files required

**Step 1: Run unit tests**

Run: `./venv/bin/python -m unittest tests.test_cli -v`
Expected: PASS.

**Step 2: Run CLI smoke checks**

Run: `./venv/bin/python cli.py --help`
Expected: help output renders.

**Step 3: Run a non-networking digest smoke check if data exists**

Run: `./venv/bin/python cli.py digest --mode raw --hours 1 --output tmp/`
Expected: Markdown file written or graceful empty-state output.

### Task 5: Publish To GitHub

**Files:**
- Create: `.gitignore` if needed

**Step 1: Initialize repository**

Run: `git init`

**Step 2: Stage and commit**

Run: `git add .`
Run: `git commit -m "feat: repair inspire cli and package bundled skill"`

**Step 3: Configure remote and push**

Run: `git remote add origin https://github.com/bilppppp/ai_inspiration_bot.git`
Run: `git push -u origin master` or `main`

**Step 4: Request credentials only if needed**

If push fails for authentication, ask the user for a PAT and retry with the explicit authenticated remote flow they approve.
