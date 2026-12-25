---
name: rzseositeaudit
description: Full read-only SEO site audit of be4tradingforex.com in one run - crawl of every sitemap URL, on-page and schema checks, redirects and SSL, internal and external links, false promises, download gate, near-duplicates, mobile Lighthouse without ads, llms.txt coverage - then a score comparable with the previous audits, a REPORT.md and numbered recommendations. Use when the user says "rzseositeaudit", "run SEO audit", "SEO site audit", "audit the site", or invokes /rzseositeaudit.
---

# RZSEOSITEAUDIT: SEO audit of be4tradingforex.com

Answer in the user's language, short tables. **Read-only: change nothing on the site.** Fixes start only when the owner picks them by number.
Use this skill rather than the generic `seo-audit` for this site: no subagents, and the scores stay comparable.

## Step 0. Prepare
- Find the newest `<PROJECT_DIR>\seo_audit_<date>\REPORT.md`: it is the baseline (scores, open recs). Read the memories `seo-audit-2026-12-03`, `software-schema-keep`, `action-table-problem-impact`.
- Create `seo_audit_<today>` (add b, c if it exists) and an `html` folder in the scratchpad.

## Step 1. Crawl, then offline checks (from the audit folder)
S = this skill folder, H = the scratchpad html folder.
```
python S/crawl.py H > crawl.log            # ~75 s, 5 connections
python S/analyze.py H ../<previous>/crawl.csv
python S/claims.py H
python S/links.py > links.log              # after analyze.py, which writes its input
```
- `analyze.py`: new and removed pages, gated / ungated downloads, old years in titles, pages with the holiday box, near-duplicates.
- `claims.py`: "no sign-up / no email" is true for the course, quiz and calculators, **false next to a download** (email form since 2026-12-20). Check image texts and metas too.
- `links.py`: only 404, 410 or a DNS error is dead. 403 = robots refused (BLS, CME, IMF, SEC...): report as "not verifiable", never as broken.

## Step 2. Server checks
- SSL: `echo | openssl s_client -connect www.be4tradingforex.com:443 -servername www.be4tradingforex.com | openssl x509 -noout -dates`
- Hops, with `curl -sIL`: http:// with and without www, https:// without www. Target: 1 hop. If http:// takes 2 and the "BE4 canonical host" block is intact in .htaccess, check the Force HTTPS setting of the hosting panel (owner login).
- 404 expected on an unknown URL, /tag/x/ and /wp-login.php. Security headers and robots.txt.
- llms.txt: count the sitemap URLs it lists; name the new pages it lacks.

## Step 3. Mobile Lighthouse (from the audit folder, in the background, ~3-4 min)
```
python S/lighthouse.py noads
```
- **Never run plain Lighthouse:** it hides its name in the user agent, so real ads load. The script refuses to run without the block list and prints "ad requests", which must be 0.
- Mode `ads` only if the owner asks for the speed with ads.
- One run per page: a few points are noise. Compare with the baseline of the previous audit.
- The PageSpeed API answers 429 without a key.

## Step 4. Google, Bing, backlinks
Take the numbers from the newest `topical_*/NOTES.md` if it is less than ~3 days old, and give its date. Otherwise suggest /rztopicalauthority; don't redo it here.

## Step 5. Score
Eight areas, judged against the baseline, with the reason for every change: crawl and indexability, on-page, structured data, speed, accessibility, internal linking, AI search, authority. Say that the area scores are judgements, not a formula. No cause stated as certain unless it was checked.
History: (empty: add date and score after each run)

## Known, never report as problems
- Category pages "thin" or "few links": the crawler skips their guide text.
- SoftwareApplication / WebApplication schema without ratings: kept by the owner, never propose removing it; no fake ratings.
- 404s on /detail/ and /shop/ (old spam), and the "unload is not allowed" console message.
- Local SEO, Google Business Profile, Facebook Pixel: not relevant here.
- Auto ads and AdSense settings: owner OK needed before any change.

## Step 6. Report and save
1. `REPORT.md`: score table (now / before / notes), Lighthouse table, links, numbered recommendations, what could not be verified, any slip made during the run.
2. Chat: the score first, then a table # | action | problem it solves | impact; mark what needs the owner's login; name the actions recommended first; end with one question naming them.
3. Log: one line in the top block of CLAUDE.md, one at the bottom of the session log; update the history line above and the audit memory.
4. Commit only the audit files, and push to the owner's GitHub (.gitignore excludes *.log; leave Lighthouse JSON files out).
