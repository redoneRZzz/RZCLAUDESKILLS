---
name: rzbe4-post
description: Propose, write and publish a new English article on be4tradingforex.com (US audience) — ALWAYS checks first that the topic is not already published. Use when the user asks for a new post/article, "write the X post", topic ideas, or "next US long-tail post".
---

# Write and publish a be4tradingforex.com post

## 1. Duplicate check (mandatory, before proposing OR writing)
1. Run `python <PROJECT_DIR>\posts_2026-11-07\list_titles.py`. It writes all published posts and pages to `posts_2026-11-07\titles.tsv`.
2. Grep the file for the topic's keywords and synonyms, for example: `grep -i -E "stock|equit|shares" titles.tsv`.
3. If any post covers the topic, even partly, drop it or reframe it as a different angle, and tell the owner which post already covers it.
4. When proposing topics, list only the ones that passed, and say "checked against N published posts".

## 2. Write
- Write in English for US readers: ET times, USD, and CFTC/NFA rules (50:1 majors / 20:1 others, FIFO, no hedging).
- Aim for 900–1,400 words of plain HTML, following the style of `posts_2026-11-07\best-forex-pairs-beginners.html`:
  - a bold answer-first paragraph
  - H2/H3 sections and at least one table
  - 6–10 internal links (take the URLs from titles.tsv)
  - an FAQ (H3 questions)
  - the italic disclaimer
  - a Sources list of official sources only (BIS, CFTC eCFR, NFA, IRS, FINRA)
- Never invent numbers. Verify current facts with WebSearch. Remember that the FINRA PDT rule was replaced 2026-06-04.

## 3. Article image: ALWAYS a custom "expressive" illustration (owner rule, 2026-11-13)
Never use the generic template banner (`generate_hero` / `make_banner`) for new articles. Every article gets its own illustration that **shows the article's concept**, in the style of the approved reference `posts_2026-11-07\make_spread_image.py` (output: `growth_state\media\forex-spreads-explained.png`, post 2531).
- **Script:** copy `make_spread_image.py` to `posts_<date>\make_<slug>_image.py` and adapt it. matplotlib, 1200x630 PNG, saved to `growth_state\media\<slug>.png`.
- **Layout (keep it):**
  - dark brand background `#0e1726`, panels `#16233a`
  - top left: a big white bold title (~34 pt) with a muted one-line subtitle under it that says the key idea
  - left (~62% width): a concept chart or diagram drawn with matplotlib that makes the idea visible. Examples: bid/ask band widening at 5 PM ET (spreads); stop placement below a swing low with ATR distance (stop loss); a risk/reward ratio vs breakeven win-rate curve (expectancy); an ET session timeline with release times (economic calendar). Use the colors gold `#ffbe3c` (main), blue `#5b8cff` (second), red `#ff6b6b` (event markers with dashed lines + bold labels), muted `#90a2c4` for the axes.
  - right (~25% width): a rounded "card" with a concrete worked example from the article, for example a quote, a calculation or a rule, using numbers that match the text exactly
  - bottom right: `be4tradingforex.com` in gold
  - put a small "Illustration" note on the chart when the data is synthetic
- **Honesty:** synthetic price paths are fine for illustrations, but say so (chart note + caption). Every number on the card must match the article.
- **Check:** look at the PNG (Read it) before uploading. Text must not overlap and must be readable at phone size.
- **Use:** `media.upload(png)` → set as `post_thumbnail` (featured/og:image) **and** insert it in the body right after the bold opening paragraph. The theme does NOT show featured images on single posts. Use this markup:
  `<figure class="wp-block-image size-large"><img src="URL" alt="…" width="1200" height="630" class="wp-image-ID" /><figcaption>… (illustration).</figcaption></figure>`
- Set a descriptive attachment title. The attachment ALT CANNOT be set via XML-RPC: `custom_fields` with `_wp_attachment_image_alt` is silently ignored (protected meta), which left 73 featured images with empty alt until 2026-11-14. After the post is published with its body figure, run `python bing_2026-11-14/alt_fix/alt_fix2.py apply`. It copies the body figure's alt into the attachment alt for every featured image with an empty alt; it is idempotent and safe to re-run.
- Real MT5 screenshots: only when the owner supplies them (demo account, name/account number cropped). **NEVER launch the local MT5 terminal:** it can open a live account and start live EAs.

## 4. Publish
- Copy `posts_2026-11-07\publish_spreads.py` (it uploads the custom image + sets the featured image). Set the title, a slug that returns 404 before publishing, a Yoast title of 60 characters or fewer and a meta description of 160 or fewer, and category 2 (add 43 for risk topics).
- Verify: the page returns 200, the `<title>` and meta description are right, then run `python indexnow_submit.py <url>`.
- **Image SEO metadata (owner rule, 2026-12-08), MANDATORY after every publish or edit that adds images:** run `python <PROJECT_DIR>\img_meta_2026-12-08\img_seo.py <post_id>`.
  - It fills the media-library alt, caption and description from the page's alt, figcaption and article title. This replaces the old alt_fix2.py step.
  - It embeds XMP/IPTC in every size of our image files: title, description, creator "Be4TradingForex Editorial Team", copyright, credit, the article URL as licensor, and DigitalSourceType screenCapture or dataDrivenMedia. Never use trainedAlgorithmicMedia.
  - It verifies every file live. Accept only `bad 0`.
  - It only embeds XMP in images uploaded in 2026 or later, which are ours. Never claim copyright on third-party images such as book covers.
  - Every img tag must have a non-empty alt (a site-wide check on 12-08 found one without).
- Log it in `SESSION_<date>.md`.
