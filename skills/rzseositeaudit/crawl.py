"""Read-only crawl of all sitemap URLs. Usage (from the audit folder): python crawl.py <html_dir>. Output crawl.csv, summary.json; HTML kept in <html_dir>."""
import sys; sys.stdout.reconfigure(encoding='utf-8')
import sys, hashlib, re, csv, json, time, html, urllib.request, concurrent.futures as cf
from collections import Counter, defaultdict
S = "https://www.be4tradingforex.com"
UA = {"User-Agent": "Mozilla/5.0 (compatible; Be4AuditBot/1.0)"}
def get(u, t=30):
    t0 = time.time()
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t)
        return r.status, r.geturl(), r.read().decode("utf-8", "replace"), dict(r.headers), time.time() - t0
    except urllib.error.HTTPError as e: return e.code, u, "", dict(e.headers or {}), time.time() - t0
    except Exception as e: return 0, u, str(e), {}, time.time() - t0
idx = get(S + "/sitemap_index.xml")[2]
maps = re.findall(r"<loc>(.*?)</loc>", idx); urls = []; per_map = {}
for m in maps:
    l = re.findall(r"<loc>(.*?)</loc>", get(m)[2]); per_map[m.rsplit("/", 1)[1]] = len(l); urls += l
urls = [u for u in dict.fromkeys(urls) if not re.search(r"\.(jpe?g|png|webp|gif|pdf)$", u)]
def norm(u): return u.split("#")[0].split("?")[0].rstrip("/") + "/"
def one(u):
    s, fu, h, hd, dt = get(u)
    open(sys.argv[1]+'/'+hashlib.md5(u.encode()).hexdigest()+'.html','w',encoding='utf-8').write(u+'\n'+h)
    f = lambda p: (re.search(p, h, re.I | re.S) or [None, ""])[1]
    title = html.unescape(f(r"<title>(.*?)</title>")).strip()
    desc = html.unescape(f(r'<meta name="description" content="(.*?)"')).strip()
    robots = f(r'<meta name="robots" content="(.*?)"'); canon = f(r'<link rel="canonical" href="(.*?)"')
    h1s = re.findall(r"<h1[^>]*>(.*?)</h1>", h, re.I | re.S)
    body = re.sub(r"<script.*?</script>|<style.*?</style>", "", h, flags=re.S | re.I)
    i = body.find('<div class="entry'); j = min([k for k in (body.find('class="sharedaddy', i), body.find('<footer', i), body.find('</article>', i)) if k > 0] or [len(body)])
    entry = body[i:j] if i > 0 else body
    text = re.sub(r"<[^>]+>", " ", entry); words = len(re.findall(r"[A-Za-z]{2,}", text))
    imgs = re.findall(r"<img[^>]*>", entry); noalt = sum(1 for x in imgs if not re.search(r'alt="[^"]+', x))
    nodim = sum(1 for x in imgs if not (re.search(r'width="\d', x) and re.search(r'height="\d', x)))
    links = {norm(x) for x in re.findall(r'href="(https://www\.be4tradingforex\.com/[^"]*)"', entry) if not re.search(r"wp-content|/feed/|\.(zip|rar|pdf|png|jpe?g|webp)", x)}
    alllinks = {norm(x) for x in re.findall(r'href="(https://www\.be4tradingforex\.com/[^"]*)"', body) if not re.search(r"wp-content|/feed/|\.(zip|rar|pdf|png|jpe?g|webp)", x)}
    ld_ok, types = True, set()
    for blk in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', h, re.S):
        try: json.loads(blk)
        except Exception: ld_ok = False
        types |= set(re.findall(r'"@type":\s*"(\w+)"', blk))
    return dict(url=u, status=s, final=fu, secs=round(dt, 2), kb=len(h) // 1024, title=title, title_len=len(title), desc_len=len(desc),
        robots=robots, xrobots=hd.get("X-Robots-Tag", ""), canonical_ok=(canon == u), h1_count=len(h1s), h2=len(re.findall(r"<h2", entry)),
        words=words, imgs=len(imgs), imgs_noalt=noalt, imgs_nodim=nodim, body_links=len(links), og_image=bool(re.search(r'property="og:image"', h)),
        ld_ok=ld_ok, schema="|".join(sorted(types)), ext_scripts=len(re.findall(r"<script[^>]+src=", h)), css=len(re.findall(r"<link[^>]+stylesheet", h)),
        links="|".join(sorted(links)), all_links="|".join(sorted(alllinks)))
with cf.ThreadPoolExecutor(5) as ex: rows = list(ex.map(one, urls))
inb = defaultdict(set); inb_any = defaultdict(set)
for r in rows:
    for l in r["links"].split("|"):
        if l and l != r["url"]: inb[l].add(r["url"])
    for l in r["all_links"].split("|"):
        if l and l != r["url"]: inb_any[l].add(r["url"])
for r in rows: r["inlinks_body"] = len(inb[r["url"]]); r["inlinks_any"] = len(inb_any[r["url"]])
with open("crawl.csv", "w", newline="", encoding="utf-8") as fp:
    w = csv.DictWriter(fp, fieldnames=[k for k in rows[0] if k != "all_links"], extrasaction="ignore"); w.writeheader(); w.writerows(rows)
titles = Counter(r["title"] for r in rows); descs = Counter()
sch = Counter(t for r in rows for t in r["schema"].split("|") if t)
summ = {"sitemaps": per_map, "urls": len(rows), "status": dict(Counter(r["status"] for r in rows)),
 "redirected": [r["url"] for r in rows if r["final"] != r["url"]], "noindex": [r["url"] for r in rows if "noindex" in (r["robots"] + r["xrobots"])],
 "canonical_mismatch": [r["url"] for r in rows if not r["canonical_ok"]], "title_gt60": [r["url"] for r in rows if r["title_len"] > 60],
 "title_dup": [t for t, c in titles.items() if c > 1], "desc_missing": [r["url"] for r in rows if r["desc_len"] == 0], "desc_gt160": [r["url"] for r in rows if r["desc_len"] > 160],
 "h1_not_1": [r["url"] for r in rows if r["h1_count"] != 1], "thin_lt300": [(r["url"], r["words"]) for r in rows if r["words"] < 300],
 "imgs_noalt": [(r["url"], r["imgs_noalt"]) for r in rows if r["imgs_noalt"]], "imgs_nodim": [(r["url"], r["imgs_nodim"]) for r in rows if r["imgs_nodim"]],
 "no_og_image": [r["url"] for r in rows if not r["og_image"]], "ld_invalid": [r["url"] for r in rows if not r["ld_ok"]],
 "body_links_lt3": [(r["url"], r["body_links"]) for r in rows if r["body_links"] < 3],
 "orphans_body": [r["url"] for r in rows if r["inlinks_body"] == 0], "orphans_any": [r["url"] for r in rows if r["inlinks_any"] == 0],
 "inlinks_body_le1": [(r["url"], r["inlinks_body"]) for r in rows if r["inlinks_body"] <= 1],
 "slow_gt3s": [(r["url"], r["secs"]) for r in rows if r["secs"] > 3], "median_secs": sorted(r["secs"] for r in rows)[len(rows) // 2],
 "median_words": sorted(r["words"] for r in rows)[len(rows) // 2], "schema_types": dict(sch.most_common(25))}
json.dump(summ, open("summary.json", "w"), indent=1)
for k, v in summ.items(): print(k, ":", v if not isinstance(v, list) else "%d %s" % (len(v), v[:12]))
