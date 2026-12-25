# rztopicalauthority

Checks Search Console, Bing, the inbox and backlink follow-ups in one run.

## How to use

```text
/rztopicalauthority
```

## You need

- A Bing Webmaster API key
- Claude in Chrome, signed in to Search Console
- Your own `mailer/` and `secrets_env` modules (used by `checks.py`, not included)

## What it does

1. Runs `checks.py` for the inbox, Bing and outreach.
2. Reads Search Console.
3. Drafts the follow-ups that are due.
4. Reports and saves the numbers.

## Result

Short tables and numbered proposals.

## Good to know

No email is sent without your OK.

Replace the `<PLACEHOLDERS>` before the first run: see the [main README](../../README.md#configure). Full instructions: [SKILL.md](SKILL.md).
