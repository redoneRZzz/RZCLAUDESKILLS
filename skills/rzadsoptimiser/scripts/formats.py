"""STEP 4c: AdSense revenue by ad format and device, plus the below-menu unit fill rate.

Inputs (data/raw/, pulled read-only from AdSense Reports):
  ads_win_format_platform.tsv   dimensions Ad format + Platform, whole window
  ads_win_adunit_platform.csv   dimensions Ad unit + Platform (unit be4-below-menu exists since 2026-11-20)
  ads_<MMDD>_<MMDD>_platform.csv page views by platform, from 2026-11-20 (or the window start, if later) to the window end
Output: report/tables/format_device.csv, report/tables/topad_fill.csv (printed too)
Run: RZADS_RUN=<run folder> python <skill>/scripts/formats.py
"""
import glob, sys, os
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RAW, OUT, num
TAB = os.path.join(OUT, 'tables')
FMT = {'Encart': 'In-page display', 'Annonce ancrée': 'Anchor', 'Vignette': 'Vignette',
       'Annonce In-Article': 'In-article', 'Side rail': 'Side rail',
       "Terme de remplacement en cas d'espace publicitaire vacant": 'Backfill for empty space'}
DEV = {'Smartphones': 'Phone', 'Ordinateurs': 'Desktop', 'Tablettes': 'Tablet'}

f = pd.read_csv(os.path.join(RAW, 'ads_win_format_platform.tsv'), sep='\t')
f = f[f.iloc[:, 1] != 'Tous'].copy()
f['format'] = f.iloc[:, 1].map(FMT); f['device'] = f.iloc[:, 2].map(DEV)
f['impressions'] = f['Impressions'].map(num); f['clicks'] = f['Clics'].map(num)
f['revenue'] = f['Revenus estimés'].map(num); f['viewable_pct'] = f['Visibles avec Active View'].map(num)
f['impr_rpm'] = (f.revenue / f.impressions * 1000).round(2)
f['ctr_pct'] = (f.clicks / f.impressions * 100).round(2)
tot = f.groupby('device').revenue.transform('sum')
f['share_of_device_revenue_pct'] = (f.revenue / tot * 100).round(1)
out = f[['device', 'format', 'impressions', 'clicks', 'ctr_pct', 'revenue', 'impr_rpm', 'viewable_pct', 'share_of_device_revenue_pct']]
out = out.sort_values(['device', 'revenue'], ascending=[False, False])
out.to_csv(os.path.join(TAB, 'format_device.csv'), index=False)
print(out.to_string(index=False))
print('\nRevenue by device:', f.groupby('device').revenue.sum().round(2).to_dict())
ov = f[f.format.isin(['Anchor', 'Vignette', 'Side rail'])].groupby('device')[['revenue', 'impressions']].sum()
print('Overlay formats by device:', ov.round(2).to_dict('index'))

u = pd.read_csv(os.path.join(RAW, 'ads_win_adunit_platform.csv'), sep=';')
u = u[u.BLOC != 'Tous']
# page views by platform since the below-menu unit started (first run: ads_1120_1209_platform.csv)
_pv = [f for f in sorted(glob.glob(os.path.join(RAW, 'ads_*_platform.csv'))) if 'win_' not in os.path.basename(f)]
pv = pd.read_csv(_pv[-1], sep=';')
pv = pv[pv.PLATEFORME != 'Tous']
fill = pd.DataFrame({
    'device': ['Phone', 'Desktop'],
    'page_views_1120_1209': [num(pv.loc[pv.PLATEFORME == 'Smartphones', 'Pages vues'].iloc[0]), num(pv.loc[pv.PLATEFORME == 'Ordinateurs', 'Pages vues'].iloc[0])],
    'unit_impressions': [num(u.loc[u.PLATEFORME == 'Smartphones', 'Impressions'].iloc[0]), num(u.loc[u.PLATEFORME == 'Ordinateurs', 'Impressions'].iloc[0])],
    'unit_revenue': [num(u.loc[u.PLATEFORME == 'Smartphones', 'Revenus'].iloc[0]), num(u.loc[u.PLATEFORME == 'Ordinateurs', 'Revenus'].iloc[0])],
})
fill['filled_pct_of_page_views'] = (fill.unit_impressions / fill.page_views_1120_1209 * 100).round(1)
fill['empty_pct_of_page_views'] = (100 - fill.filled_pct_of_page_views).round(1)
fill.to_csv(os.path.join(TAB, 'topad_fill.csv'), index=False)
print('\nBelow-menu unit, period of ' + os.path.basename(_pv[-1]) + ' (assumes at most 1 impression of the unit per page view):')
print(fill.to_string(index=False))
