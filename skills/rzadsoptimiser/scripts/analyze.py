"""STEPS 2-3: traffic (GSC + GA4) and AdSense analysis, charts and CSV deliverables.

Window, P1 and P2 come from <run>/window.json (see common.py); never start before 2026-06-20.
P2 = the last ~91 days, P1 = the rest of the window; compare per day.

Run: RZADS_RUN=<run folder> python <skill>/scripts/analyze.py   (after the raw tables are in data/raw/, see references/data_pull.md)
Writes: report/metrics.json, report/page_scorecard.csv, report/seo_candidates.json, report/tables/*.csv, report/charts/*.png
"""
import glob, json, os, re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import *

TAB = os.path.join(OUT, 'tables'); os.makedirs(TAB, exist_ok=True)
M = {'window': WINDOW, 'p1': P1, 'p2': P2, 'days': DAYS}

# ---------- chart style (dataviz reference palette, light mode) ----------
BLUE, ORANGE, AQUA, GRAY, INK, INK2 = '#257de0', '#f47230', '#00b894', '#c9c9c9', '#191919', '#666666'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': '#d9d9d9', 'axes.labelcolor': INK2, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': '#eeeeee', 'grid.linewidth': 0.8, 'axes.axisbelow': True,
                     'axes.titlesize': 10, 'axes.titleweight': 'bold', 'axes.titlecolor': INK, 'figure.dpi': 150})


def savefig(fig, name, note=None):
    if note:
        fig.text(0.01, 0.005, note, fontsize=7, color=INK2, ha='left', va='bottom')
    fig.tight_layout(rect=(0, 0.03 if note else 0, 1, 1))
    fig.savefig(os.path.join(CHARTS, name), facecolor='white')
    plt.close(fig)


def mad(x):
    return None if pd.isna(x) else round(float(x), 2)


# =====================================================================
# 1. GSC
# =====================================================================
d = gsc_table('gsc_16m_dates.tsv'); d['date'] = d.key.map(fr_date)
d = d[(d.date >= WINDOW[0]) & (d.date <= WINDOW[1])].copy()
d['month'] = d.date.dt.to_period('M').astype(str)
d['wpos'] = d.impr * d.pos
gm = d.groupby('month').agg(days=('date', 'count'), clicks=('clicks', 'sum'), impr=('impr', 'sum'), wpos=('wpos', 'sum'))
gm['avg_position'] = (gm.wpos / gm.impr).round(1); gm = gm.drop(columns='wpos')
gm['ctr_pct'] = (gm.clicks / gm.impr * 100).round(2)
gm['clicks_per_day'] = (gm.clicks / gm.days).round(2); gm['impr_per_day'] = (gm.impr / gm.days).round(0)
gm.to_csv(os.path.join(TAB, 'gsc_monthly.csv'))


def per(df, a, b):
    x = df[(df.date >= a) & (df.date <= b)]
    return {'clicks': int(x.clicks.sum()), 'impr': int(x.impr.sum()), 'days': int(len(x)),
            'clicks_per_day': round(x.clicks.sum() / len(x), 2), 'impr_per_day': round(x.impr.sum() / len(x), 1),
            'ctr_pct': round(x.clicks.sum() / x.impr.sum() * 100, 2), 'avg_position': round((x.impr * x.pos).sum() / x.impr.sum(), 1)}


M['gsc'] = {'window': per(d, *WINDOW), 'p1': per(d, *P1), 'p2': per(d, *P2)}
M['gsc']['monthly'] = gm.reset_index().to_dict('records')

dev = gsc_table('gsc_win_devices.tsv'); M['gsc']['devices'] = dev[['key', 'clicks', 'impr', 'pos']].to_dict('records')
gc = gsc_table('gsc_win_countries.tsv').sort_values('clicks', ascending=False)
M['gsc']['countries_top'] = gc.head(12)[['key', 'clicks', 'impr', 'pos']].to_dict('records')

# pages / queries per period
pw = gsc_table('gsc_win_pages.tsv'); pw['path'] = pw.key.map(norm_url)
p1 = gsc_table('gsc_p1_pages.tsv'); p1['path'] = p1.key.map(norm_url)
p2 = gsc_table('gsc_last3_pages.tsv'); p2['path'] = p2.key.map(norm_url)


def by_path(df):
    # several GSC URLs (e.g. #anchors, ?params) can normalise to one path: sum them
    df = df.assign(wp=df.impr * df.pos).groupby('path', as_index=False).agg(clicks=('clicks', 'sum'), impr=('impr', 'sum'), wp=('wp', 'sum'))
    df['pos'] = (df.wp / df.impr).round(1)
    return df.drop(columns='wp')


