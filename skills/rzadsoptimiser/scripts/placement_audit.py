"""STEP 4b: ad placement and layout audit, with every ad and analytics request blocked.

No ad is requested or rendered, and no GA4/Jetpack hit is sent, so this run makes
no ad impression and no analytics visit. It measures what the reader sees around
the ads: the reserved box under the menu, where the title starts, page length in
screens, and where download buttons, the email locker, calculators and quizzes sit.

Auto ads positions themselves cannot be measured without loading ads; the AdSense
settings (max 8 in-page ads per page) give the upper bound used for ads per screen.

Output: report/placement/placement_audit.csv, placement_audit.json, *_phone_top.png
Run:    RZADS_RUN=<run folder> python <skill>/scripts/placement_audit.py
"""
import json, os
import pandas as pd
from playwright.sync_api import sync_playwright

OUT = os.path.join(os.path.abspath(os.environ.get('RZADS_RUN', os.getcwd())), 'report', 'placement')
os.makedirs(OUT, exist_ok=True)
SITE = 'https://www.be4tradingforex.com'
PAGES = {
    'home': '/',
    'course hub': '/free-forex-course/',
    'indicator list (top Google page)': '/list-interesting-metatrader-indicators-free-download/',
    'indicator download page': '/rsioma-indicator-mt5/',
    'MT5 indicators hub': '/free-mt5-indicators/',
    'backtest article': '/traders-dynamic-index-backtest/',
    'data guide': '/best-time-to-trade-forex/',
    'classic guide': '/bollinger-bands-forex-strategies-complete-guide/',
    'calculator tool': '/forex-profit-loss-calculator/',
    'quiz': '/forex-quiz/',
    'books hub': '/books/',
}
BLOCK = ('googlesyndication', 'doubleclick', 'adtrafficquality', 'googletagservices', 'google-analytics',
         'googletagmanager', 'fundingchoicesmessages', 'adservice.google', 'pixel.wp.com', 'stats.wp.com',
         'googleads', 'pagead')
VIEWPORTS = {'phone': dict(width=390, height=844, dsf=3, mobile=True),
             'desktop': dict(width=1366, height=768, dsf=1, mobile=False)}
# 'Be4Audit' in the user agent: be4-ux.php then prints no AdSense/GA4 tag at all (action 1, 2026-12-11)
UA = {'phone': 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36 Be4Audit',
      'desktop': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Be4Audit'}
MAX_INPAGE = 8   # AdSense > Auto ads > In-page > banners: max ads per page (read 2026-12-11)

JS = r"""() => {
 const vh = innerHeight, sy = scrollY;
 const box = e => { if (!e) return null; const r = e.getBoundingClientRect();
   return {top: Math.round(r.top + sy), h: Math.round(r.height), w: Math.round(r.width)}; };
 const top = document.querySelector('.be4-topad');
 const h1 = document.querySelector('h1');
 const content = document.querySelector('.entry-content') || document.querySelector('article') || document.body;
 const txt = el => (el.innerText || el.value || '').trim().toLowerCase();
 const dl = [...document.querySelectorAll('a,button')].filter(a => {
   const h = (a.getAttribute('href') || '').toLowerCase();
   return h.endsWith('.zip') || h.endsWith('.ex5') || h.endsWith('.ex4') || h.endsWith('.xlsx') || h.endsWith('.pdf') ||
          a.hasAttribute('download') || /^download\b|free download|\(free \.zip\)/.test(txt(a)); });
 const locker = [...document.querySelectorAll('[class*=optin],[class*=locker],[class*=subscribe-unlock],[id*=optin]')];
 const forms = [...content.querySelectorAll('input,select,textarea')].filter(i => i.type !== 'hidden' && i.offsetParent);
 const quiz = document.querySelectorAll('.be4-quiz, [class*=quiz] button, [class*=quiz] input').length;
 const paras = content.querySelectorAll('p').length;
 const words = (content.innerText || '').split(/\s+/).filter(Boolean).length;
 const css = [...document.querySelectorAll('style')].map(s => s.textContent).join(' ');
 return {
  vh, doc_h: Math.round(document.documentElement.scrollHeight),
  topad: box(top), topad_label: top ? (top.querySelector('.be4-topad-l') || {}).innerText || '' : '',
  h1_top: h1 ? Math.round(h1.getBoundingClientRect().top + sy) : null, h1: h1 ? h1.innerText.trim().slice(0, 80) : '',
  downloads: dl.map(a => ({text: txt(a).slice(0, 50), ...box(a)})).filter(d => d.h > 0),
  lockers: locker.map(box).filter(b => b && b.h > 0).length,
  form_fields: forms.length, form_first_top: forms.length ? box(forms[0]).top : null,
  quiz_controls: quiz, paragraphs: paras, words,
  hides_unfilled: css.includes('data-ad-status'),
 }; }"""


def run():
    rows, raw = [], {}
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        for dev, v in VIEWPORTS.items():
            ctx = b.new_context(viewport={'width': v['width'], 'height': v['height']}, device_scale_factor=v['dsf'],
                                is_mobile=v['mobile'], has_touch=v['mobile'],
                                user_agent=UA[dev])
            ctx.route('**/*', lambda r: r.abort() if any(k in r.request.url for k in BLOCK) else r.continue_())
            pg = ctx.new_page()
            for name, path in PAGES.items():
                pg.goto(SITE + path, wait_until='load', timeout=90000)
                pg.wait_for_timeout(2500)
                m = pg.evaluate(JS)
                raw[f'{dev}|{path}'] = m
                vh = m['vh']; screens = m['doc_h'] / vh
                dls = m['downloads']
                rows.append({
                    'device': dev, 'page_type': name, 'path': path, 'words': m['words'], 'paragraphs': m['paragraphs'],
                    'screens': round(screens, 1),
                    'max_inpage_ads_per_screen': round(min(MAX_INPAGE, max(screens - 1, 0)) / screens, 2) if screens else None,
                    'topad_box_h': m['topad']['h'] if m['topad'] else None,
                    'topad_top': m['topad']['top'] if m['topad'] else None,
                    'h1_top': m['h1_top'], 'h1_in_first_screen': (m['h1_top'] or 9e9) < vh,
                    'title_share_of_first_screen_used_by_header_and_ad_pct': round(100 * (m['h1_top'] or 0) / vh),
                    'download_links': len(dls),
                    'first_download_screen': round(dls[0]['top'] / vh, 1) if dls else None,
                    'lockers': m['lockers'], 'form_fields': m['form_fields'],
                    'first_form_screen': round(m['form_first_top'] / vh, 1) if m['form_first_top'] else None,
                    'quiz_controls': m['quiz_controls'], 'hides_unfilled_css': m['hides_unfilled'],
                })
                if dev == 'phone':
                    pg.evaluate('window.scrollTo(0,0)')
                    pg.screenshot(path=os.path.join(OUT, f"{path.strip('/') or 'home'}_phone_top.png"))
            ctx.close()
        b.close()
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, 'placement_audit.csv'), index=False)
    json.dump(raw, open(os.path.join(OUT, 'placement_audit.json'), 'w', encoding='utf-8'), indent=1)
    print(df.to_string())


if __name__ == '__main__':
    run()
