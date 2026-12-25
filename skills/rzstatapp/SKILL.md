---
name: rzstatapp
description: Quick, read-only stats check-in for ANY of the owner's Android apps (Play Console + Firebase). Runs the Firebase sign-ups-per-day script, reads Play Console grow-overview (impressions, acquisitions by source, first opens, active devices, rating, last release) through Claude in Chrome, compares periods around releases and listing changes, then gives a summary + causes + prioritized recommendations in chat and logs the numbers for the next check. Use when the user says "rzstatapp", "stats of my app", "check Play Console stats", "run the stats script", "how is app X doing", or invokes /rzstatapp with an app name or folder.
---

# rzstatapp: stats check-in for any app (read-only)

Input: an app name, a package name or a local app folder. Default: the current working directory.
For a deep "why few installs" study with a published report, use `rzapp-growth-analysis` instead. This skill is the fast, repeatable check-in (about 10–15 min).

## Hard rules
- **READ-ONLY.** Never change a Play listing, release, Firebase, IAM, AdMob or FlutterFlow. Never click Envoyer/Publier/Enregistrer in Play Console.
- **Service-account keys are secrets.** Pass the key path to the script only. Never print, copy, commit or send the key, and never show the user's emails or phone numbers. The script keeps only dates and providers.
- **Every figure gets a source:** **PC** (Play Console), **AUTH** (Firebase Auth), **LOG** (the previous check in STATS_LOG.md), **H** (hypothesis). Say when a value was read from the height of a chart rather than from a tooltip.
- Small numbers: under ~30 events, say "too few to conclude" rather than inventing a trend.
- Open a new Chrome tab and close it at the end.

## Step 0: Identify the app
1. Find the app folder and read the latest `SESSION_*.md`, `CHANGELOG`, `STATS_LOG.md` and any memory notes about this app: earlier numbers, release dates, listing submissions.
2. Find the Firebase service-account key. Look in the app folder for a `*.json` whose content has `"type": "service_account"`. Check only the `type` and `project_id` fields; don't output the rest. If there is none, skip Step 1 and say so.
3. Find the Play developer id and app id from the notes. Otherwise open https://play.google.com/console, pick the developer account (the account picker may ask), and open the app from "Toutes les applis".

## Step 1: Firebase sign-ups (AUTH)
Run:
```
node "<SKILLS_DIR>\rzstatapp\stats_signups.js" --key <key.json> --days 60 --breaks <dates>
```
- `--breaks` = the dates of the last releases, listing submissions and any drop found in earlier checks. Take them from the notes or from Play Console → Vue d'ensemble de la publication → "Activité liée aux envois".
- Record: total in the window, avg/day, last 7d vs prior 7d, last 28d vs prior 28d, average per period, total users ever, providers. A provider share that changes suddenly (for example Google sign-ups drop to 0) points to a login bug: report it first.
- If the call returns 403, the key lacks `roles/firebaseauth.viewer`. Report it and continue without AUTH. Don't change IAM.

## Step 2: Play Console (PC), via Claude in Chrome
Load the Chrome tools in one ToolSearch call: tabs_context_mcp, tabs_create_mcp, navigate, computer, find, javascript_tool, get_page_text, browser_batch, tabs_close_mcp.

1. **Dashboard** `…/developers/<devId>/app/<appId>/app-dashboard`. Read with `document.body.innerText` (get_page_text returns almost nothing here):
   - last production release date and rollout %;
   - average rating ("Note moyenne");
   - the 28-day card values: acquisitions, first opens, monthly active devices, each with its delta %.
2. **Grow overview** `…/grow-overview` ("Accroître le nombre d'utilisateurs"), range "Les 28 derniers jours", metrics by device:
   - Click the **Couverture** card. Read "Exploration sur Google Play" and "Liens commerciaux et directs" totals and deltas from innerText.
   - Click the **Acquisitions** card. Read the split: Exploration / Liens / Non attribué, with deltas.
   - **Daily values:** the charts are canvas (no SVG paths). Scroll to the chart, take a full-size screenshot, and hover 3–4 points to get exact values from the tooltip (date + value). The y axis is linear from 0, so value = (y0 − y) / pixels-per-unit; work out the scale from two hovered points. Days are evenly spaced on x. Check that your daily values add up to the 28-day total.
   - If you need more history (for example to see a drop older than 28 days), switch the range to 90 days or 1 year and repeat.
3. **Search vs browse (optional, if search is a question):** Statistiques → metric store listing visitors (AR2_VISITORS…), dimension "Source de trafic" (STORE_SEARCH / STORE_BROWSE / DEEPLINK). Read the table rows via `[role=row]` textContent. Also read the search terms report if it exists.
4. **Publishing history:** "Activité liée aux envois" gives the dates of listing and release submissions. Put them on the timeline.

## Step 3: Analysis
Build one timeline: releases, listing submissions, impression changes, acquisition changes, sign-up changes.
- **Impressions lead and sign-ups lag** (about 1 week). Judge a listing change by impressions, not by sign-ups.
- Find **where** the loss or gain is:
  - Explore (Play browse/recommendations and search);
  - links (website, social, shares);
  - unattributed;
  - listing conversion (impressions → acquisitions).
- A drop that starts the day after a listing change → that change is the prime suspect. Search = 0 before and after → it is browse/recommendation placement, not keywords.
- Compare with the previous entry in `STATS_LOG.md`: better, worse or flat, and by how much.
- Note quality signals: the rating and how many ratings there are, the first-open rate (first opens / acquisitions), retention if available, and the date of the last release.

## Step 4: Output in chat (always this structure)
1. **Summary table:** measure | before | now | trend (↗ ↘ →). Rows: impressions/day, acquisitions (28 d) total and per source, AUTH sign-ups/day, rating, search traffic, last release.
2. **Causes:** 2–4 numbered lines, each with its source tag.
3. **Recommendations by priority:** numbered, each one action + why (data) + how. Pick from what the data supports, for example:
   - impressions recovering after a listing change → freeze the listing for 3–4 weeks and re-check;
   - links growing → push the Play link (website, in-app share button, socials);
   - few ratings → in-app review prompt after a success moment;
   - old release or visible bugs → ship a quality update (the owner builds/uploads);
   - search = 0 → check the search-terms report and keywords;
   - login provider anomaly → fix login first;
   - paid option (Google Ads app campaign): only as optional, say it costs money.
4. **Not recommended now:** levers the data argues against, with the reason. Examples: reverting a name when search = 0; A/B tests when impressions are under ~100/day.
5. End with one question offering the next step (a shareable page, or starting recommendation #N). Do nothing beyond that without the owner's OK.

## Step 5: Log for next time
- Append one dated section to `<app folder>\STATS_LOG.md`, creating it if needed:
  - the headline numbers (AUTH and PC), with sources;
  - the break dates used;
  - the top 3 recommendations.

  No keys and no personal data.
- Update or create the app's memory note with the same headline numbers and the date.
- Close the Chrome tab.