pw, p1, p2 = by_path(pw), by_path(p1), by_path(p2)
qw = gsc_table('gsc_win_queries.tsv')
q1 = gsc_table('gsc_p1_queries.tsv')
q2 = gsc_table('gsc_last3_queries.tsv')
M['gsc']['top_queries_clicks'] = qw.sort_values(['clicks', 'impr'], ascending=False).head(15)[['key', 'clicks', 'impr', 'pos']].to_dict('records')
M['gsc']['top_queries_impr'] = qw.sort_values('impr', ascending=False).head(15)[['key', 'clicks', 'impr', 'pos']].to_dict('records')
M['gsc']['top_pages_clicks'] = pw.sort_values(['clicks', 'impr'], ascending=False).head(15)[['path', 'clicks', 'impr', 'pos']].to_dict('records')
M['gsc']['queries_with_clicks'] = int((qw.clicks > 0).sum())
M['gsc']['query_rows'] = int(len(qw))
M['gsc']['clicks_in_query_table'] = int(qw.clicks.sum())

# query x page (drill-downs of the top 29 pages by P2 impressions)
qpmap = json.load(open(os.path.join(RAW, 'qp_map.json')))
qp = []
for k, url in qpmap.items():
    f = os.path.join(RAW, k + '.tsv')
    if not os.path.exists(f):
        continue
    t = gsc_table(k + '.tsv'); t['path'] = norm_url(url); qp.append(t)
qp = pd.concat(qp, ignore_index=True)
qp.to_csv(os.path.join(TAB, 'gsc_p2_query_by_page.csv'), index=False)

# --- striking distance (P2 queries at position 5-20, by impressions) + next tier 21-30
# target page = the drill-down page with the most impressions for the query, kept only when that page
# holds >= 50% of the query's site-wide P2 impressions (otherwise another page ranks for it)
qtot = q2.groupby('key').impr.sum()
best = qp.sort_values('impr', ascending=False).drop_duplicates('key').set_index('key')
best['share'] = best.impr / best.index.map(qtot)
target = best[best.share >= 0.5]['path']
sd = q2[(q2.pos >= 5) & (q2.pos <= 20)].sort_values('impr', ascending=False).copy(); sd['tier'] = 'pos 5-20'
if len(sd) < 30:
    nxt = q2[(q2.pos > 20) & (q2.pos <= 30)].sort_values('impr', ascending=False).head(30 - len(sd)).copy(); nxt['tier'] = 'pos 21-30 (next tier)'
    sd = pd.concat([sd, nxt])
sd = sd.head(30)
sd['target_page'] = sd.key.map(target).fillna('(another page: check the query in GSC > Pages)')
M['striking_distance_count_5_20'] = int(((q2.pos >= 5) & (q2.pos <= 20)).sum())
sd[['tier', 'key', 'clicks', 'impr', 'pos', 'target_page']].to_csv(os.path.join(TAB, 'striking_distance.csv'), index=False)

# --- expected CTR by position bucket: the site's own P2 query data (no outside benchmark)
bins = [0, 3, 10, 20, 50, 1000]; labels = ['1-3', '4-10', '11-20', '21-50', '51+']
q2['bucket'] = pd.cut(q2.pos, bins=bins, labels=labels)
exp = q2.groupby('bucket', observed=False).agg(clicks=('clicks', 'sum'), impr=('impr', 'sum'))
exp['ctr_pct'] = (exp.clicks / exp.impr * 100).round(2)
M['own_ctr_by_position'] = exp.reset_index().to_dict('records')
p2['bucket'] = pd.cut(p2.pos, bins=bins, labels=labels)
p2['ctr_pct'] = p2.clicks / p2.impr * 100
p2['expected_ctr_pct'] = p2.bucket.map(exp.ctr_pct).astype(float)
low = p2[(p2.impr >= 150) & (p2.pos <= 50) & (p2.ctr_pct < 0.5 * p2.expected_ctr_pct) &
         ~p2.path.str.contains(r'\.(?:pdf|zip)$')].sort_values('impr', ascending=False)
low[['path', 'clicks', 'impr', 'pos', 'ctr_pct', 'expected_ctr_pct']].to_csv(os.path.join(TAB, 'low_ctr_pages.csv'), index=False)

