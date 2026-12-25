"""Live title, meta description and H1 for the pages the SEO proposals touch (HTML only, no ads rendered).

Reads the page list from PROPOSALS in seo_quick_wins.py plus the top 20 pages of report/page_scorecard.csv,
fetches each page with a plain HTTP request (no JavaScript, so no ad or analytics request is made) and
writes data/live_titles_<YYYY-MM-DD>.json  {path: {status, title, meta, h1}} for seo_quick_wins.py.

Run (after analyze.py): RZADS_RUN=<run folder> python <skill>/scripts/live_titles.py
"""
import ast, datetime, html, json, os, re, sys
import pandas as pd
import requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BASE, OUT

SITE = 'https://www.be4tradingforex.com'
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'seo_quick_wins.py'), encoding='utf-8').read()
paths = re.findall(r"\(\d+, '(/[^']*)'", src)
sc = os.path.join(OUT, 'page_scorecard.csv')
if os.path.exists(sc):
    df = pd.read_csv(sc)
    col = [c for c in df.columns if c in ('page', 'path', 'url')][0]
    paths += [p for p in df[col].astype(str).head(20) if p.startswith('/')]
paths = list(dict.fromkeys(paths))

def grab(rx, s):
    m = re.search(rx, s, re.I | re.S)
    return html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else ''

out = {}
for p in paths:
    try:
        r = requests.get(SITE + p, timeout=30, headers={'User-Agent': 'Mozilla/5.0 (be4 owner audit; HTML only)'})
        t = r.text
        out[p] = {'status': r.status_code, 'title': grab(r'<title[^>]*>(.*?)</title>', t),
                  'meta': grab(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', t),
                  'h1': grab(r'<h1[^>]*>(.*?)</h1>', t)}
    except Exception as e:
        out[p] = {'status': None, 'error': str(e)}
os.makedirs(os.path.join(BASE, 'data'), exist_ok=True)
fn = os.path.join(BASE, 'data', f'live_titles_{datetime.date.today():%Y-%m-%d}.json')
json.dump(out, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'pages ->', fn)
