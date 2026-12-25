"""Mobile Lighthouse, one page at a time (parallel runs falsify the timings).
Usage (from the audit folder): python lighthouse.py noads|ads [path ...]     (no path = the 8 standard pages)
noads = ads and analytics blocked with tools/noads.py (default choice). ads = loads REAL ads: only if the owner asks."""
import sys,json,os,subprocess,shutil
sys.stdout.reconfigure(encoding="utf-8")
R=os.environ.get("SITE_PROJECT_DIR",os.getcwd()); mode=sys.argv[1]; assert mode in("noads","ads")
P=sys.argv[2:] or ["","traders-dynamic-index-backtest/","what-is-a-forex-indicator/","videos/","category/mt5-strategy-backtesting/","free-forex-course/","hedging-martingale-strategy-backtest/","forex-trading-journal-template/"]
flags=subprocess.run([sys.executable,R+"/tools/noads.py","--lighthouse"],capture_output=True,text=True,check=True).stdout.strip() if mode=="noads" else ""
assert mode=="ads" or "blocked-url-patterns" in flags, "noads flags missing: do not run"
D="lh_"+mode; os.makedirs(D,exist_ok=True); out=os.path.abspath(D)
for i,p in enumerate(P,1):
    f=f"{out}/p{i}.json"
    r=subprocess.run(f'npx --no-install lighthouse "https://www.be4tradingforex.com/{p}" {flags} --quiet --output=json --output-path="{f}" --chrome-flags="--headless=new"',shell=True,cwd=R,capture_output=True,text=True,errors="replace")
    if not os.path.exists(f): print(i,p,"FAILED",r.stderr[-300:]); continue
    j=json.load(open(f,encoding="utf-8")); a=j["audits"]
    if j.get("runtimeError"): print(i,p,j["runtimeError"]); continue
    v=lambda k:a[k].get("displayValue","?").replace("\u00a0"," ")
    ads=sum("googlesyndication" in x["url"] and x.get("statusCode",-1)>0 for x in a["network-requests"]["details"]["items"])
    print(i,"/"+p,{k:round((c["score"] or 0)*100) for k,c in j["categories"].items()},"LCP",v("largest-contentful-paint"),"TBT",v("total-blocking-time"),"CLS",v("cumulative-layout-shift"),"KB",round(a["total-byte-weight"]["numericValue"]/1024),"ad requests",ads,flush=True)
    for r_ in j["categories"]["accessibility"]["auditRefs"]:
        x=a[r_["id"]]
        if x["score"] is not None and x["score"]<0.9 and r_["weight"]: print("     a11y:",r_["id"])