# --- decay: per-day impressions P1 -> P2 (pages that had >= 1 impression a day in P1)
dec = p1[['path', 'clicks', 'impr', 'pos']].merge(p2[['path', 'clicks', 'impr', 'pos']], on='path', how='left', suffixes=('_p1', '_p2')).fillna({'clicks_p2': 0, 'impr_p2': 0})
dec['impr_day_p1'] = dec.impr_p1 / DAYS['p1']; dec['impr_day_p2'] = dec.impr_p2 / DAYS['p2']
dec['clicks_day_p1'] = dec.clicks_p1 / DAYS['p1']; dec['clicks_day_p2'] = dec.clicks_p2 / DAYS['p2']
dec['impr_change_pct'] = ((dec.impr_day_p2 / dec.impr_day_p1 - 1) * 100).round(0)
decay = dec[(dec.impr_day_p1 >= 1) & ((dec.impr_change_pct <= -30) | (dec.clicks_p1 >= 3) & (dec.clicks_day_p2 < dec.clicks_day_p1))].sort_values('impr_change_pct')
decay.to_csv(os.path.join(TAB, 'decay_pages.csv'), index=False)
M['decay_count'] = int(len(decay))
growth = dec[dec.impr_day_p1 >= 1].sort_values('impr_change_pct', ascending=False).head(10)
M['pages_growing'] = growth[['path', 'impr_p1', 'impr_p2', 'impr_change_pct']].to_dict('records')
new_pages = p2[~p2.path.isin(p1.path)]
M['p2_new_pages'] = {'count': int(len(new_pages)), 'impr': int(new_pages.impr.sum()), 'clicks': int(new_pages.clicks.sum()),
                     'share_of_p2_impr_pct': round(new_pages.impr.sum() / p2.impr.sum() * 100, 1)}

# --- cannibalization: query on >= 2 pages, each >= 10% of that query's drill-down impressions
g = qp.groupby('key')
can = []
for qkey, grp in g:
    if len(grp) < 2:
        continue
    tot = grp.impr.sum()
    big = grp[grp.impr >= 0.10 * tot]
    if len(big) >= 2 and tot >= 30:
        can.append({'query': qkey, 'impr_total': int(tot), 'pages': '; '.join(f"{r.path} ({int(r.impr)} impr, pos {r.pos})" for r in big.sort_values('impr', ascending=False).itertuples())})
can = pd.DataFrame(can).sort_values('impr_total', ascending=False) if can else pd.DataFrame(columns=['query', 'impr_total', 'pages'])
can.to_csv(os.path.join(TAB, 'cannibalization.csv'), index=False)
M['cannibalization_count'] = int(len(can))

# =====================================================================
# 2. GA4
# =====================================================================
months = []
for f in sorted(glob.glob(os.path.join(RAW, 'ga4_m_*_channels.tsv'))):
    mth = re.search(r'ga4_m_(\d{4}-\d{2})', f).group(1)
    t, tot = ga4_table(os.path.basename(f))
    t = t.rename(columns={t.columns[0]: 'channel'})
    for r in t.itertuples(index=False):
        months.append({'month': mth, 'channel': r[0], 'sessions': num(r[1]), 'engaged': num(r[2])})
gch = pd.DataFrame(months)
gmon = gch.pivot_table(index='month', columns='channel', values='sessions', aggfunc='sum').fillna(0)
geng = gch.groupby('month')[['sessions', 'engaged']].sum()
geng['engagement_rate_pct'] = (geng.engaged / geng.sessions * 100).round(1)
gmon.to_csv(os.path.join(TAB, 'ga4_monthly_sessions_by_channel.csv'))
geng.to_csv(os.path.join(TAB, 'ga4_monthly_engaged.csv'))
M['ga4_monthly'] = geng.reset_index().to_dict('records')
M['ga4_monthly_by_channel'] = gmon.reset_index().to_dict('records')

ch, tot = ga4_table('ga4_win_channels.tsv')
ch = ch.rename(columns={ch.columns[0]: 'channel'})
chs = pd.DataFrame({'channel': ch.channel, 'sessions': ch.iloc[:, 1].map(num), 'engaged': ch.iloc[:, 2].map(num),
                    'engagement_rate_pct': ch.iloc[:, 3].map(num), 'avg_engagement_s': ch.iloc[:, 4].map(dur)})
chs.to_csv(os.path.join(TAB, 'ga4_channels_window.csv'), index=False)
M['ga4_channels'] = chs.to_dict('records')
M['ga4_totals'] = {'sessions': num(tot.iloc[1]), 'engaged_sessions': num(tot.iloc[2]), 'engagement_rate_pct': num(tot.iloc[3]),
                   'avg_engagement_s': dur(tot.iloc[4])}

pg = pd.concat([ga4_table('ga4_win_pages_1.tsv')[0], ga4_table('ga4_win_pages_2.tsv')[0]])
_, ptot = ga4_table('ga4_win_pages_1.tsv')
pg = pd.DataFrame({'path': pg.iloc[:, 0].map(norm_url), 'ga4_views': pg.iloc[:, 1].map(num), 'ga4_users': pg.iloc[:, 2].map(num),
                   'ga4_avg_engagement_s': pg.iloc[:, 4].map(dur)})
