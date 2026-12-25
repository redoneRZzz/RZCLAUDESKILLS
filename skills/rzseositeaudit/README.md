# rzseositeaudit

Audits a whole site for SEO and scores it against the previous audit.

## How to use

```text
/rzseositeaudit
```

## You need

- Python 3
- Node.js with Lighthouse
- An ad-blocking flags script, `tools/noads.py` (not included)

## What it does

1. Crawls every sitemap URL.
2. Checks titles, schema, links and duplicates.
3. Runs mobile Lighthouse without ads.
4. Scores the site and lists recommendations.

## Result

`REPORT.md`, `crawl.csv`, `summary.json` and a score.

## Good to know

Read-only. Change the site address in the scripts to audit your own site.

Replace the `<PLACEHOLDERS>` before the first run: see the [main README](../../README.md#configure). Full instructions: [SKILL.md](SKILL.md).
