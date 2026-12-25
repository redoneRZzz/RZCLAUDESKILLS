# rzstatapp

Quick stats check for an Android app: Play Console and Firebase sign-ups.

## How to use

```text
/rzstatapp My App Name
node stats_signups.js --key key.json --days 60
```

## You need

- Node.js 18+
- A Firebase service-account key with `roles/firebaseauth.viewer`
- Claude in Chrome, signed in to Play Console

## What it does

1. Counts sign-ups per day.
2. Reads impressions, acquisitions and rating.
3. Compares periods around releases.
4. Gives causes and priorities.

## Result

A summary table and an entry in `STATS_LOG.md`.

## Good to know

Read-only. Never commit your service-account key.

Replace the `<PLACEHOLDERS>` before the first run: see the [main README](../../README.md#configure). Full instructions: [SKILL.md](SKILL.md).
