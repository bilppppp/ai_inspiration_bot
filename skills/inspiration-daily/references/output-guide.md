# Output Guide

Use the generated Markdown file as the source of truth.

## If the user wants the full payload

- Return the path to the newest digest file.
- Summarize the overall shape in 2-4 lines.

## If the user wants only papers

- Focus on the `Arxiv` section.
- Mention category names such as `cs.AI` or `cs.LG`.
- Preserve paper titles and links when relevant.

## If the user wants only blogs or RSS

- Focus on the technical blog section.
- Preserve source names because that is part of the curation value.

## If the user asks how the system works

Explain the pipeline in this order:

1. fetch from curated RSS and Arxiv
2. store in SQLite with deduplication
3. render raw or AI digest Markdown

Keep the explanation short unless they ask for architecture detail.
