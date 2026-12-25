---
name: rzbacktestingstrategy
description: Backtest a trading system from be4tradingforex.com in the MT5 Strategy Tester and publish the results, end to end. Steps: read the system's rules, code an MT5 EA (compiled with MetaEditor only), give the owner the tester setup (1 year, EURUSD only), analyse the report the owner sends, publish a "We tested it" article in the "MT5 Strategy Backtesting" category (menu sub-menu updates itself), add "Tested" marks and a free EA download, then one page per custom indicator with its own free MT5 download, all linked together. Use when the user says "rzbacktestingstrategy", "backtest this strategy", "create EA to backtest", "test the X system on MT5", or invokes /rzbacktestingstrategy with a system name or URL.
---

# RZBACKTESTINGSTRATEGY: MT5 backtest of a site system, then publish it

Answer in the user's language (usually English). Reference run: Dragon Fly, 2026-12-08 (EA in `BACKTESTINGSTRATEGY\DragonFly\`, article 3270, indicator pages 3281/3284/3287, work folders `backtest_dragonfly_2026-12-08\` and `posts_2026-12-08\`). Copy its scripts instead of starting from zero.

## Never
- **Never launch the MT5 terminal (terminal64.exe)**: it can open a live account and start live EAs. Compile only with `C:\Program Files\MetaTrader 5\MetaEditor64.exe /compile:"<file.mq5>" /log:"<file.log>"` (PowerShell `Start-Process -Wait -NoNewWindow`; the log is UTF-16, last line = "0 errors, 0 warnings"). The owner runs the tester.
- Never open account or credential files, and never type passwords.
- Never put the owner's real name in code, zips or pages: `#property copyright "Be4TradingForex"`.
- Never combine several indicators on one page (owner rule 12-08): **one page per indicator**, then link them all.
- Never invent numbers: every figure comes from the tester report or our own data scripts.

## 1. Read the system
- Use the URL/anchor the owner gives (e.g. `/5-minute-scalping-systems/#sys-dragon-fly`); don't search the disk for it. Get the text with XML-RPC `wp.getPost` (save `backup/<id>_before.json`) or the live page.
- Summarize to the owner: timeframe, pairs, indicators + settings, buy/sell rules, filters, stop, target, exits. List every assumption needed for custom MT4 indicators (what an "arrow" is, which formula, how many candles "agree" may span).

