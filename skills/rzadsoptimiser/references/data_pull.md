# Pulling the raw tables (read-only)

Every table is copied from the report page in Chrome (owner signed in) and saved by a local receiver into `<run>/data/raw/`. Nothing is changed in GSC, GA4 or AdSense.

## Receiver
```
cd <run> && RZADS_RUN=<run> python <SKILLS_DIR>/rzadsoptimiser/scripts/receiver.py
```
Run it in the background. It listens on 127.0.0.1:8765 and writes `data/raw/<NAME>`. Stop it (by its task id) when all tables are in.

## Copy one table (javascript tool on the report page; change NAME)
GSC and GA4:
```js
const rows=[...document.querySelectorAll('table tr')].map(r=>[...r.querySelectorAll('th,td')].map(c=>c.innerText.trim().replace(/\s*\n\s*/g,' | '))).filter(r=>r.length>1);
const f=document.createElement('form');f.method='POST';f.action='http://127.0.0.1:8765/save?name=NAME';
const t=document.createElement('textarea');t.name='d';t.value=rows.map(r=>r.join('\t')).join('\n');f.appendChild(t);document.body.appendChild(f);f.submit();
```
AdSense: same, with `document.querySelectorAll('[role=row]')` and cells `[role=gridcell],[role=columnheader],[role=rowheader]`. Set "Afficher les lignes" to 500 first.

After each submit the tab shows the localhost page. Navigate back in a **separate** step. The form POST needs no browser permission. If Chrome shows a Local Network Access prompt, do not approve it: tell the owner.

UIs are in French. The parsers in `common.py` handle French numbers ("1 618", "0,4 %", "12,34 MAD") and dates ("9 déc. 2026").

## Files to pull
Dates: GSC `start_date=YYYYMMDD&end_date=YYYYMMDD`; GA4 `_u.date00=YYYYMMDD&_u.date01=YYYYMMDD` inside `params=`; AdSense `?d=YYYYMMDD-YYYYMMDD`.

| File | Where |
|---|---|
| gsc_16m_dates.tsv | GSC Performance, `breakdown=date`, last 16 months, `metrics=CLICKS%2CIMPRESSIONS%2CCTR%2CPOSITION` |
| gsc_win_pages / queries / countries / devices.tsv | GSC for the window, `breakdown=page`, `query`, `country`, `device` |
| gsc_p1_pages / queries.tsv | Same, for P1 |
| gsc_last3_pages / queries / countries.tsv | Same, for P2 |
| qp00.tsv ... qpNN.tsv + qp_map.json | GSC queries filtered by page (`page=!<urlencoded url>`) for the top P2 pages by impressions. qp_map.json maps `qp00` to the page URL |
| ga4_win_pages_1.tsv, ga4_win_pages_2.tsv | GA4 `reports/explorer?...&r=all-pages-and-screens` (250 rows, then `startRow=250`) |
| ga4_win_channels.tsv, ga4_m_YYYY-MM_channels.tsv | `r=lifecycle-traffic-acquisition-v2`: the window, then each month |
| ga4_win_countries.tsv | `r=user-demographics-detail` |
| ga4_win_devices / os / screens.tsv | `r=user-technology-detail` with `seldim=["deviceCategory"]`, `["operatingSystemWithVersion"]`, `["screenResolution"]` |
| ads_win_daily / month / country / platform / adformat / adunits / pages.tsv | AdSense Reports for the window; dimension chip (Date ▾) set to day, month, country, platform, ad format, ad unit, page URL |
| ads_win_format_platform.tsv | AdSense Reports, ad format, then "Ajouter une dimension" > Plate-forme (URL `ag=adpresentation%2Cplatform`) |
| ads_win_adunit_platform.csv | `ag=adunit%2Cplatform` for the window (CSV download, `;` separated) |
| ads_<MMDD>_<MMDD>_platform.csv | `ag=platform` from the later of 2026-11-20 (start of the be4-below-menu unit) and the window start, to the window end. Gives the page views that the unit fill rate is measured against |
| ads_win_multi.tsv | Sections `### <dimension>`, one AdSense table each: placement method, policy serving status, serving restriction, traffic source, targeting, browser, OS, week, page URL |
| adsense_settings_YYYY-MM-DD.md | Hand-written notes, read only: Ads > By site > edit (Auto ads panel: formats, in-page max per page, overlays, Multiplex, ad intents, optimisation), By ad unit, Global preferences, Privacy and messaging (EU, US states, ad-block recovery), Policy center, ads.txt status |

The AdSense page-URL report was empty on 2026-12-11 (GA4 is not linked to AdSense). If it fills after action 2, use it for revenue per page.

## AdSense settings: read, never change
- In Ads > By site > edit, read the panel and close it. **Never click "Appliquer au site".**
- Don't cycle the preview page by page: the owner rejected a long preview loop on 2026-12-11. Note the counts and move on.
- Never click an ad, ours or anyone's.
