"""rztopicalauthority: inbox + Bing + due backlink follow-ups, read-only. Usage: python checks.py OUTDIR"""
import sys, os, csv, json, re, email, datetime, urllib.request, urllib.parse
from email.header import decode_header, make_header
ROOT = os.environ.get("SITE_PROJECT_DIR", os.getcwd()); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "topical_" + datetime.date.today().isoformat())
os.makedirs(OUT, exist_ok=True); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "mailer"))
today = datetime.date.today()
def h(x): return str(make_header(decode_header(x or "")))

print("=== 1. INBOX editorial (last 10 days, INBOX + spam)")
import mailcfg
m, _ = mailcfg.imap_conn(); since = (today - datetime.timedelta(days=10)).strftime("%d-%b-%Y")
for box in ("INBOX", "INBOX.spam"):
    m.select(box, readonly=True); typ, d = m.search(None, f'SINCE "{since}"')
    for i in d[0].split():
        typ, r = m.fetch(i, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE MESSAGE-ID)])"); x = email.message_from_bytes(r[0][1])
        print(f"  [{box}] {(x['Date'] or '')[:22]} | {h(x['From'])[:45]} | {h(x['Subject'])[:80]} | {x['Message-ID']}")
m.logout()

print("\n=== 2. BING Webmaster (API)")
import secrets_env; secrets_env.load(); K = os.environ["BING_API_KEY"]; SITE = "https://www.be4tradingforex.com/"
def call(meth, **p):
    u = "https://ssl.bing.com/webmaster/api.svc/json/%s?%s" % (meth, urllib.parse.urlencode({"apikey": K, **p}))
    try: d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "be4-bwt"}), timeout=60).read().decode()).get("d")
    except Exception as e: d = {"error": str(e)[:200]}
    json.dump(d, open(os.path.join(OUT, "bing_" + meth + ".json"), "w"), indent=1); return d
def dt(s): return datetime.datetime.fromtimestamp(int(re.search(r"\d+", s).group()) / 1000, datetime.timezone.utc).date()
rt = sorted(call("GetRankAndTrafficStats", siteUrl=SITE) or [], key=lambda x: dt(x["Date"]))
cs = sorted(call("GetCrawlStats", siteUrl=SITE) or [], key=lambda x: dt(x["Date"]))
iss = call("GetCrawlIssues", siteUrl=SITE); q = call("GetQueryStats", siteUrl=SITE); lk = call("GetLinkCounts", siteUrl=SITE, page=0)
print("  impressions/clicks (all days returned):", sum(x["Impressions"] for x in rt), "/", sum(x["Clicks"] for x in rt), "| last 7:", [(str(dt(x["Date"]))[5:], x["Impressions"], x["Clicks"]) for x in rt[-7:]])
if cs: print("  index:", [(str(dt(x["Date"]))[5:], x["InIndex"], "err", x["CrawlErrors"]) for x in cs[-5:]])
print("  crawl issues:", len(iss) if isinstance(iss, list) else iss, "| queries:", len(q) if isinstance(q, list) else q, "| external link pages:", (lk or {}).get("TotalPages") if isinstance(lk, dict) else lk)

CLOSED = {  # never propose these again: "<outreach id>": "reason"  (an id ending in "-" matches as a prefix)
    # "A1-example-site": "paid listing only",
}
def closed(i): return next((v for k, v in CLOSED.items() if i == k or (k.endswith("-") and i.startswith(k))), None)
print("\n=== 3. OUTREACH: sends with no follow-up yet (sent_log.csv), oldest first")
rows = list(csv.DictReader(open(os.path.join(ROOT, "mailer", "sent_log.csv"), encoding="utf-8")))
def base(s): return re.sub(r"^(re|fwd?):\s*", "", s.strip(), flags=re.I).lower()
threads = {}
for r in rows:
    k = (r["to"].lower(), base(r["subject"])); threads.setdefault(k, []).append(r)
for (to, subj), rs in sorted(threads.items(), key=lambda kv: kv[1][-1]["date" if "date" in kv[1][-1] else list(kv[1][-1])[0]]):
    first = rs[0]; last = rs[-1]; dcol = list(first)[0]
    d0 = datetime.date.fromisoformat(first[dcol][:10]); dl = datetime.date.fromisoformat(last[dcol][:10])
    fus = [r for r in rs if r["id"].endswith("-fu") or r["id"].startswith("FU-")]
    age = (today - dl).days
    if (today - d0).days > 45: continue
    c = closed(first["id"])
    status = ("closed: " + c)[:28] if c else "followed up" if fus else ("DUE (>=6 days, no follow-up)" if age >= 6 else f"wait ({age} d)")
    print(f"  {first[dcol][:10]} -> {dl} | {status:28} | {first['id'][:32]:32} | {to[:32]:32} | {subj[:60]}")
print("\nSaved to", OUT)