pg = pg.groupby('path', as_index=False).agg(ga4_views=('ga4_views', 'sum'), ga4_users=('ga4_users', 'sum'), ga4_avg_engagement_s=('ga4_avg_engagement_s', 'max'))
M['ga4_views_total'] = num(ptot.iloc[1]); M['ga4_users_total'] = num(ptot.iloc[2])
top30 = pg.sort_values('ga4_views', ascending=False).head(30)
top30.to_csv(os.path.join(TAB, 'ga4_top30_pages.csv'), index=False)
M['ga4_top30_pages'] = top30.to_dict('records')

cty, _ = ga4_table('ga4_win_countries.tsv')
cty = pd.DataFrame({'country': cty.iloc[:, 0], 'users': cty.iloc[:, 1].map(num), 'engaged_sessions': cty.iloc[:, 3].map(num),
                    'engagement_rate_pct': cty.iloc[:, 4].map(num), 'avg_engagement_s': cty.iloc[:, 6].map(dur)})
cty.to_csv(os.path.join(TAB, 'ga4_countries.csv'), index=False)
M['ga4_countries_top'] = cty.head(15).to_dict('records')
M['ga4_countries_by_engaged'] = cty.sort_values('engaged_sessions', ascending=False).head(12).to_dict('records')

dv, _ = ga4_table('ga4_win_devices.tsv')
dv = pd.DataFrame({'device': dv.iloc[:, 0], 'users': dv.iloc[:, 1].map(num), 'engaged_sessions': dv.iloc[:, 3].map(num),
                   'engagement_rate_pct': dv.iloc[:, 4].map(num), 'avg_engagement_s': dv.iloc[:, 6].map(dur)})
M['ga4_devices'] = dv.to_dict('records')

sc, _ = ga4_table('ga4_win_screens.tsv')
sc = pd.DataFrame({'resolution': sc.iloc[:, 0], 'users': sc.iloc[:, 1].map(num), 'engaged_sessions': sc.iloc[:, 3].map(num),
                   'engagement_rate_pct': sc.iloc[:, 4].map(num)})
M['ga4_screens_top'] = sc.head(10).to_dict('records')
osd, _ = ga4_table('ga4_win_os.tsv')
M['ga4_os_top'] = pd.DataFrame({'os': osd.iloc[:, 0], 'users': osd.iloc[:, 1].map(num), 'engaged_sessions': osd.iloc[:, 3].map(num)}).head(8).to_dict('records')

# automated-traffic signals (facts only, no modelled share)
zero_eng_res = sc[(sc.users >= 100) & (sc.engagement_rate_pct < 1)]
M['bot_signals'] = {
    'users_on_zero_engagement_resolutions': int(zero_eng_res.users.sum()),
    'zero_engagement_resolutions': zero_eng_res[['resolution', 'users', 'engaged_sessions']].to_dict('records'),
    'share_of_users_pct': round(zero_eng_res.users.sum() / M['ga4_users_total'] * 100, 1),
    'singapore': cty[cty.country == 'Singapore'].to_dict('records'),
    'china': cty[cty.country == 'China'].to_dict('records'),
    'new_users_equal_users': True,
}

# =====================================================================
# 3. AdSense
# =====================================================================
def ads_frame(df, dim):
    out = pd.DataFrame({dim: df.iloc[:, 0]})
    for c in df.columns[1:]:
        out[c] = df[c].map(num)
    return out.rename(columns={'Revenus estimés': 'revenue', 'Pages vues': 'page_views', 'RPM pages': 'page_rpm',
                               'Impressions': 'impressions', 'RPM impressions': 'impr_rpm',
                               'Visibles avec Active View': 'viewable_pct', 'Clics': 'clicks'})


am, atot = ads_table('ads_win_month.tsv'); am = ads_frame(am, 'month')
at = {k: num(v) for k, v in atot.items() if k != atot.index[0]}
A = {'revenue': at['Revenus estimés'], 'page_views': at['Pages vues'], 'page_rpm': at['RPM pages'], 'impressions': at['Impressions'],
     'impr_rpm': at['RPM impressions'], 'viewable_pct': at['Visibles avec Active View'], 'clicks': at['Clics']}
A['page_ctr_pct'] = round(A['clicks'] / A['page_views'] * 100, 2)
A['impr_ctr_pct'] = round(A['clicks'] / A['impressions'] * 100, 2)
A['cpc'] = round(A['revenue'] / A['clicks'], 2)
A['ads_per_page_view'] = round(A['impressions'] / A['page_views'], 2)
M['adsense_window'] = A
am['page_ctr_pct'] = (am.clicks / am.page_views * 100).round(2)
am['cpc'] = (am.revenue / am.clicks.replace(0, np.nan)).round(2)
am.to_csv(os.path.join(TAB, 'adsense_monthly.csv'), index=False)
M['adsense_monthly'] = am.to_dict('records')