## 2. Code the EA
- Folder `<PROJECT_DIR>\BACKTESTINGSTRATEGY\<Name>\` holding everything for this system.
- `<Name>_EA.mq5`: CTrade; decisions on CLOSED bars only (once per new bar); one position at a time; custom indicators rebuilt inside the EA from their usual formulas; all settings as inputs (lots / risk %, SL, TP with per-pair auto values, indicator periods and levels, signal window, exit toggles, max spread filter, trading hours, magic); widen SL to the broker stop level if needed and count it; `OnDeinit` prints the signal counts to the Journal.
- Compile with MetaEditor (0 errors, 0 warnings), keep `compile.log`.
- `README.md` (install, rules, assumptions), `<Name>_EA.set` (name=value inputs), `BACKTEST_SETTINGS.txt`.

## 3. Tester setup for the owner (the owner's MT5 is in French)
Owner rules: **always 1 year, always ONE symbol (EURUSD)**.
| Champ | Valeur |
|---|---|
| Expert | BACKTESTINGSTRATEGYWEBSITE\<Name>_EA.ex5 (the owner's path) |
| Symbole | EURUSD, the system's timeframe (M5 for scalping) |
| Date | **Dernière année** |
| En avant | Non |
| Délais | Pas de latence, exécution idéale |
| Modélisation | Chaque tick basé sur les ticks réels |
| Profit en pips | **checked** (owner's standard setup since 12-08: results in pips, 0.1 lot EURUSD ≈ $1/pip) |
| Dépôt de garantie | 10000 USD, levier 1:50 |
| Optimisation | Désactivé; mode visuel off |
Inputs = tab **Placement** (tabs: Générale, Réglages, Placement, Backtest, Graphique, Agents, Journal): right-click > Charger > `<Name>_EA.set`. The owner sends the report: right-click Backtest tab > Rapport > HTML (saved in the system folder with `-hst`, `-holding`, `-mfemae` PNGs).

## 4. Analyse the report
- The HTML is UTF-16. Parse the summary (net, profit factor, trades, win %, avg win/loss, expected payoff, max consecutive losses, drawdown, holding time, history quality) and the deals table (`Transactions`): pair in/out deals, classify exits by comment (`sl`, `tp`, else signal exit), count/sum/median minutes per exit type, result per month and weekday, equity curve (save `equity.json`). Script pattern: `backtest_dragonfly_2026-12-08` session commands.
- Check the "Devise" line: "profit en pips" means pip results (0.1 lot EURUSD ≈ $1/pip).
- Write `ANALYSIS.md` in the system folder: setup, results table, exits table, months, reading (breakeven win rate = avg loss / (avg win + avg loss), stop vs noise, spread vs stop, redundant indicators), limits. Report to the owner briefly.

## 5. Publish the backtest article (rzbe4-post skill rules)
- Run the rzbe4-post duplicate check first. Slug `<system>-backtest` (404 before publish), Yoast title ≤ 60, meta ≤ 160.
- Content: green badge "✅ Tested in MT5: one year of EUR/USD M5 real ticks" + link to `#free-download`; bold answer-first paragraph with the key numbers; rules table; "How we tested it" settings table; results table; balance curve; monthly results; hour/day/month chart; exits table; holding-time chart; "Why it lost/won" (H3 per reason, MFE/MAE chart); "What could be tested next" (warn about overfitting, link /ea-optimization-overfitting-walk-forward/); "Free Download" section (id `free-download`); limits; FAQ; disclaimer; sources (tester report, MetaQuotes help https://www.metatrader5.com/en/terminal/help/algotrading/testing, CFTC advisory, 17 CFR Part 5).
- Featured image: the REAL equity curve + a results card (`backtest_dragonfly_2026-12-08\make_dragonfly_image.py`), Read the PNG and fix overlaps before upload. The 4 report PNGs go in the body with English captions (their labels are French).
- Categories: **57 MT5 Strategy Backtesting** + 5 Strategies. The menu item "MT5 Strategy Backtesting" and its sub-menu (All Backtests + one item per post of category 57, label = title before " Backtest"/":") are automatic in be4-growth.php (menu ids 990060+; 990040 belongs to Forex Quiz). Nothing to edit for a new system.
- Publish script pattern: `backtest_dragonfly_2026-12-08\publish.py`. Then `python bing_2026-11-14/alt_fix/alt_fix2.py apply`.

