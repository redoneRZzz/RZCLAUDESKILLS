# rzbacktestingstrategy

Codes an MT5 Expert Advisor from written rules, analyses the backtest and publishes the results.

## How to use

```text
/rzbacktestingstrategy https://example.com/my-strategy/
```

## You need

- MetaTrader 5 with MetaEditor (Windows)
- Python
- The `rzbe4-post` skill for the article

## What it does

1. Reads the rules and lists the assumptions.
2. Codes and compiles the EA.
3. Gives you the tester settings: you run the test.
4. Analyses your HTML report.
5. Publishes the article and free downloads.

## Result

An EA, an analysis and a backtest article.

## Good to know

Claude never starts the MT5 terminal. Past results don't predict future results; this is not financial advice.

Replace the `<PLACEHOLDERS>` before the first run: see the [main README](../../README.md#configure). Full instructions: [SKILL.md](SKILL.md).