ad, _ = ads_table('ads_win_daily.tsv'); ad = ads_frame(ad, 'day'); ad['date'] = ad.day.map(fr_date)
ad = ad.sort_values('date')
ad.to_csv(os.path.join(TAB, 'adsense_daily.csv'), index=False)


def aper(a, b):
    x = ad[(ad.date >= a) & (ad.date <= b)]
    n = (pd.Timestamp(b) - pd.Timestamp(a)).days + 1
    return {'revenue': round(x.revenue.sum(), 2), 'revenue_per_day': round(x.revenue.sum() / n, 3), 'page_views': int(x.page_views.sum()),
            'impressions': int(x.impressions.sum()), 'clicks': int(x.clicks.sum()),
            'page_rpm': round(x.revenue.sum() / x.page_views.sum() * 1000, 2) if x.page_views.sum() else None, 'days': n}


M['adsense_p1'] = aper(*P1); M['adsense_p2'] = aper(*P2)
last28 = (pd.Timestamp(WINDOW[1]) - pd.Timedelta(days=27)).strftime('%Y-%m-%d')
M['adsense_last28'] = aper(last28, WINDOW[1])
# low-value spikes: page views >= 3x the trailing 7-day median AND page RPM below half the window page RPM
ad['pv_med7'] = ad.set_index('date').page_views.shift(1).rolling('7D', min_periods=3).median().values
spikes = ad[(ad.page_views >= 3 * ad.pv_med7) & (ad.page_rpm.fillna(0) < 0.5 * A['page_rpm'])].sort_values('page_views', ascending=False)
med = ad.page_views.median()
M['adsense_spike_days'] = {'median_daily_page_views': med, 'rule': 'page views >= 3x the trailing 7-day median and page RPM < half the window page RPM',
                           'days': spikes[['date', 'page_views', 'impressions', 'revenue', 'page_rpm']].assign(date=spikes.date.dt.strftime('%Y-%m-%d')).to_dict('records'),
                           'spike_page_views': int(spikes.page_views.sum()), 'spike_revenue': round(spikes.revenue.sum(), 2),
                           'spike_page_rpm': round(spikes.revenue.sum() / spikes.page_views.sum() * 1000, 2) if len(spikes) else None,
                           'other_page_rpm': round((ad.revenue.sum() - spikes.revenue.sum()) / (ad.page_views.sum() - spikes.page_views.sum()) * 1000, 2)}

ac, _ = ads_table('ads_win_country.tsv'); ac = ads_frame(ac, 'country')
EN = {'États-Unis': 'United States', 'Royaume-Uni': 'United Kingdom', 'Maroc': 'Morocco', 'Chine': 'China', 'Australie': 'Australia',
      'Singapour': 'Singapore', 'Inde': 'India', 'Allemagne': 'Germany', 'Pays-Bas': 'Netherlands', 'Afrique du Sud': 'South Africa',
      'Brésil': 'Brazil', 'Égypte': 'Egypt', 'Algérie': 'Algeria', 'Tunisie': 'Tunisia', 'Ouganda': 'Uganda', 'Tanzanie': 'Tanzania',
      'Cameroun': 'Cameroon', 'Philippines': 'Philippines', 'Indonésie': 'Indonesia', 'Malaisie': 'Malaysia', 'Pakistan': 'Pakistan',
      'Bangladesh': 'Bangladesh', 'Émirats arabes unis': 'United Arab Emirates', 'Arabie saoudite': 'Saudi Arabia', 'Espagne': 'Spain',
      'Italie': 'Italy', 'Irlande': 'Ireland', 'Suède': 'Sweden', 'Suisse': 'Switzerland', 'Japon': 'Japan', 'Russie': 'Russia',
      'Mexique': 'Mexico', 'Colombie': 'Colombia', 'Nouvelle-Zélande': 'New Zealand', 'Zambie': 'Zambia', 'Éthiopie': 'Ethiopia',
      'Hong Kong': 'Hong Kong', 'Viêt Nam': 'Vietnam', 'Turquie': 'Turkey', 'Pologne': 'Poland', 'Belgique': 'Belgium'}
ac['country_fr'] = ac.country; ac['country'] = ac.country.map(lambda c: EN.get(c, c))
ac['share_revenue_pct'] = (ac.revenue / A['revenue'] * 100).round(1)
ac['share_page_views_pct'] = (ac.page_views / A['page_views'] * 100).round(1)
ac.to_csv(os.path.join(TAB, 'adsense_countries.csv'), index=False)
M['adsense_countries_top'] = ac.sort_values('revenue', ascending=False).head(15).to_dict('records')
M['adsense_countries_by_page_views'] = ac.sort_values('page_views', ascending=False).head(8).to_dict('records')
TIER1 = ['United States', 'United Kingdom', 'Canada', 'Australia', 'Allemagne', 'Irlande', 'Nouvelle-Zélande', 'Pays-Bas', 'Suisse', 'Norvège', 'Suède', 'Danemark', 'Singapour']
t1 = ac[ac.country.isin(TIER1[:4])]
M['adsense_us_uk_ca_au'] = {'revenue': round(t1.revenue.sum(), 2), 'page_views': int(t1.page_views.sum()),
                            'share_revenue_pct': round(t1.revenue.sum() / A['revenue'] * 100, 1),
                            'share_page_views_pct': round(t1.page_views.sum() / A['page_views'] * 100, 1),
                            'page_rpm': round(t1.revenue.sum() / t1.page_views.sum() * 1000, 2)}

