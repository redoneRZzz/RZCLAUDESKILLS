"""Revenue scenarios from measured inputs only. Every input is printed with its source.

Model: monthly AdSense revenue = monthly ad-counted page views x page RPM / 1000.
Base = the last 28 days of the window, minus low-value spike days (see analyze.py), scaled to 30 days.

Run: RZADS_RUN=<run folder> python <skill>/scripts/scenarios.py   (after analyze.py)  ->  report/tables/scenarios.csv
"""
import json, os
import pandas as pd
from common import OUT, WINDOW

M = json.load(open(os.path.join(OUT, 'metrics.json'), encoding='utf-8'))
ad = pd.read_csv(os.path.join(OUT, 'tables', 'adsense_daily.csv'), parse_dates=['date'])
spike_days = {d['date'] for d in M['adsense_spike_days']['days']}
end = pd.Timestamp(WINDOW[1]); start = end - pd.Timedelta(days=27)
last = ad[(ad.date >= start) & (ad.date <= end)]
clean = last[~last.date.dt.strftime('%Y-%m-%d').isin(spike_days)]
ndays = 28 - (len(last) - len(clean))
pv_30 = clean.page_views.sum() / ndays * 30
rev_30 = clean.revenue.sum() / ndays * 30
rpm_base = clean.revenue.sum() / clean.page_views.sum() * 1000
usd = M['fx']['usd_per_mad']

gsc_dec = M['gsc']['monthly'][-1]   # last (often partial) month of the window
gsc_nov = M['gsc']['monthly'][-2]   # the full month before it
ga4_views_per_user = M['ga4_views_total'] / M['ga4_users_total']
t1 = M['adsense_us_uk_ca_au']['page_rpm']
mob = [p for p in M['adsense_platform'] if p['platform'] == 'Smartphones'][0]['page_rpm']
google_src = [r for r in M.get('adsense_source_de_trafic', []) if r['key'] == 'Google']

inputs = {
    'base page views / 30 days (last 28 d, spike days removed)': round(pv_30),
    'base revenue MAD / 30 days': round(rev_30, 2),
    'base page RPM MAD': round(rpm_base, 2),
    f"Google clicks per day, {gsc_nov['month']}": gsc_nov['clicks_per_day'],
    f"Google clicks per day, {gsc_dec['month']} (to {WINDOW[1]})": gsc_dec['clicks_per_day'],
    'GA4 views per active user (window)': round(ga4_views_per_user, 2),
    'page RPM US+UK+CA+AU (window)': t1,
    'page RPM smartphones (window)': mob,
    'USD per MAD (open.er-api.com)': usd,
}

# extra page views per 30 days from Google, above what the base already holds
def extra_pv(clicks_per_day):
    return max(0.0, (clicks_per_day - gsc_nov['clicks_per_day'])) * 30 * ga4_views_per_user

S = [
    ('Conservative', 'Base traffic stays flat; RPM stays at the base page RPM; the latest Google gains fade back to the rate of the month before.',
     pv_30, rpm_base),
    ('Realistic', 'Google clicks hold the rate of the last month, each adding the site-wide views per user; RPM stays at the base page RPM.',
     pv_30 + extra_pv(gsc_dec['clicks_per_day']), rpm_base),
    ('Optimistic', 'Google clicks double the rate of the last month within 6-12 months, and the new search traffic earns the US/UK/CA/AU page RPM.',
     pv_30, rpm_base),
]
rows = []
for name, assumption, pv, rpm in S:
    if name == 'Optimistic':
        add = extra_pv(2 * gsc_dec['clicks_per_day'])
        rev = pv_30 * rpm_base / 1000 + add * t1 / 1000
        pv = pv_30 + add
        rpm = rev / pv * 1000
    else:
        rev = pv * rpm / 1000
    rows.append({'scenario': name, 'assumption': assumption, 'page_views_per_30d': round(pv),
                 'page_rpm_mad': round(rpm, 2), 'revenue_mad_per_30d': round(rev, 2),
                 'revenue_usd_per_30d': round(rev * usd, 2) if usd else None,
                 'revenue_mad_per_year': round(rev * 365 / 30, 1), 'revenue_usd_per_year': round(rev * 365 / 30 * usd, 1) if usd else None})
out = pd.DataFrame(rows)
out.to_csv(os.path.join(OUT, 'tables', 'scenarios.csv'), index=False)
json.dump(inputs, open(os.path.join(OUT, 'tables', 'scenario_inputs.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(json.dumps(inputs, indent=1, ensure_ascii=False))
print(out.drop(columns='assumption').to_string())
print('Google source in AdSense:', google_src)
