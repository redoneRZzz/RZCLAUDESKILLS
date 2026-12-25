"""Shared parsers for the raw tables pulled from GSC / GA4 / AdSense (French UI).

Raw files live in data/raw/ (tab-separated, copied from the report tables by
the browser; see scripts/README.md for how to pull them again).
"""
import os, re, json
import numpy as np
import pandas as pd

# Run folder (e.g. <PROJECT_DIR>/adsense_profit_2027-01-11): env RZADS_RUN, else the current folder.
BASE = os.path.abspath(os.environ.get('RZADS_RUN', os.getcwd()))
RAW = os.path.join(BASE, 'data', 'raw')
OUT = os.path.join(BASE, 'report')
CHARTS = os.path.join(OUT, 'charts')
os.makedirs(CHARTS, exist_ok=True)

# Window: <run>/window.json {"window":[start,end],"p1":[...],"p2":[...]}; default = first run (2026-12-11).
# Owner rule: never start before 2026-06-20 (when Claude started updating the site).
_w = os.path.join(BASE, 'window.json')
_cfg = json.load(open(_w, encoding='utf-8')) if os.path.exists(_w) else {}
WINDOW = tuple(_cfg.get('window', ('2026-06-20', '2026-12-09')))
P1 = tuple(_cfg.get('p1', ('2026-06-20', '2026-09-09')))
P2 = tuple(_cfg.get('p2', ('2026-09-10', '2026-12-09')))
_d = lambda a, b: (pd.Timestamp(b) - pd.Timestamp(a)).days + 1
DAYS = {'win': _d(*WINDOW), 'p1': _d(*P1), 'p2': _d(*P2)}

FR_MONTHS = {'janv': 1, 'févr': 2, 'fevr': 2, 'mars': 3, 'avr': 4, 'mai': 5, 'juin': 6, 'juil': 7,
             'août': 8, 'aout': 8, 'sept': 9, 'oct': 10, 'nov': 11, 'déc': 12, 'dec': 12}


def num(s):
    """'1 618' -> 1618 ; '0,4 %' -> 0.4 ; '12,34 MAD' -> 12.34 ; '829 (14,83 %)' -> 829 ; '—' -> NaN."""
    if s is None or (isinstance(s, float) and np.isnan(s)):
        return np.nan
    s = str(s).split(' | ')[0]
    s = re.sub(r'\s*\(.*\)$', '', s.strip())
    s = s.replace(' ', '').replace('\xa0', '').replace(' ', '')
    s = s.replace('MAD', '').replace('$', '').replace('%', '').replace(',', '.')
    if s in ('', '—', '-', '–') or s.startswith('<'):
        return np.nan
    try:
        return float(s)
    except ValueError:
        return np.nan


def dur(s):
    """'10 s' -> 10 ; '1 min 05 s' -> 65."""
    s = str(s).split(' | ')[0]
    m = re.findall(r'(\d+)\s*(h|min|s)', s)
    mult = {'h': 3600, 'min': 60, 's': 1}
    return float(sum(int(v) * mult[u] for v, u in m)) if m else np.nan


def fr_date(s):
    """'9 déc. 2026' or 'sam. 28 nov. 2026' -> Timestamp."""
    m = re.search(r'(\d{1,2})\s+([a-zéû]+)\.?\s+(\d{4})', str(s).lower())
    if not m:
        return pd.NaT
    d, mon, y = m.groups()
    mon = FR_MONTHS.get(mon.rstrip('.')[:5].rstrip('.'), FR_MONTHS.get(mon[:4]))
    return pd.Timestamp(int(y), mon, int(d)) if mon else pd.NaT


def norm_url(u):
    """Join key for GSC URLs, GA4 paths, live checks: '/path/' (lower case, no host/query/fragment)."""
    u = str(u).strip().split(' ')[0]
    u = re.sub(r'^https?://', '', u, flags=re.I)
    u = re.sub(r'^(www\.)?be4tradingforex\.com', '', u, flags=re.I)
    u = u.split('#')[0].split('?')[0]
    if not u.startswith('/'):
        u = '/' + u
    if not re.search(r'\.[a-z0-9]{2,5}$', u, re.I) and not u.endswith('/'):
        u += '/'
    return u.lower()


def read_raw(name):
    df = pd.read_csv(os.path.join(RAW, name), sep='\t', dtype=str, keep_default_na=False,
                     quoting=3, on_bad_lines='skip')
    df.columns = [str(c).replace('\xa0', ' ').replace('\u202f', ' ') for c in df.columns]
    return df


def gsc_table(name):
    """GSC export: key, clicks, impressions, ctr, position."""
    df = read_raw(name)
    df.columns = ['key', 'clicks', 'impr', 'ctr', 'pos'][:len(df.columns)]
    for c in ['clicks', 'impr', 'pos']:
        df[c] = df[c].map(num)
    df['key'] = df['key'].str.split(' Copier').str[0].str.strip()
    return df


def ga4_table(name):
    """GA4 explorer table: drops the selection/index columns and the Total row; returns (df, totals)."""
    df = read_raw(name)
    cols = [c.split(' | ')[0].strip() for c in df.columns]
    df.columns = cols
    df = df.drop(columns=[c for c in cols[:2]])
    dim = df.columns[0]
    tot = df[df[dim] == 'Total']
    df = df[df[dim] != 'Total'].copy()
    return df, (tot.iloc[0] if len(tot) else None)


def ads_table(name):
    """AdSense table: drops the icon column, splits off 'Tous' (total) and 'Moyenne' rows."""
    df = read_raw(name)
    if df.columns[0].strip() == '' or df.columns[0].startswith('Unnamed'):
        df = df.drop(columns=df.columns[0])
    dim = df.columns[0]
    tot = df[df[dim] == 'Tous']
    df = df[~df[dim].isin(['Tous', 'Moyenne'])].copy()
    return df, (tot.iloc[0] if len(tot) else None)


def ads_multi(name='ads_win_multi.tsv'):
    """The combined file: '### <dimension>' sections, each an AdSense table."""
    txt = open(os.path.join(RAW, name), encoding='utf-8').read()
    out = {}
    for block in txt.split('### ')[1:]:
        title, _, body = block.partition('\n')
        rows = [r.split('\t') for r in body.strip().split('\n') if r.strip()]
        if not rows:
            continue
        head = rows[0][1:] if rows[0] and rows[0][0] == '' else rows[0]
        head = [h.replace('\xa0', ' ').replace('\u202f', ' ') for h in head]
        n = len(head)
        data = [r[-n:] for r in rows[1:] if len(r) >= n]
        data = [r for r in data if r[0] not in ('Tous', 'Moyenne')]
        out[title.strip()] = pd.DataFrame(data, columns=head) if data else pd.DataFrame(columns=head)
    return out


def save_json(obj, name):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=lambda o: None if pd.isna(o) else str(o))