apf, _ = ads_table('ads_win_platform.tsv'); apf = ads_frame(apf, 'platform')
apf['platform'] = apf.platform.replace({'Ordinateurs': 'Desktops', 'Tablettes': 'Tablets', 'Téléviseurs connectés': 'Connected TV'})
apf['share_revenue_pct'] = (apf.revenue / A['revenue'] * 100).round(1); apf['share_page_views_pct'] = (apf.page_views / A['page_views'] * 100).round(1)
M['adsense_platform'] = apf.to_dict('records')

afm, _ = ads_table('ads_win_adformat.tsv'); afm = ads_frame(afm, 'format')
afm['share_revenue_pct'] = (afm.revenue / A['revenue'] * 100).round(1); afm['impr_ctr_pct'] = (afm.clicks / afm.impressions * 100).round(2)
M['adsense_formats'] = afm.to_dict('records')
afm.to_csv(os.path.join(TAB, 'adsense_formats.csv'), index=False)
aun, _ = ads_table('ads_win_adunits.tsv'); M['adsense_manual_units'] = ads_frame(aun, 'unit').to_dict('records')
multi = ads_multi()
for k, v in multi.items():
    if len(v):
        M['adsense_' + re.sub(r'\W+', '_', k.lower()).strip('_')] = ads_frame(v, 'key').to_dict('records')
M['adsense_page_url_rows'] = int(len(multi.get('URL de la page', [])))

# =====================================================================
# 4. Page scorecard (GSC + GA4; per-page AdSense revenue is NOT available)
# =====================================================================
sc_ = pw[['path', 'clicks', 'impr', 'pos']].rename(columns={'clicks': 'gsc_clicks', 'impr': 'gsc_impr', 'pos': 'gsc_pos'})
sc_ = sc_.merge(dec[['path', 'clicks_p1', 'impr_p1']], on='path', how='outer') \
         .merge(p2[['path', 'clicks', 'impr', 'pos']].rename(columns={'clicks': 'clicks_p2', 'impr': 'impr_p2', 'pos': 'pos_p2'}), on='path', how='outer') \
         .merge(pg, on='path', how='outer')
site_rpm = A['page_rpm']
sc_['adsense_revenue_mad'] = np.nan  # not available: AdSense page-URL report empty, GA4 not linked to AdSense
sc_['est_revenue_mad_at_site_rpm'] = (sc_.ga4_views * site_rpm / 1000).round(2)
sc_['impr_change_pct_per_day'] = ((sc_.impr_p2 / DAYS['p2']) / (sc_.impr_p1 / DAYS['p1']) - 1).mul(100).round(0)


def segment(r):
    if r.path.endswith(('.pdf', '.zip')):
        return 'file URL'
    if r.gsc_impr >= 300 and r.gsc_pos > 20:
        return 'search demand, weak ranking (SEO push)'
    if r.gsc_impr >= 150 and r.gsc_pos <= 20:
        return 'striking distance page'
    if r.ga4_views >= 30 and (r.ga4_avg_engagement_s or 0) < 5:
        return 'views but ~0 s engagement (likely automated or bounce)'
    if r.ga4_views >= 30 and (r.ga4_avg_engagement_s or 0) >= 30:
        return 'engaged readers (good for ads)'
    return ''


sc_ = sc_.fillna({'gsc_clicks': 0, 'gsc_impr': 0, 'clicks_p1': 0, 'impr_p1': 0, 'clicks_p2': 0, 'impr_p2': 0, 'ga4_views': 0, 'ga4_users': 0})
sc_['segment'] = sc_.apply(segment, axis=1)
sc_ = sc_.sort_values(['gsc_impr', 'ga4_views'], ascending=False)
cols = ['path', 'segment', 'gsc_clicks', 'gsc_impr', 'gsc_pos', 'clicks_p1', 'impr_p1', 'clicks_p2', 'impr_p2', 'pos_p2', 'impr_change_pct_per_day',
        'ga4_views', 'ga4_users', 'ga4_avg_engagement_s', 'adsense_revenue_mad', 'est_revenue_mad_at_site_rpm']
