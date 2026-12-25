---
name: rzapp-growth-analysis
description: Deep, read-only analysis of why a Google Play app gets many or few installs, given its name (or Play URL / package). Works for any app on the Play Store. Public data is always used. For the owner's own apps it also uses Play Console, Firebase, AdMob, Cloud Console and FlutterFlow. It ends in a published Artifact report with ranked causes and numbered options. Use when the user says "analyse app X", "why does X get (few/many) installs", "app growth report", "analyse this Play Store app", or invokes /rzapp-growth-analysis with an app name.
---

# App growth analysis (standalone)

Input: an app name as shown on Google Play, a Play URL, or a package name. An optional local folder may hold the app's code, scripts or notes.

## Step 0: Identify the app and choose the mode
1. Search Google Play for the name and confirm the exact app: title, developer, package, URL. If several apps match, list the top 3 and ask the owner which one.
2. Choose the mode:
   - **Owner mode:** the app is in the owner's Play Console. Use all the data sources below.
   - **Public mode:** someone else's app, for example a competitor or an app to study. Use only public data: Play pages, Google search, autocomplete, Trends, reviews and the developer's website. Skip every console step and say so in the report.
3. In owner mode, find the Firebase project and the local folder: check `google-services.json` and the session notes. Ask once if you can't find them.

## Hard rules
- **READ-ONLY everywhere.** Never change a Play listing, Firebase, Auth, AdMob, FlutterFlow, IAM or billing. Never push a build, write to Firestore or accept terms.
- **Service-account keys are secrets.** Use them only from local scripts. Never print, copy, commit or send them. Raw exports that contain phone numbers or emails stay local; anything published uses hashed IDs.
- **No guessing.** Every figure gets a source tag:
  - **PC** Play Console
  - **AUTH** Firebase Auth
  - **FS** Firestore
  - **GA** Analytics
  - **CLOUD** Cloud Logging/Monitoring
  - **ADM** AdMob
  - **FF** FlutterFlow
  - **PLAY** public Play pages
  - **WEB** Google search, autocomplete or Trends

  Anything else is labelled **H** (hypothesis).
- **Where files go:** new scripts and outputs go in `<app folder>\analysis_<YYYY-MM>\`, or in `<ANALYSES_DIR>\<app>_<YYYY-MM>\` when there is no folder. Don't edit existing scripts or notes.
- **Tools:** use Claude in Chrome for the consoles and Play pages; the owner is signed in. Use only the read tools of the FlutterFlow MCP.
- **Benchmarks** are Play's peer medians, the app's own history and the top competitors on its search terms. Never benchmark against another of the owner's apps.

## Step 1: Public picture (both modes)
- **Listing:** title, short and full description, category, installs band, rating and rating count, last update, size, "Contains ads" and in-app purchases, Data safety, languages, screenshots, icon, release notes and version history if visible.
- **Reviews:** the latest 30–50 with dates. Group them into themes: why people installed, complaints, and features they asked for. Watch for reviewers who seem to want a different app (an intent mismatch).
- **Promises vs reality:** compare what the description promises with what reviews and screenshots show.
- **Outside presence:** a website, social pages, web pages linking to the app, and press.

## Step 2: Search demand and position (both modes)
- Run Google autocomplete, Trends and Play search for the app's exact title, the name variants and the generic terms of its niche, in each relevant language.
- For the top 5–8 terms, record the app's Play rank and the top 5 apps on each term: rating, installs, last update and exact title.
- **Name-match effect:** do people already search a term that exactly matches the app's name? Does that name collide with a known brand or company, which brings traffic but also legal risk? Is a name-like search still unclaimed, so that no app has that exact title? Never suggest copying a trademark.
- **Web demand:** "how to…", templates, Excel files, calculators. These could feed a web channel to the app.

## Step 3: Owner mode only, internal data
- **Login health first:** Identity Toolkit error rate by method over 30 days, and Cloud Logging `resource.type="identitytoolkit_project"`. If people can't sign up, say so first.
- **Funnel (AUTH/FS):**
  - signups per day since launch: 7/30/90/365-day averages, trend, best day and best month, day of week, with releases and listing edits marked on the same timeline;
  - signups by method and by country;
  - impressions → listing visitors → installs → accounts → first saved record → D1/D7/D30/D90 activity ("seen" = the latest of last sign-in, token refresh and last record);
  - time to the first record, and retention split by activation level;
  - flag owner and test accounts;
  - bot check: the hour-of-day curve and signup bursts.
- **Play Console:**
  - acquisitions by source per month (explore, search, links, unattributed);
  - listing conversion by source vs the peer median, and impression → visit rate;
  - **search terms** with visitors, conversion and estimated installs (visitors × conversion);
  - countries and languages compared with the listings that exist;
  - vitals, policy issues, experiments, and Data safety vs what the app really collects.
- **Analytics and Crashlytics:** are events actually being sent?
- **AdMob:** per ad unit, requests, impressions, eCPM, revenue, revenue per account, and CTR by country. A very high CTR suggests accidental taps.
- **FlutterFlow (read-only):** where ads fire (interstitials on page load or on a tap), the onboarding and login flow, and whether the features the listing promises exist.

## Output: an Artifact report (always)
Load the `artifact-design` skill. Write the page to the output folder as `<APP>_REPORT.html`, then publish it with the Artifact tool, using icon "chart". Sections:
1. **Header:** app, package, mode (owner or public), date, source-tag legend, and "read-only: nothing was changed".
2. **The five reasons, ranked by impact:** many or few installs, each with evidence tags, plus one bottom-line sentence with the key number.
3. **KPI tiles (4):** for example new users per day or the installs band, listing conversion vs peers, rating, D30 retention or review sentiment.
4. **Funnel and signups-per-day chart** (owner mode): an inline SVG with the 7-day average and release markers. In public mode, show the installs band, the rating trend and the review timeline instead.
5. **Acquisition and search:** sources (owner mode), search terms, and a countries/languages table.
6. **Search positions table** and "Is there a name-match opportunity or risk?".
7. **Monetization, ads and login health,** when relevant.
8. **Competitor table:** the top competitors on the main terms.
9. **Confirmed causes vs hypotheses.**
10. **Risks:** High / Medium / Low, covering policy, trademark, ratings, concentration and data accuracy.
11. **Options, ranked by expected impact:** numbered, each with a one-line reason and tags. End with "Nothing here has been applied. Pick by number."
12. **Method and limits:** what couldn't be measured, and what public mode cannot see.

Also save a short `.md` summary next to the HTML.

## After the report
- Give the owner the link and the top 5 reasons in chat.
- For an owner app, offer to turn the options into a phased action plan, but don't do it yet. The plan follows these rules:
  - back up the FlutterFlow YAML before each edit, and run validate_yaml;
  - every Play, Firebase or AdMob change needs the owner's OK;
  - the owner builds and uploads.
- For an owner app, update the Play Store apps memory note with the headline numbers and the report link.
