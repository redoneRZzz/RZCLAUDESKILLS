"""SEO quick wins: hand-written title/meta proposals joined to the latest GSC evidence.

The proposals (PROPOSALS below) are written by hand and must be re-read each month;
the evidence columns are recomputed from report/tables/*.csv and data/live_titles_*.json.
Nothing here changes the site: titles/metas are applied only after the owner picks them.

Run: RZADS_RUN=<run folder> python <skill>/scripts/seo_quick_wins.py  (after analyze.py, live_titles.py)   ->  report/seo_quick_wins.csv
"""
import glob, json, os
import pandas as pd
from common import OUT, BASE

TAB = os.path.join(OUT, 'tables')
qp = pd.read_csv(os.path.join(TAB, 'gsc_p2_query_by_page.csv'))
q2 = pd.read_csv(os.path.join(TAB, 'striking_distance.csv'))
sc = pd.read_csv(os.path.join(OUT, 'page_scorecard.csv'))
live = json.load(open(sorted(glob.glob(os.path.join(BASE, 'data', 'live_titles_*.json')))[-1], encoding='utf-8'))

# priority, page, queries the change targets, proposed title, proposed meta, other action, effort, risk
PROPOSALS = [
    # Example only: replace it with your own proposals after reading report/tables/striking_distance.csv
    (1, '/best-time-to-trade-forex/', ['best time to trade forex'],
     'Best Time to Trade Forex: 8 AM-12 PM ET (Hourly Data)',
     '(keep)',
     'Put the answer in the title, then compare 28 days before and after.',
     'S', 'Low'),
]

own_ctr = {r['bucket']: r['ctr_pct'] for r in json.load(open(os.path.join(OUT, 'metrics.json'), encoding='utf-8'))['own_ctr_by_position']}  # P2, written by analyze.py
rows = []
for pri, path, queries, t_new, m_new, other, effort, risk in PROPOSALS:
    page = sc[sc.path == path]
    pq = qp[(qp.path == path) & (qp.key.isin(queries))]
    sq = q2[q2.key.isin(queries)]
    ev = []
    for q in queries:
        r = pq[pq.key == q]
        if len(r):
            ev.append(f"{q}: {int(r.impr.iloc[0])} impr, pos {r.pos.iloc[0]}")
        elif len(sq[sq.key == q]):
            r = sq[sq.key == q]
            ev.append(f"{q}: {int(r.impr.iloc[0])} impr, pos {r.pos.iloc[0]} (site-wide)")
    target_impr = sum(int(x.split(': ')[1].split(' impr')[0]) for x in ev) if ev else 0
    cur = live.get(path, {})
    rows.append({
        'priority': pri, 'page': path,
        'p2_page_clicks': int(page.clicks_p2.iloc[0]) if len(page) else None,
        'p2_page_impr': int(page.impr_p2.iloc[0]) if len(page) else None,
        'p2_page_pos': page.pos_p2.iloc[0] if len(page) else None,
        'target_queries_p2': '; '.join(ev) or '; '.join(queries),
        'current_title': cur.get('title', ''), 'proposed_title': t_new, 'proposed_title_len': len(t_new.replace('(keep) ', '')),
        'current_meta': cur.get('meta', ''), 'proposed_meta': m_new, 'proposed_meta_len': len(m_new.replace('(keep) ', '')) if m_new != '(keep)' else None,
        'other_action': other,
        'extra_clicks_per_91d_if_top10': round(target_impr * (own_ctr['4-10'] - own_ctr['11-20']) / 100, 1) if target_impr else None,
        'effort': effort, 'risk': risk,
    })
out = pd.DataFrame(rows)
out.to_csv(os.path.join(OUT, 'seo_quick_wins.csv'), index=False, encoding='utf-8-sig')
print(out[['priority', 'page', 'p2_page_impr', 'p2_page_pos', 'proposed_title_len', 'proposed_meta_len', 'extra_clicks_per_91d_if_top10']].to_string())
