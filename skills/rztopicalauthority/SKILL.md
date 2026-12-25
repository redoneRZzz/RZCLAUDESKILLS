---
name: rztopicalauthority
description: Topical-authority check-in for be4tradingforex.com in one run — Google Search Console (performance, indexing, new-post inspection), Bing Webmaster Tools (API), the editorial inbox, and the backlink outreach follow-ups that are due (drafted, never sent without the owner's OK). Use when the user says "rztopicalauthority", "check search console and bing", "check inbox", "backlink follow-ups", "GSC + Bing + inbox", or invokes /rztopicalauthority.
---

# RZTOPICALAUTHORITY: GSC + Bing + inbox + backlink follow-ups

Answer in the user's language (usually English). Read-only except two things: GSC "Request indexing" (allowed, ~11/day quota) and drafting follow-up queues. **No email is sent without the owner's OK per send.**

Work folder for each run: `<PROJECT_DIR>\topical_<YYYY-MM-DD>\` (create it).

## Step 1. Inbox + Bing + follow-up table (one script)
```
cd <PROJECT_DIR> && PYTHONIOENCODING=utf-8 python <SKILLS_DIR>/rztopicalauthority/checks.py topical_<date>
```
It prints:
1. **Inbox** (IMAP, editorial, INBOX + spam, last 10 days) with Message-IDs. Read every new non-automatic message in full (IMAP fetch BODY.PEEK[], text/plain, cut the quoted part; use `PYTHONIOENCODING=utf-8`). Spam folder too: real replies sometimes land there.
2. **Bing** via the BWT API (key BING_API_KEY in growth_state/secrets.env via secrets_env): impressions/clicks, index count trend, crawl errors, external links. JSON saved in the run folder. Compare with the previous `topical_*` folder or the CLAUDE.md numbers.
3. **Outreach table** from `mailer/sent_log.csv`, grouped by thread: `DUE` (>= 6 days, no follow-up), `wait (n d)`, `followed up`, `closed: reason`. Rules: **one follow-up per thread, ever**; after that, the thread is done. Threads the owner closed go in the `CLOSED` dict of checks.py.

## Step 2. Google Search Console (Claude in Chrome)
- Browser: the Chrome profile signed in to Search Console (deviceId `<BROWSER_DEVICE_ID>`). Property URL-prefix `https://www.be4tradingforex.com/`, UI in French.
- **Performance 28 days:** navigate to `https://search.google.com/search-console/performance/search-analytics?resource_id=https%3A%2F%2Fwww.be4tradingforex.com%2F&num_of_days=28`, read totals with get_page_text, then click the "Pages" tab and read both tables with javascript_tool: `[...document.querySelectorAll('table')].map(t=>[...t.querySelectorAll('tr')].slice(0,13).map(r=>r.innerText.replace(/\?/g,'')...))` (strip "?" or the output is blocked).
- **Indexing report:** `https://search.google.com/search-console/index?resource_id=...`: read "Dans l'index", "Non indexées" and the reasons. Old spam URLs can show as "Introuvable (404)": don't click "Valider" for those. The report lags several days; confirm any single URL with URL Inspection.
- **URL Inspection** of posts published in the last ~14 days + the course hub 2797: overview page, click the top bar (find "URL inspection search input" or ~660,28), type the URL, Enter, wait 10 s, screenshot (scale 0.5). "Cette URL est sur Google" = indexed. "Google ne reconnaît pas cette URL" = unknown.
  - Request indexing only if it was NOT requested in the last ~7 days (re-requesting doesn't raise priority). Click via `find("visible DEMANDER UNE INDEXATION button")` + the non-hidden ref, wait ~30 s for "Indexation demandée", Masquer ~875,375. Quota ~11 per rolling 24 h.
  - Details and coordinates: memory `gsc-request-indexing.md`.
- Also glance at Vue d'ensemble messages (bell count) only if something looks wrong.

## Step 3. Backlink follow-ups
- For each `DUE` thread, and threads becoming due tomorrow, draft ONE short follow-up in a queue file `mailer/queue_<date>_fu_<name>_DRAFT.json`:
  - `"id": "<original id>-fu"` (send_outreach.py only accepts follow-ups with exactly this id), `"followup_of": "<original id>"`, `"in_reply_to": "<message_id from sent_log>"`, subject `Re: <original subject>`.
  - 3-5 sentences: greeting by the same name as the original, the one key number again, the link, "If it isn't a fit, no problem, and thanks for your time." Signature: Be4TradingForex Editorial Team / <EDITORIAL_EMAIL>.
  - Check every link returns 200 before showing the draft. Owner rules: say "for traders" (not "US traders"); never offer an article text that was promised as exclusive elsewhere; never pay for links (stop and ask if a site asks for money).
- Dry run: `python mailer/send_outreach.py <queue> --dry`. Show the owner the recipients + bodies; send only after "OK/send" for those items: `python mailer/send_outreach.py <queue>`.
- **Replies in the inbox** (accepted pitches, editor questions): draft the answer as a markdown file in `outreach_writeforus_2026-11/` with the `in_reply_to` Message-ID, mark `[OWNER]` for anything only the owner can supply (photos, real-name details, country, socials, money). Never invent personal details.
- Also check any non-email channel (guest posts, directories, forums) dated in CLAUDE.md.

## Step 4. Report + save
Report in this order, short tables:
1. GSC: clicks / impressions / CTR / position (28 d) vs the last saved numbers; indexed count; new-post inspection results; requests made.
2. Bing: index trend, impressions/clicks, errors, links.
3. Inbox: each new message, one line, what it needs.
4. Follow-ups: drafted (recipient + one-line gist), waiting (date due), closed.
5. Numbered proposals for the owner (sends to approve, missing owner inputs, next indexing/authority actions).
Then write `topical_<date>/NOTES.md` with the numbers, and update the dated "Next" lines in the top block of CLAUDE.md. Commit only if the owner asks (the owner's GitHub).

## Never
- Send an email, post, or form without the owner's OK for that send.
- Type passwords or sign in; the owner signs in.
- Follow up twice on the same thread, or follow up threads in `CLOSED`.
- Click "Valider la correction" on the 404 report.
