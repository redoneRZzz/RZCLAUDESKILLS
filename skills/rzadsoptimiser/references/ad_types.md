# Google ad types vs the site, on phones and desktop

Use this table as the starting point for report section 1.5. Re-read the AdSense settings each run (`data/raw/adsense_settings_<date>.md`), then update the "On the site now" column and the decisions. The values below are an example.

| Google ad type | Phone | Desktop | On the site (2026-12-11) | Decision (action) | Why |
|---|---|---|---|---|---|
| In-page banners (Auto ads) | Yes | Yes | On, at most 8 per page, min distance 10 | Keep | Density is within limits |
| Anchor | Yes | Yes | On, bottom edge only | Keep (13) | Often a large share of phone revenue, and highly viewable |
| Vignette (full screen between pages) | Yes | Yes | On, at most once every 10 min | Keep (13); watch clicks (3) | High value. Its click rate is the one to watch; turn its "extra triggers" off first if clicks jump |
| Side rail | No | Yes | On | Keep | Takes no page space |
| Multiplex (native ad grid) | Yes | Yes | Off, never tested | 28-day test (15) | Ads inside the text are often scrolled past on phones |
| Ad intents (ad links inside the text) | Yes | Yes | Off | Leave off | Ad links inside trading advice cost reader trust (YMYL) |
| Manual display unit | Yes | Yes | 1 unit, be4-below-menu (slot <AD_SLOT_ID>) in `.be4-topad` | Keep; own link when no ad fills it (14) | Check how often the box stays empty |
| Manual in-feed, in-article and Multiplex units | Yes | Yes | Not used | Leave off | Auto ads already fill those spots |
| "Optimize ad sizes for mobile" setting | Yes | No | Off | Leave off | It would serve ads taller than the fixed 68 px phone box, which would cut them off |
| Offerwall | Yes | Yes | Not used | Leave off | It would lock the free lessons |
| AdSense for Search | Yes | Yes | Not used | Leave off | Too few readers to earn from it |
| European consent message (EEA, UK, CH) | Yes | Yes | Check | Create if missing (4) | Those readers get "limited ads" |
| US state privacy message | Yes | Yes | Check | Create if missing (5) | Needed for US readers |
| Ad-block recovery message | Yes | Yes | Active | Keep | |

## Site facts that shape placement
- `be4-ux.php` reserves `.be4-topad` under the menu: 68 px on phones (320x50 unit), 108 px on desktop, with an "Advertisement" label. Line ~38 hides unfilled units with `ins.adsbygoogle[data-ad-status="unfilled"]{display:none!important}`. The box keeps its height (so no CLS), but it shows empty.
- Measure title position, page length and download-button distances each run with `placement_audit.py` (ads blocked). Auto ads positions cannot be measured without loading ads. Only the owner's own phone screenshots show them (action 6).

## Policy checks for every proposal (flag anything risky)
- No click encouragement: no "support us" text and no arrows near ads.
- No ad disguised as content. No ad placed so a reader can mistake it for a download button, a menu or a lesson link.
- No excessive density. Keep the 8-per-page cap. Add no overlays, and don't make the vignette show more often.
- No incentivised or artificial traffic. Our own audit tools must never load live ads.
- YMYL finance content: keep real data and a clear author and editorial team on pages that carry ads.
- Never host or link copyrighted files.