sc_[cols].to_csv(os.path.join(OUT, 'page_scorecard.csv'), index=False, encoding='utf-8-sig')
M['scorecard_rows'] = int(len(sc_))
M['scorecard_segments'] = sc_.segment.value_counts().to_dict()
M['engaged_pages'] = sc_[sc_.segment.str.startswith('engaged')][['path', 'ga4_views', 'ga4_avg_engagement_s', 'gsc_clicks']].head(12).to_dict('records')
M['zero_engagement_pages'] = sc_[sc_.segment.str.startswith('views but')][['path', 'ga4_views', 'ga4_avg_engagement_s']].sort_values('ga4_views', ascending=False).head(10).to_dict('records')

# SEO candidates for the hand-written title/meta proposals (scripts/seo_quick_wins.py)
json.dump({'striking_distance': sd[['tier', 'key', 'clicks', 'impr', 'pos', 'target_page']].to_dict('records'),
           'low_ctr_pages': low[['path', 'clicks', 'impr', 'pos', 'ctr_pct', 'expected_ctr_pct']].head(25).to_dict('records'),
           'decay': decay[['path', 'clicks_p1', 'impr_p1', 'clicks_p2', 'impr_p2', 'impr_change_pct']].head(20).to_dict('records'),
           'cannibalization': can.head(20).to_dict('records')},
          open(os.path.join(OUT, 'seo_candidates.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)

# =====================================================================
# 5. Exchange rate (for an indicative USD column only)
# =====================================================================
try:
    import requests
    fx = requests.get('https://open.er-api.com/v6/latest/MAD', timeout=20).json()
    M['fx'] = {'usd_per_mad': fx['rates']['USD'], 'source': 'open.er-api.com', 'as_of': fx.get('time_last_update_utc')}
except Exception as e:
    M['fx'] = {'usd_per_mad': None, 'error': str(e)}

# =====================================================================
# 6. Charts
# =====================================================================
mlab = [m[5:] + ('*' if m in (WINDOW[0][:7], WINDOW[1][:7]) else '') for m in gm.index]
x = np.arange(len(gm))
fig, axs = plt.subplots(1, 3, figsize=(11, 3.2))
axs[0].bar(x, gm.impr_per_day, color=BLUE, width=0.6); axs[0].set_title('Google impressions per day'); axs[0].set_xticks(x, mlab)
axs[1].bar(x, gm.clicks_per_day, color=BLUE, width=0.6); axs[1].set_title('Google clicks per day'); axs[1].set_xticks(x, mlab)
gg = geng.reindex([m for m in gm.index])
days_m = gm.days.values
axs[2].bar(x - 0.18, gg.sessions / days_m, width=0.36, color=GRAY, label='All GA4 sessions')
axs[2].bar(x + 0.18, gg.engaged / days_m, width=0.36, color=ORANGE, label='Engaged sessions')
axs[2].set_title('GA4 sessions per day'); axs[2].set_xticks(x, mlab); axs[2].legend(frameon=False, fontsize=8)
for a, col in zip(axs[:2], ['impr_per_day', 'clicks_per_day']):
    for i, v in enumerate(gm[col]):
        a.text(i, v, f'{v:g}', ha='center', va='bottom', fontsize=7, color=INK2)
savefig(fig, 'monthly_traffic.png', f'Window {WINDOW[0]} to {WINDOW[1]}. * partial month. Per-day values so partial months compare. Sources: GSC, GA4.')

amx = am.copy(); amx['m'] = ['06*', '07', '08', '09', '10', '11', '12*']
amx['days'] = [11, 31, 31, 30, 31, 30, 9]
fig, axs = plt.subplots(1, 2, figsize=(9, 3.2))
axs[0].bar(amx.m, amx.revenue, color=BLUE, width=0.6); axs[0].set_title('AdSense estimated revenue (MAD)')
for i, v in enumerate(amx.revenue):
    axs[0].text(i, v, f'{v:.2f}', ha='center', va='bottom', fontsize=7, color=INK2)
axs[1].plot(amx.m, amx.page_rpm, color=BLUE, lw=2, marker='o', ms=5); axs[1].set_title('Page RPM (MAD per 1,000 page views)'); axs[1].set_ylim(0, None)
for i, v in enumerate(amx.page_rpm):
    axs[1].annotate(f'{v:.2f}', (i, v), xytext=(0, 6), textcoords='offset points', ha='center', fontsize=7, color=INK2)
savefig(fig, 'monthly_revenue_rpm.png', '* partial month (window ' + f'{WINDOW[0]} to {WINDOW[1]}). Source: AdSense, estimated earnings.')

keep = set(ac.sort_values('revenue', ascending=False).head(8).country) | set(ac.sort_values('page_views', ascending=False).head(4).country)
topc = ac[ac.country.isin(keep)].sort_values('page_views', ascending=True)
fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
axs[0].barh(topc.country, topc.page_rpm, color=BLUE, height=0.6); axs[0].set_title('Page RPM by country (MAD)')
for i, (v, pv) in enumerate(zip(topc.page_rpm, topc.page_views)):
    axs[0].text(v, i, f' {v:.1f}  ({int(pv)} pv)', va='center', fontsize=7, color=INK2)
yy = np.arange(len(topc))
axs[1].barh(yy + 0.2, topc.share_revenue_pct, height=0.38, color=BLUE, label='% of revenue')
axs[1].barh(yy - 0.2, topc.share_page_views_pct, height=0.38, color=ORANGE, label='% of page views')
axs[1].set_yticks(yy, topc.country); axs[1].set_title('Share of revenue vs share of page views'); axs[1].legend(frameon=False, fontsize=8)
savefig(fig, 'rpm_by_country.png', 'Top 8 countries by revenue + top 4 by page views, sorted by page views. Source: AdSense, ' + f'{WINDOW[0]} to {WINDOW[1]}. pv = page views; small counts make RPM noisy.')

pf = apf[apf.page_views > 10]
fig, axs = plt.subplots(1, 2, figsize=(8, 2.8))
axs[0].barh(pf.platform, pf.page_rpm, color=BLUE, height=0.5); axs[0].set_title('Page RPM by device (MAD)')
for i, v in enumerate(pf.page_rpm):
    axs[0].text(v, i, f' {v:.2f}', va='center', fontsize=8, color=INK2)
yy = np.arange(len(pf))
axs[1].barh(yy + 0.2, pf.share_revenue_pct, height=0.38, color=BLUE, label='% of revenue')
axs[1].barh(yy - 0.2, pf.share_page_views_pct, height=0.38, color=ORANGE, label='% of page views')
axs[1].set_yticks(yy, pf.platform); axs[1].set_title('Share of revenue vs page views'); axs[1].legend(frameon=False, fontsize=8)
savefig(fig, 'rpm_by_device.png', 'Source: AdSense by platform, ' + f'{WINDOW[0]} to {WINDOW[1]}.')

tp = sc_[~sc_.path.str.endswith(('.pdf', '.zip'))].sort_values('ga4_views', ascending=False).head(15).iloc[::-1]
fig, axs = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True)
lab = [p if len(p) < 42 else p[:40] + '…' for p in tp.path]
axs[0].barh(lab, tp.ga4_views, color=GRAY, height=0.6); axs[0].set_title('GA4 views (all, incl. automated)')
axs[1].barh(lab, tp.ga4_avg_engagement_s.fillna(0), color=ORANGE, height=0.6); axs[1].set_title('Avg engagement time (s)')
axs[2].barh(lab, tp.gsc_clicks, color=BLUE, height=0.6); axs[2].set_title('Google clicks')
savefig(fig, 'top_pages_revenue_vs_traffic.png', 'Top 15 pages by GA4 views. Per-page AdSense revenue is not available (AdSense page-URL report empty; GA4 not linked to AdSense).')

fig, axs = plt.subplots(1, 2, figsize=(10, 3.2))
axs[0].plot(ad.date, ad.page_views, color=BLUE, lw=1.5); axs[0].set_title('AdSense page views per day')
for r in spikes.head(1).itertuples():
    axs[0].annotate(f"{r.date:%b %d}: {int(r.page_views)} page views,\npage RPM {r.page_rpm:.2f} MAD", (r.date, r.page_views), fontsize=7, color=INK2,
                    xytext=(-150, -14), textcoords='offset points')
axs[0].tick_params(axis='x', labelrotation=30)
s6 = sc.head(6).iloc[::-1]
yy = np.arange(len(s6))
axs[1].barh(yy + 0.2, s6.users, height=0.38, color=GRAY, label='Users')
axs[1].barh(yy - 0.2, s6.engaged_sessions, height=0.38, color=ORANGE, label='Engaged sessions')
axs[1].set_yticks(yy, s6.resolution); axs[1].set_title('GA4 users by screen resolution'); axs[1].legend(frameon=False, fontsize=8)
savefig(fig, 'automated_traffic_signals.png', 'Sources: AdSense daily report; GA4 tech details. Window ' + f'{WINDOW[0]} to {WINDOW[1]}.')

save_json(M, 'metrics.json')
print(json.dumps({k: M[k] for k in ['gsc', 'adsense_window', 'adsense_p1', 'adsense_p2', 'adsense_last28', 'ga4_totals', 'bot_signals', 'adsense_spike_days',
                                    'striking_distance_count_5_20', 'decay_count', 'cannibalization_count', 'p2_new_pages', 'fx']},
                 ensure_ascii=False, indent=1, default=str)[:9000])
