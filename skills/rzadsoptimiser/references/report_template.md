# Final report template (Claude Docs artifact)

The owner shaped this structure on 2026-12-11. Keep it.
- **Part 1** holds every result and problem, sorted by category and type, with charts that explain them.
- **Part 2** is ONE merged action plan sorted by category. No "Option A / Option B" and no option numbers.
- Every action number comes with a table that says what problem it solves and the impact it will have.

Plain English, short sentences. Every number comes from the run's data (`report/metrics.json`, `report/tables/*.csv`). Never estimate a number you did not compute. Where an effect can't be estimated, say "not estimable" or "unknown".

## Skeleton

```
# AdSense profit plan: <Month YYYY> report, be4tradingforex.com
<date chip> · <me mention>
Lead paragraph: what the site earns (MAD and USD, days), the one-line diagnosis, how the report is organised
(Part 1 results by category, including every Google ad type vs the site on phones and desktop; Part 2 one plan).
"Since the last report:" one line on what changed and which actions are Done (monthly runs).

## 1. Findings: results and problems
Short intro, then the scorecard table:
| # | Category | Finding | Type | Effect on profit |
  Type = dropdown enum: Strength / Opportunity / Problem / Risk
  Effect on profit = dropdown enum: High / Medium / Low
"Data used:" paragraph: sources + window + run folder + link to the previous report.

### 1.1 Revenue                    chart: revenue per day by month (latest month in the accent colour, window average as a line)
### 1.2 Google traffic             chart: Google clicks per day by month, average position under each month
### 1.3 Devices and countries      chart: share of page views vs share of revenue, by device and by country (page RPM in labels/tooltip)
### 1.4 Traffic quality            chart: engaged-session rate by channel, site average as a line
### 1.5 Ad formats and placement   chart: revenue and impressions by ad format, phone vs desktop
                                    + table "Google ad type | Phone | Desktop | On the site now | Decision (action)" (from ad_types.md)
                                    + bullets: box-under-menu fill rate, title position, download-button distances
### 1.6 Policy, consent and account health   bullets (ads.txt, Policy center, consent messages, click rates)
### 1.7 SEO, speed and phone experience      click rate by position table + bullets (striking-distance queries, decaying pages, Lighthouse)
### 1.8 Revenue outlook                       scenarios table (Conservative / Realistic / Optimistic) + premium networks table (thresholds vs today)

## 2. Action plan to improve profit
One sentence: one plan; owner picks actions by number; nothing changes without the OK.
Week overview (ordered list: Week 1 ... Week 4, Later).

### All N actions: the problem each solves and its impact      <- REQUIRED, first in Part 2
| # | Action | Problem it solves | Impact it will have | Week |

### 2.1 Traffic quality and measurement
### 2.2 Policy and consent
### 2.3 Google traffic and content
### 2.4 Speed and phone experience
### 2.5 Ad formats and placement     (one line first: which other actions also touch the ads)
### 2.6 Income beyond AdSense
  each: | # | Action | Device (2.5 only) | Solves finding | Expected effect | Effort | Week | Status |
  Status = dropdown enum: To do / In progress / Done (carry over the owner's statuses from the previous report)
### 2.7 Rules to keep and rollback rules
  "Never:" bullets; "Left out on purpose:" line (ideas rejected and why); rollback table | Action | Undo when | How |
```

Number actions 1..N in plan order, with no gaps. When an action from the last report is Done, keep it with Status Done for one more report, then drop it.

## Categories (use the same names every run so reports compare)
Findings: Revenue · Google traffic · Devices and countries · Traffic quality · Ad formats and placement · Policy and consent · SEO, speed and phone · Outlook.
Actions: the six 2.x headings above.

## Building it with the Claude Docs connector
- Load the docs guides first: `guide(["topic.index"])`, and `["topic.charts"]` before the first chart.
- Make the skeleton first (title, byline, one `pending` block per section), open the link, then fill each section with `replace` on its pending id.
- Dropdowns: create the enums once per doc (Type, Effect on profit, Status), then place blocks `{"type":"dropdown","enum":<id>,"index":n}` through `<?claude block k?>`.
- Charts: live charts with inline rows (never a PNG). Follow the dataviz skill: one axis, thin bars, direct labels only where they fit, title says what it shows.
  - `data-claude-anchor` must be a string literal or a template literal, e.g. `` {`panel-${g === 'By device' ? 'device' : 'country'}`} ``. A ternary expression is rejected ("staged-with-errors").
  - Labels near a reference line collide. Move a label below the bar end when it sits within 14 px of the line.
  - Screenshot every chart after publishing and fix overlaps before moving on.
- Round consistently. If a chart computes 50.1%, the text says "about 50%", not "50.0%".
- One comment at most, for the one open question the owner must answer.

## Chat reply after publishing
1. The report title as a link.
2. Two or three lines on what Part 1 and Part 2 contain.
3. The full action table: `| # | Action | Problem it solves | Impact it will have | Week |`. The owner asked for it on 2026-12-11.
4. "Nothing was changed on the site, in AdSense or in GA4." Then ask which action numbers to start with.
