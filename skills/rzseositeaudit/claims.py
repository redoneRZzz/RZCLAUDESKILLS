"""Promises such as "no sign-up" with their context, grouped. Usage: python claims.py <html_dir>. Downloads ask for an email since 2026-12-20: such a promise is true for the course, quiz and calculators, false next to a download."""
import sys; sys.stdout.reconfigure(encoding='utf-8')
import re,glob,html
from collections import defaultdict
C=re.compile(r"no sign-?up|no e-?mail|without (?:an? )?(?:e-?mail|sign)|no registration|no account needed|straight away|instant download|direct download",re.I); d=defaultdict(list)
for f in glob.glob(sys.argv[1]+"/*.html"):
    u,h=open(f,encoding="utf-8").read().split("\n",1)
    b=re.sub(r"<style.*?</style>|<script(?![^>]*ld\+json).*?</script>","",h,flags=re.S|re.I); t=" ".join(html.unescape(re.sub("<[^>]+>"," ",b)).split())
    for m in C.finditer(t): d[t[max(0,m.start()-75):m.end()+35]].append(u[31:])
    for m in re.finditer(r'(?:content|alt|title)="([^"]*(?:no sign-?up|no e-?mail)[^"]*)"',b,re.I): d["ATTR "+m[1][:150]].append(u[31:])
for k,v in sorted(d.items(),key=lambda x:-len(x[1])): print(len(v),"|",k,"|",v[:2])
