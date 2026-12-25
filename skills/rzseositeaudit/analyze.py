"""Offline checks on the crawled HTML. Usage (from the audit folder): python analyze.py <html_dir> <previous_audit>/crawl.csv"""
import sys; sys.stdout.reconfigure(encoding='utf-8')
import sys,re,glob,html,json,csv
from collections import defaultdict,Counter
P={}
for f in glob.glob(sys.argv[1]+"/*.html"):
    u,h=open(f,encoding="utf-8").read().split("\n",1); P[u]=h
old={r["url"] for r in csv.DictReader(open(sys.argv[2],encoding="utf-8"))}
B="https://www.be4tradingforex.com"
print("new:",[u[len(B):] for u in P if u not in old]," gone:",[u for u in old if u not in P])
rows={r["url"]:r for r in csv.DictReader(open("crawl.csv",encoding="utf-8"))}
for u in P:
    if u not in old: print("  new",u[len(B):],"words",rows[u]["words"],"inlinks",rows[u]["inlinks_body"],"imgs",rows[u]["imgs"])
ext=defaultdict(set); inte=defaultdict(set); gate=Counter(); raw=[]; claims=defaultdict(list)
C=re.compile(r"[^.<>]{0,80}(?:no sign-?up|no e-?mail|without (?:an? )?(?:e-?mail|sign)|no registration|no account needed)[^.<>]{0,60}",re.I)
for u,h in P.items():
    body=re.sub(r"<script.*?</script>|<style.*?</style>","",h,flags=re.S|re.I)
    for a in re.findall(r'href="([^"]+)"',body):
        a=html.unescape(a).split("#")[0]
        if a.startswith("/") and not a.startswith("//"): a=B+a
        if a.startswith(B): 
            if "/wp-content/uploads" in a and re.search(r"\.(zip|rar|7z|pdf|xlsx?|ex[45]|mq[45]|set|tpl)$",a,re.I): raw.append((u[len(B):],a))
            inte[a].add(u)
        elif a.startswith("http"): ext[a].add(u)
    gate[u[len(B):]]=len(re.findall("data-be4dl=",body))
    for m in C.findall(body): claims[u[len(B):]].append(" ".join(html.unescape(m).split()))
print("pages with gated downloads",sum(1 for v in gate.values() if v),"links",sum(gate.values()),"| ungated",raw[:10])
sm=set(P); 
miss={a for a in inte if a not in sm and not re.search(r"/(feed|wp-json|wp-content|wp-includes)|\?|xmlrpc|\.(xml|txt|php)",a)}
print("internal targets not in sitemap",len(miss)); json.dump({a:sorted(inte[a]) for a in miss},open("int_check.json","w"),indent=1)
json.dump({a:sorted(v) for a,v in ext.items()},open("ext_check.json","w"),indent=1); print("external unique",len(ext),Counter(re.sub(r"^https?://(www\.)?([^/]+).*",r"\2",a) for a in ext).most_common(12))
# h1/h2 stale years, dateModified
yr=Counter(); 
for u,r in rows.items():
    t=r["title"]
    if re.search(r"\b20(1\d|2[0-5])\b",t): print("  old year in title:",u[len(B):],t)
holiday=[u[len(B):] for u,h in P.items() if "Holiday trading hours this season" in h]; print("holiday box on",holiday)
# near duplicates by 8-word shingles
sh={}
for u,h in P.items():
    b=re.sub(r"<script.*?</script>|<style.*?</style>","",h,flags=re.S|re.I); i=b.find('<div class="entry'); j=b.find('</article>',i)
    ps=" ".join(re.findall(r"<p[^>]*>(.*?)</p>",b[i:j],re.S)); w=re.findall(r"[a-z]+",re.sub("<[^>]+>"," ",ps).lower()); sh[u]={" ".join(w[k:k+8]) for k in range(len(w)-7)}
df=Counter(s for v in sh.values() for s in v); inv=defaultdict(list)
for u,v in sh.items():
    sh[u]={s for s in v if df[s]<6}
    for s in sh[u]:
        if df[s]>1: inv[s].append(u)
pc=Counter()
for us in inv.values():
    for x in range(len(us)):
        for y in range(x+1,len(us)): pc[tuple(sorted((us[x],us[y])))]+=1
print("NEAR DUP"); 
for (a,b),n in pc.most_common(8): print("  %.0f%%"%(100*n/max(1,min(len(sh[a]),len(sh[b])))),n,a[len(B):],b[len(B):])
