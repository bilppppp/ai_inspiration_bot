# Inspire Repair And Skill Packaging Design

## Scope

Repair the broken `fetch` command path, make the repository's bundled `inspiration-daily` skill a real skill package instead of a lone `SKILL.md`, and prepare the project for GitHub publication.

## Current State

- `cli.py` calls `fetch_rss_feeds(..., days=args.days)`.
- `fetchers/rss_fetcher.py` expects an `hours` argument, so `fetch --source rss` crashes immediately.
- `README.md` documents `--hours` for `fetch`, but the CLI currently exposes `--days`.
- `skills/inspiration-daily/` contains only `SKILL.md`, with no supporting scripts, references, or eval prompts.
- The workspace is not yet a Git repository.

## Approach Options

### Option 1: Change CLI to `--hours`

Align the CLI with the current RSS fetcher implementation and the README.

Pros:
- Minimal change in code surface.
- Matches RSS fetcher semantics.

Cons:
- Arxiv fetcher already uses `days`.
- Existing local usage may already depend on `--days`.
- Creates an awkward split unless both fetchers are refactored.

### Option 2: Change RSS fetcher to accept `days`

Align the RSS fetcher with the CLI and Arxiv fetcher.

Pros:
- Smallest behavioral fix.
- Keeps a single mental model for `fetch`.
- Avoids changing the user-facing CLI contract.

Cons:
- README still needs correction because examples currently mention `--hours`.

### Option 3: Support both `--days` and `--hours`

Add compatibility in the CLI and normalize internally.

Pros:
- Most flexible.
- Preserves old and documented usage.

Cons:
- More code and more edge cases than needed for this repo.
- YAGNI for a small CLI.

## Recommended Design

Use Option 2.

Change `fetchers/rss_fetcher.py` to work in days, keep the CLI contract stable, add regression tests around command dispatch, and update the README to document the actual parameters. Then expand `skills/inspiration-daily/` into a proper bundle with:

- `SKILL.md` as the top-level workflow
- `references/` for source and output guidance
- `scripts/` for deterministic helper entrypoints
- `evals/evals.json` with realistic trigger prompts

## Data Flow

1. `cli.py fetch` initializes the DB.
2. RSS fetch uses the curated feed list and filters entries newer than `now - days`.
3. Arxiv fetch uses category scans over the same day window.
4. `digest raw` or `digest ai` renders Markdown from SQLite.
5. The skill package points the model to the relevant commands and bundled helper script.

## Error Handling

- Preserve current tolerant fetch behavior for broken feeds.
- Ensure the CLI no longer crashes on valid `fetch` invocations.
- Keep script helpers thin and shell-safe.

## Testing

- Add unit tests for `cli.py fetch` dispatch:
  - RSS-only path passes `days` correctly.
  - Arxiv-only path passes `days` correctly.
  - `all` invokes both.
- Run the tests red-green.
- Run CLI help as a smoke check after changes.

## Git Publishing

Initialize a fresh Git repository in this directory, commit the repaired project, set the provided GitHub remote, and attempt a push. If the environment lacks stored GitHub credentials, request a PAT from the user at that point.
