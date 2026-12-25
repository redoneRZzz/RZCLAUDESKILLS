# rzbe4-post

Proposes, writes and publishes a new article, after a duplicate check.

## How to use

```text
/rzbe4-post
/rzbe4-post write a post about swap fees
```

## You need

- Python with matplotlib
- Your own WordPress publishing scripts (referenced in SKILL.md, not included)

## What it does

1. Checks that the topic is not already published.
2. Writes the article, with sources and internal links.
3. Draws a custom illustration.
4. Publishes, checks the live page and submits it to IndexNow.

## Result

A live article with its own image and SEO metadata.

## Good to know

It publishes to a live site: read the draft first.

Replace the `<PLACEHOLDERS>` before the first run: see the [main README](../../README.md#configure). Full instructions: [SKILL.md](SKILL.md).
