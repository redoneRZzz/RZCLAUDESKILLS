---
name: rzsemrush-benchmark
description: Read-only Semrush benchmark and competitor analysis for ANY website, done through the Semrush web interface already open in the user's Chrome (semrush.com, with your own subscription). Covers Domain Overview, Organic Positions, Competitors, Keyword Gap, Backlink Gap and Backlinks. Ends in a REPORT.md and a private Artifact with ranked recommendations for ranking on Google. Use when the user says "semrush benchmark", "competitor analysis for <site>", "benchmark <domain>", "analyse competitors with semrush", or invokes /rzsemrush-benchmark with a domain.
---

# Semrush benchmark + competitor analysis (standalone)

**Input:** a domain, for example `example.com`.
**Optional input:**
- a country database (default **US**);
- a local project folder.

If no domain was given, ask for one.

## Step 0: Context
1. **Find the project folder.** If the working directory belongs to this site (CLAUDE.md, or a folder named after the domain), read:
   - CLAUDE.md;
   - any earlier Semrush or SEO analyses (`SEMRUSH/`, `seo_*`, `audit/`, `*BENCHMARK*`).
   Use their numbers as the **baseline** and say what has changed. Don't redo work that is already there.
2. **Pick the country database.** Use the site's target audience: from CLAUDE.md or memory, or the database where the site has the most traffic. If you can't tell, use US. Ignore keywords from markets outside that target.
3. **Find the existing content.** If the project has a script that lists published posts (for example `posts_*/list_titles.py`), run it. Otherwise read the site's sitemap. You'll need this list to check gaps against what's already published (Step 2).

## Hard rules
- **Browser.** Use Claude in Chrome (`mcp__claude-in-chrome__*`):
  - load the tools in ONE ToolSearch call;
  - call `tabs_context_mcp` first;
  - work in the Semrush tab the user already has open, or in new tabs on the same host.
- **READ-ONLY.**
  - Never type passwords.
  - Never change account settings.
  - Never create or delete projects or tracking.
  - Never start a trial or buy anything.
- **When to stop and tell the user:** a login page, a CAPTCHA, a "limit reached" page, or a quota page. Never get around them.
- **Reading data:** use `get_page_text` or `read_page`. Use screenshots only for charts. Don't download CSV exports unless the user OKs it (state the file name first).
- **No guessing.** Every number comes from a Semrush screen you actually read; note which report. If a report didn't load, write "not available".
- **The site itself:** never change anything on the analysed site. This skill only analyses and recommends.

## Step 1: Collect data
Save the raw numbers as you go in `<project>/SEMRUSH/benchmark_<YYYY-MM-DD>/raw_notes.md`. If there is no project folder, save them in the scratchpad.

1. **Domain Overview** for the domain:
   - Authority Score;
   - organic keywords, traffic and trend;
   - paid traffic, if any;
   - referring domains and backlinks;
   - top keywords, top pages, SERP features.
2. **Organic Research > Positions:**
   - every top-100 keyword: URL, position, volume, KD, intent;
   - **striking distance** keywords: positions 4-30, highest volume and lowest KD first;
   - **Position Changes:** new, lost, improved, declined.
3. **Organic Research > Competitors:**
   - Pick 5 real organic competitors:
     - 2-3 big leaders;
     - **2-3 small sites with an Authority Score close to ours that still rank.** These are the realistic benchmarks.
   - Leave out marketplaces and generic giants (Wikipedia, YouTube, Reddit) unless they matter.
4. **For each competitor:** AS, keywords, traffic, referring domains, top 10 pages by traffic, and the content formats that win (tools and calculators, glossaries, courses, data studies, comparisons, local pages ...).
5. **Keyword Gap** (us vs 3-4 competitors):
   - "Missing" and "Weak" keywords, KD 0-29 first;
   - group them into topic clusters with total volume.
6. **Backlink Gap:**
   - find domains that link to 2+ competitors but not to us;
   - keep only realistic targets: resource pages, libraries, edu/gov, directories, niche blogs, tool lists;
   - skip PBNs, casino/adult content and paid spam.
7. **Backlink Analytics** for us:
   - new and lost referring domains;
   - share of toxic or spam links;
   - anchor mix;
   - top linked pages.
8. **Our pages:**
   - which URLs earn traffic;
   - which important pages (money pages, tools, hubs, studies) rank nowhere.
9. **Optional, if quota allows:** Keyword Magic Tool or Topic Research on 2-3 seed terms where competitors are weak.
10. **Optional:** Site Audit, but only if a project already exists for the domain. Read it; never create one.

## Step 2: Analyse
- Compare us with the competitors (table) and with the baseline, if one exists.
- Explain why the competitors outrank us: authority, content depth, formats, intent match, freshness, internal links, technical issues.
- Check every proposed content gap against the existing-content list. Drop topics that are already covered. Recommend upgrading the existing page instead.

## Step 3: Report
Write `REPORT.md` in the benchmark folder with:
- a) an executive summary (5 lines);
- b) a table of us vs the competitors;
- c) what changed since the baseline;
- d) striking-distance keywords, each with the exact page to improve and how (title/H1, sections, FAQ, internal links, intent);
- e) the top 10 content gaps by cluster, with volume and KD, checked against existing pages;
- f) a backlink target list (max 30, with why each one fits and the angle to pitch);
- g) technical and on-page issues Semrush shows.

**RECOMMENDATIONS:** a numbered list ranked by impact/effort. Each item has:
- the action;
- the target URL or keyword;
- the expected effect;
- the effort (S/M/L);
- whether it needs the owner.

Split them into **this week / this month / later**.

**Respect the project's standing rules** from CLAUDE.md and memory. For be4tradingforex.com that means:
- new articles go through the rzbe4-post skill, with a custom illustration;
- no fake ratings or schema;
- outreach only after the owner OKs each send;
- no copyrighted PDFs;
- never link the MQL5 profile.

## Step 4: Deliver
- Publish the report as a **private Artifact** (load artifact-design first) and give the link.
- Summarise the top 5 recommendations in chat.
- Stop there and let the user pick recommendations by number. Change nothing on the site.
