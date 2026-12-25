# rzadsoptimiser

Analyses AdSense revenue and ad placement, then builds one action plan.

## How to use

```text
/rzadsoptimiser
```

## You need

- Python with `pandas`, `matplotlib`, `requests`, `beautifulsoup4` and `playwright`
- Claude in Chrome, signed in to Search Console, GA4 and AdSense
- The parsers expect the French interface

## What it does

1. Copies the report tables to a local folder.
2. Runs the scripts in `scripts/`.
3. Audits ad placement with ads blocked.
4. Writes the findings and the plan.

## Result

One report with charts and numbered actions.

## Good to know

Read-only. Never load or click live ads from automated tools. Keep your real figures private.

Replace the `<PLACEHOLDERS>` before the first run: see the [main README](../../README.md#configure). Full instructions: [SKILL.md](SKILL.md).
