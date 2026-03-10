# CLI Workflow Reference

Use these commands from the repository root.

## Standard daily scan

```bash
./venv/bin/python cli.py fetch --source all --days 2
./venv/bin/python cli.py digest --mode raw --hours 24
```

This is the default path when the user wants fresh inspiration without AI interpretation.

## Source-specific scans

RSS only:

```bash
./venv/bin/python cli.py fetch --source rss --days 1
```

Arxiv only:

```bash
./venv/bin/python cli.py fetch --source arxiv --days 2
```

## AI digest

Only use this if the user explicitly wants scoring, ranking, or deeper analysis and API keys are configured.

```bash
./venv/bin/python cli.py digest --mode ai --hours 48
```

## Locating the latest report

The digest command writes Markdown to `inspire/` by default. After generating a report, locate the newest file in that directory and read it before answering.