## 6. Free EA download
- Zip `Be4_<Name>_EA_MT5.zip` = .ex5 + .mq5 + .set + README.txt (public README: install, rules, assumptions, the test result and "demo/backtest only, not financial advice"; drop the "send me the report" part). Check the .mq5 has no personal name.
- Upload by FTP (`audit_fixes_2026-11\ftp.py` put) to `/wp-content/uploads/<yyyy>/<mm>/`, check 200 application/zip.
- Dark button markup (class `be4-dl`, background #14213d) as on the existing MT5 pages.
- Since 2026-12-20 every link to a file in /wp-content/uploads/ is gated automatically by the email pop-up (be4-ux.php "Download gate"): just link the zip normally, never add [optinlocker]. Test: the page HTML must show data-be4dl and no raw .zip href.

## 7. "Tested" marks on the source system page
- In the overview table: a small green "✅ Tested" link next to the system name.
- Under the system's H2: a green box "✅ Tested in MT5: …key numbers… See the full backtest and analysis, or download the free EA (.zip)."
- Back up the post JSON first; use `str.replace` with `count == 1` asserts (no `%` formatting: texts contain "%").

## 8. One page per custom indicator
For each custom indicator of the system (not built-in MT5 ones):
- Original MT5 indicator `BACKTESTINGSTRATEGY\<Name>\indicators\Be4_<Indicator>.mq5`, same formula as the EA, colors/arrows/levels, `InpAlerts` (off by default), `#property link` = its own page URL. Compile (0/0). Zip `Be4_<Indicator>_MT5.zip` (.ex5 + .mq5 + README.txt), upload.
- Own data: compute on HistData EUR/USD M1 (`s3_nfp_study_2026-11\raw_m1\eurusd_2026*.zip`, New York time, resample to the timeframe) a distinctive fact per indicator vs its plain cousin (signals per day, time above/below levels, run lengths). Pattern: `posts_2026-12-08\make_single_ind_images.py` + `ind_stats.json`.
- Own featured image per indicator from real bars (price panel + indicator panel + stats card).
- Article per indicator (rzbe4-post rules, category 4 Indicators, slug `<indicator>-indicator-mt5`): what it is, calculation steps, inputs table, how to read it, our data table, how the system uses it (link the backtest), download + install steps (link /how-to-install-indicators-mt5/ and /free-mt5-indicators/), "Related Indicators" list linking the sibling indicator pages, FAQ, disclaimer, sources.
- Add each slug (and the backtest slug) to `be4g_mt5_slugs()` in be4-growth.php so they appear as cards on /free-mt5-indicators/.
- Add the new backtest as a row in the category 57 table: the `get_the_archive_description` filter (class be4-bt-table) near the end of be4-ux.php (WordPress strips tables from category descriptions, so it lives in code).

## 9. Link everything
- Backtest article: each indicator name in the rules table → its page; limits section → the three pages.
- Source system page: indicator names in the system row → their pages (also in other systems on the page using the same indicator).
- Indicator pages ↔ each other, ↔ backtest, → system page, → hub.
- Verify with a script: every page 200, titles, zips listed, link counts, no link to drafts.

## 10. Deploy rules for be4-growth.php
- Download the live file first to `backup/be4-growth.live-pre-<change>.php`, `cmp` it with the local copy, edit locally, then `deploy.py be4-growth.php` (lints on the server, checks 9+ pages, auto-rollback to the backup named in FILES).
- A page removed or merged: set it to draft and add a 301 (template_redirect block in be4-growth.php) to the best page or hub.

## 11. Finish
- **Image SEO metadata (owner rule, 2026-12-08):** run `python <PROJECT_DIR>\img_meta_2026-12-08\img_seo.py <article_id> <indicator_page_ids> <source_page_id>`. Accept only `bad 0`.
  - It covers the media-library alt, caption and description, plus XMP/IPTC in every file size, and it verifies every file live.
  - Screenshot file names should contain `tester-settings`, `results-report` or `screenshot`, so they are tagged as screenCapture.
- **Real screenshots in the article (owner, 2026-12-08):** the owner's `setup.JPG`/`MT5BACKTESTSETUP.JPG` goes under the settings table, and the Results section of the report goes under the results table.
  - If the owner did not send a results screenshot, make it yourself from the report HTML with Playwright, cropping the rows from "Résultats" to "Moyenne Pertes consécutives". The pattern is in `backtest_macross_screens_2026-12-08/shot.py`.
  - Captions must say the terminal or report is in French.
- IndexNow all new/changed URLs (`python indexnow_submit.py <urls>`).
- Log in `SESSION_2026-11-21.md` (bottom), update the top block of CLAUDE.md (post ids, rollback files, Next: GSC request indexing for the new posts), update memory `dragonfly-ea-backtest.md` or a new `<name>-ea-backtest.md`.
- Report to the owner in a short table: pages + URLs, downloads, links added, what is left (GSC indexing, social promotion via /rzsocialposte). Commit only if the owner asks (the owner's GitHub).
