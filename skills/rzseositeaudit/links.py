"""Checks int_check.json and ext_check.json written by analyze.py. 403/999 = bots refused, not a dead link; only 404/410 or a DNS error is dead."""
import sys; sys.stdout.reconfigure(encoding='utf-8')
import json,urllib.request,urllib.error,concurrent.futures as cf
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36","Accept":"text/html,*/*","Accept-Language":"en-US"}
def c(u):
    for _ in range(2):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=15); return u,r.status,r.geturl()
        except urllib.error.HTTPError as e: return u,e.code,""
        except Exception as e: x=(u,0,type(e).__name__+" "+str(e)[:70])
    return x
for n in ("int_check","ext_check"):
    d=json.load(open(n+".json"))
    with cf.ThreadPoolExecutor(4 if n[0]=="i" else 16) as ex: R=list(ex.map(c,d))
    print(n,len(R),"ok",sum(r[1]==200 for r in R))
    for u,s,f in R:
        if s!=200 or (n[0]=="i" and f!=u): print(" ",s,u,"->",f,"| on",len(d[u]),[x[31:] for x in d[u][:3]])
