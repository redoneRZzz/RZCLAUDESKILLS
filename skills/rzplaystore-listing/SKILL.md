---
name: rzplaystore-listing
description: Run inside a mobile app project folder (Flutter/FlutterFlow, Android, React Native/Expo) to generate the full Google Play store listing for every language the app supports: texts plus icon, feature graphic, phone and tablet screenshots, all in one play_store_listing folder.
---

# Play Store listing generator

Generates a complete, upload-ready Google Play listing for the app in the current folder, **in every language the app supports**. Everything goes into **one folder** in the project root:

```
play_store_listing/
├── ar/                                   ← one upload folder per language
│   ├── 01_app_icon_512x512.png           (512×512)
│   ├── 02_feature_graphic_1024x500.png   (1024×500)
│   ├── phone/phone_1_1080x1920.png … phone_N_1080x1920.png
│   ├── tablet_7in/tablet7_1_1920x1080.png, tablet7_2_1920x1080.png
│   ├── tablet_10in/tablet10_1_2560x1440.png, tablet10_2_2560x1440.png
│   ├── title.txt                         (≤30 chars)
│   ├── short_description.txt             (≤80 chars)
│   └── full_description.txt              (≤4000 chars)
├── ar.zip                                ← same folder zipped
├── <every other app language>/ …  <locale>.zip
└── _build/                               ← working files, not for upload
    ├── detect_languages.py, languages.json, render_listing.py, config.json, listing_summary.md
    ├── screens/<locale>/*.html, icon.html (if designed)
    └── previews/preview_<locale>.png     (review only)
```

Never create any other output folder, and never modify the app's source code. Re-running replaces the images and zips in `play_store_listing/`.

## Step 1 — Inspect the project (read-only)

Find each item below; check all sources that apply.

**App name & package**
- Flutter/FlutterFlow: `android/app/src/main/AndroidManifest.xml` → `android:label`; `pubspec.yaml` → `name`/`description`
- Android: `res/values/strings.xml` → `app_name`
- Expo/RN: `app.json`/`app.config.*` → `expo.name`, `android.package`
- Package id: `android/app/build.gradle(.kts)` → `applicationId`

**Languages (most important): use EVERY language the app supports, whatever they are**
1. Write the detector below to `play_store_listing/_build/detect_languages.py` (exact content) and run it from the project root:
   `python play_store_listing/_build/detect_languages.py .`
   It scans all sources (FlutterFlow `internationalization.dart` → `languages()`, Flutter `.arb` files and `supportedLocales`, Android `res/values-xx/strings.xml`, RN/Expo `locales/ i18n/ translations/` folders), maps each code to its Google Play locale, marks RTL languages, and saves `play_store_listing/_build/languages.json`.
2. Then double-check by reading the language sources yourself. If the app supports a language the script missed, add it to `languages.json` by hand. For any `Unmapped codes`, pick the matching Play Console locale.
3. The listing is made for **all** locales in `languages.json`: 2 or 20, any languages, not just a fixed set. Never drop a language to save time, and never add one the app doesn't support. If no language files exist, use the app's single default UI language.
4. The renderer refuses to run if `config.json` is missing any locale from `languages.json`.

**Brand**
- Colors: FlutterFlow `lib/flutter_flow/flutter_flow_theme.dart` (primary, secondary, primaryBackground, secondaryBackground, primaryText); Flutter `ThemeData`; Android `res/values/colors.xml`; Expo theme files. Pick: `bg1`/`bg2` (dark or light background pair), `accent` (primary brand color), `text`, `muted`. If the app is light-themed, use light backgrounds and dark text.
- Font: `GoogleFonts.<name>` / `fontFamily` in the theme. Use it if installed on this machine, otherwise `Inter,'Segoe UI',Roboto,sans-serif`. For RTL locales use `'Noto Sans Arabic','Segoe UI',Tahoma,sans-serif`.
- Icon: prefer the real launcher icon: `assets/images/app_launcher_icon.png`, `android/app/src/main/res/mipmap-xxxhdpi/ic_launcher*.png`, `assets/icon.png`, `flutter_launcher_icons` config in `pubspec.yaml`. Use the largest one found. Only if none exists, design one as `play_store_listing/_build/icon.html` (512×512 full-bleed square, simple symbol, no text).

**Features & screens**
- Read the page/screen files (`lib/pages/**`, `lib/**/*_widget.dart`, `app/src/main/res/layout`, `src/screens/**`) to learn the real features, screen names, labels and navigation.
- Look for real screenshots: `screenshots/`, `store/`, `assets/screenshots/`. **If real screenshots exist, use them** (Google requires screenshots to show the real app). They can be per language (`screenshots/fr/…`).

Print a short summary (name, package, **all detected locales with their source files**, colors, icon source, 5 key features, screenshot source) before continuing. Only stop to ask the user if the app name or the language list cannot be determined.

## Step 2 — Write the listing texts per locale

For each locale write native-quality copy (not literal machine-style translation), in the app's real terminology from its translation files:

- `title.txt`: app name (+ short keyword if room), **≤30 chars**
- `short_description.txt`: one benefit-led sentence, **≤80 chars**
- `full_description.txt`: **≤4000 chars**. Structure: hook paragraph → "Key features" with 5–8 bullet lines (use "•") → who it's for → privacy/data note if relevant (e.g. local storage) → short call to action. No emoji spam, no keyword stuffing, no claims like "#1" or "best", no mention of other apps or stores, no prices unless the app really has them.

Save them directly in `play_store_listing/<locale>/`. Also save `play_store_listing/_build/listing_summary.md` with all texts side by side for review.

## Step 3 — Prepare screens (360×780 each)

Each screen in the mockups is either:
- a **real screenshot** (PNG/JPG, any phone size; it is cropped to fit 360×780 from the top), or
- a **standalone HTML file** `play_store_listing/_build/screens/<locale>/<key>.html` that recreates an app screen at exactly 360×780 CSS px: `<body style="width:360px;height:780px;overflow:hidden">`, own `<style>`, no external resources.

When building HTML screens:
- Recreate the app's **real** screens from the code: same layout, components, colors, icons (inline SVG), navigation bar, and the **real UI strings for that locale** from the translation files. Do not add features the app doesn't have.
- Fill with realistic, locale-appropriate sample data (local names, local currency and number format, local date format). No real brand logos or trademarks.
- For RTL locales set `<html dir="rtl">` and mirror the layout as the real app does.
- Pick 5 screens that tell the story: main/home screen, the core action, a list/history view, notifications/reminders or results, settings/export/premium.

## Step 4 — Write config.json

`play_store_listing/_build/config.json` (paths relative to `_build/`). `languages` must contain **one entry per locale in `languages.json`**, using the same locale keys and `dir`. The example shows 2 locales only to illustrate the format:

```json
{
  "app_name": "My App",
  "icon": "../../assets/images/app_launcher_icon.png",
  "icon_html": "icon.html",
  "font": "Inter,'Segoe UI',Roboto,sans-serif",
  "colors": {"bg1": "#0D1A33", "bg2": "#070E1C", "accent": "#14C3A9",
             "text": "#EAF1FB", "muted": "#A9BAD6", "icon_bg": "#0D1A33"},
  "languages": {
    "fr-FR": {
      "dir": "ltr",
      "feature": {"headline": "Ne ratez plus", "accent": "aucune échéance.",
                  "tagline": "Suivi · Rappels · Exports", "screen": "screens/fr-FR/home.html"},
      "phone": [
        {"title": "Ne ratez plus", "accent": "aucune échéance",
         "sub": "Tous vos chèques\nd'un seul coup d'œil.", "screen": "screens/fr-FR/home.html"}
      ],
      "tablet": [
        {"title": "Vos chèques,", "accent": "sous contrôle", "sub": "Suivi et alertes.",
         "screens": ["screens/fr-FR/home.html", "screens/fr-FR/list.html"]}
      ]
    },
    "ar": {"dir": "rtl", "font": "'Noto Sans Arabic','Segoe UI',Tahoma,sans-serif", "...": "same keys"}
  }
}
```

Rules:
- Use `icon` (real icon file) **or** `icon_html` — omit the one you don't use.
- 5 `phone` items (4–6 allowed) and 2 `tablet` items per locale. Each item highlights one feature.
- Headlines: `title` + `accent` = 2 short lines (≤ ~18 chars each); `sub` ≤ 2 lines (use `\n`). Optional `"size"` to shrink long headlines (phone default 84, tablet 76, feature 50) and `"phone_top"` (default 560) if the headline wraps to 3 lines.
- All headlines written natively in each language.

## Step 5 — Render

Write the renderer below to `play_store_listing/_build/render_listing.py` (exact content; always overwrite it so the latest version is used), then:

```bash
pip install playwright pillow            # once
python -m playwright install chromium    # once (or set CHROME_PATH to an installed Chrome/Edge)
python play_store_listing/_build/render_listing.py play_store_listing/_build/config.json
```
On Windows use `python` / `py`; Edge works via `$env:CHROME_PATH="C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"`.

The script renders every image for every locale straight into `play_store_listing/<locale>/` with the final file names, strips transparency, writes review sheets to `_build/previews/`, validates text lengths, image sizes, aspect ratios and screenshot counts, and — **only when everything is valid** — zips each language to `play_store_listing/<locale>.zip`.

## Step 6 — Check and fix

1. Fix every `VALIDATION ERRORS` line (shorten texts, adjust config) and re-run until `VALIDATION OK`.
2. **Look at every `_build/previews/preview_<locale>.png`** and at least one 7" and one 10" tablet image per locale. Check: no text overflow or clipping, headline not covering the phone, RTL text right-aligned and fully visible, correct language on every image, screens look like the real app. Fix and re-render.
3. Confirm the table lists every locale from `languages.json`.
4. Final report to the user: the table printed by the script (`locale | files | phone | zip`), the folder tree of one locale, a table of title + short description per locale, and a warning for any screens that were recreated rather than real screenshots (Google requires screenshots to reflect the real app). Upload: Play Console → Grow → Store presence → Main store listing → pick each language and upload the files from `play_store_listing/<locale>/`.

## Language detector: `play_store_listing/_build/detect_languages.py`

```python
#!/usr/bin/env python3
"""Detect every language the app supports and map it to Google Play locale codes.
Usage:  python play_store_listing/_build/detect_languages.py [project_root]
Writes play_store_listing/_build/languages.json and prints what it found and where."""
import json, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
SKIP = {"build", ".dart_tool", "node_modules", "Pods", ".git", ".gradle", "play_store_listing", ".idea", "ios", "web", "macos", "linux", "windows"}

PLAY = {  # language (+region) -> Google Play Console locale
 "af":"af","am":"am","ar":"ar","hy":"hy-AM","az":"az-AZ","eu":"eu-ES","be":"be","bn":"bn-BD","bg":"bg","my":"my-MM",
 "ca":"ca","zh":"zh-CN","zh_CN":"zh-CN","zh_TW":"zh-TW","zh_HK":"zh-HK","zh_Hant":"zh-TW","zh_Hans":"zh-CN","hr":"hr",
 "cs":"cs-CZ","da":"da-DK","nl":"nl-NL","en":"en-US","en_US":"en-US","en_GB":"en-GB","en_AU":"en-AU","en_CA":"en-CA",
 "en_IN":"en-IN","en_SG":"en-SG","en_ZA":"en-ZA","et":"et","fil":"fil","tl":"fil","fi":"fi-FI","fr":"fr-FR","fr_FR":"fr-FR",
 "fr_CA":"fr-CA","gl":"gl-ES","ka":"ka-GE","de":"de-DE","el":"el-GR","gu":"gu","he":"iw-IL","iw":"iw-IL","hi":"hi-IN",
 "hu":"hu-HU","is":"is-IS","id":"id","in":"id","it":"it-IT","ja":"ja-JP","kn":"kn-IN","kk":"kk","km":"km-KH","ko":"ko-KR",
 "ky":"ky-KG","lo":"lo-LA","lv":"lv","lt":"lt","mk":"mk-MK","ms":"ms","ms_MY":"ms-MY","ml":"ml-IN","mr":"mr-IN","mn":"mn-MN",
 "ne":"ne-NP","no":"no-NO","nb":"no-NO","nn":"no-NO","fa":"fa","pl":"pl-PL","pt":"pt-PT","pt_PT":"pt-PT","pt_BR":"pt-BR",
 "pa":"pa","ro":"ro","rm":"rm","ru":"ru-RU","sr":"sr","si":"si-LK","sk":"sk","sl":"sl","es":"es-ES","es_ES":"es-ES",
 "es_US":"es-US","es_419":"es-419","es_MX":"es-419","sw":"sw","sv":"sv-SE","ta":"ta-IN","te":"te-IN","th":"th","tr":"tr-TR",
 "uk":"uk","ur":"ur","vi":"vi","zu":"zu","sq":"sq","bs":"bs","uz":"uz","ps":"ps","ku":"ku","ha":"ha","yo":"yo","ig":"ig",
}
RTL = {"ar", "fa", "iw", "he", "ur", "ps", "ku", "yi", "dv"}

def norm(code):
    code = code.strip().strip("'\"").replace("-", "_")
    parts = code.split("_")
    lang = parts[0].lower()
    reg = parts[1] if len(parts) > 1 else ""
    if reg and len(reg) == 2: reg = reg.upper()
    if reg.lower().startswith("r") and len(reg) == 3: reg = reg[1:].upper()   # Android values-pt-rBR
    return f"{lang}_{reg}" if reg else lang

def walk(pattern):
    for p in ROOT.rglob(pattern):
        if not any(part in SKIP for part in p.relative_to(ROOT).parts):
            yield p

found = {}  # app code -> set(sources)
def add(code, src):
    c = norm(code)
    if re.fullmatch(r"[a-z]{2,3}(_[A-Za-z0-9]{2,4})?", c):
        found.setdefault(c, set()).add(str(src.relative_to(ROOT)))

# FlutterFlow
for f in walk("internationalization.dart"):
    t = f.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"languages\(\)\s*=>\s*\[([^\]]*)\]", t)
    if m:
        for c in re.findall(r"['\"]([A-Za-z_\-]+)['\"]", m.group(1)): add(c, f)
# Flutter ARB / supportedLocales
for f in walk("*.arb"):
    m = re.search(r"_([a-z]{2,3}(?:_[A-Za-z]{2,4})?)\.arb$", f.name)
    t = f.read_text(encoding="utf-8", errors="ignore")
    loc = re.search(r'"@@locale"\s*:\s*"([^"]+)"', t)
    if loc: add(loc.group(1), f)
    elif m: add(m.group(1), f)
for f in walk("*.dart"):
    t = f.read_text(encoding="utf-8", errors="ignore")
    if "supportedLocales" in t:
        for a, b in re.findall(r"Locale\(\s*['\"]([a-z]{2,3})['\"]\s*(?:,\s*['\"]([A-Za-z]{2,4})['\"])?\s*\)", t):
            add(f"{a}_{b}" if b else a, f)
# Android res/values-xx
for f in walk("strings.xml"):
    m = re.fullmatch(r"values-([a-z]{2,3})(?:-(r[A-Z]{2}))?", f.parent.name)
    if m: add(f"{m.group(1)}_{m.group(2)}" if m.group(2) else m.group(1), f)
    m = re.fullmatch(r"values-b\+([a-z]{2,3})(?:\+([A-Za-z]{2,4}))?", f.parent.name)
    if m: add(f"{m.group(1)}_{m.group(2)}" if m.group(2) else m.group(1), f)
# RN / Expo / generic i18n folders
for d in walk("*"):
    if d.is_dir() and d.name.lower() in {"locales", "locale", "i18n", "translations", "lang", "langs", "l10n"}:
        for x in d.iterdir():
            stem = x.stem if x.is_file() and x.suffix in {".json", ".js", ".ts", ".yaml", ".yml", ".arb"} else (x.name if x.is_dir() else None)
            if stem and re.fullmatch(r"[a-z]{2,3}([_-][A-Za-z]{2,4})?", stem): add(stem, x)

# map -> Play locales
langs, unknown = {}, []
for c, srcs in sorted(found.items()):
    play = PLAY.get(c) or PLAY.get(c.split("_")[0])
    if not play:
        unknown.append(c); continue
    if play in langs:
        langs[play]["app_codes"].append(c); langs[play]["sources"] = sorted(set(langs[play]["sources"]) | srcs)
    else:
        langs[play] = {"app_codes": [c], "dir": "rtl" if c.split("_")[0] in RTL else "ltr", "sources": sorted(srcs)}

out = ROOT / "play_store_listing" / "_build"
out.mkdir(parents=True, exist_ok=True)
(out / "languages.json").write_text(json.dumps({"locales": langs, "unmapped": unknown}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Detected {len(langs)} language(s):")
for k, v in langs.items():
    print(f"  {k:7} ({','.join(v['app_codes'])}, {v['dir']})  <- {v['sources'][0]}" + (f" +{len(v['sources'])-1}" if len(v['sources']) > 1 else ""))
if unknown: print("Unmapped codes (choose a Play locale manually):", ", ".join(unknown))
if not langs: print("No language files found: use the app's single default UI language.")
print(f"Saved {out / 'languages.json'}")
```

## Renderer: `play_store_listing/_build/render_listing.py`

```python
#!/usr/bin/env python3
"""Render the Google Play listing for every language into ONE folder:
  play_store_listing/<locale>/  (upload-ready images + texts)   play_store_listing/<locale>.zip
  play_store_listing/_build/    (this script, config.json, screens/, previews/)
Usage:  python play_store_listing/_build/render_listing.py play_store_listing/_build/config.json
Needs:  pip install playwright pillow  &&  python -m playwright install chromium
"""
import asyncio, base64, html, json, mimetypes, os, shutil, sys
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright

LIMITS = {"title.txt": 30, "short_description.txt": 80, "full_description.txt": 4000}

def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

def data_uri(path):
    mt = mimetypes.guess_type(path)[0] or "image/png"
    return f"data:{mt};base64," + base64.b64encode(Path(path).read_bytes()).decode()

def br(s):
    return esc(s).replace("\n", "<br>")

def esc(s):
    return html.escape(s or "", quote=True)

class R:
    def __init__(self, cfg, base):
        self.c, self.base = cfg, base
        col = cfg["colors"]
        self.accent, self.txt, self.mut = col["accent"], col.get("text", "#EAF1FB"), col.get("muted", "#A9BAD6")
        self.bg = cfg.get("background_css") or (
            f"radial-gradient(90% 60% at 80% 10%,{col['accent']}47,transparent 60%),"
            f"radial-gradient(80% 60% at 0% 100%,{col.get('glow2', '#2563EB')}38,transparent 60%),"
            f"linear-gradient(170deg,{col['bg1']},{col['bg2']})")

    def p(self, rel):
        return str((self.base / rel).resolve())

    def screen(self, src):
        """360x780 screen from a PNG/JPG screenshot or a standalone HTML file."""
        path = self.p(src)
        if src.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            return f'<img src="{data_uri(path)}" style="width:360px;height:780px;object-fit:cover;object-position:top;display:block">'
        doc = Path(path).read_text(encoding="utf-8")
        return f'<iframe srcdoc="{esc(doc)}" style="width:360px;height:780px;border:0;display:block" scrolling="no"></iframe>'

    def phone(self, src, s):
        return (f'<div dir="ltr" style="width:{384*s}px;height:{804*s}px;flex:none"><div style="transform:scale({s});transform-origin:0 0;width:384px;height:804px;'
                f'border-radius:52px;background:#05090F;padding:12px;box-shadow:0 0 0 2px #2A3A55,0 40px 80px rgba(0,0,0,.55),0 0 120px {self.accent}2E">'
                f'<div style="border-radius:40px;overflow:hidden;position:relative;width:360px;height:780px">{self.screen(src)}</div></div></div>')

    def icon_img(self, size):
        return f'<img src="{data_uri(self.icon_path)}" style="width:{size}px;height:{size}px;border-radius:{size*0.22}px;display:block">'

    def phone_shot(self, it):
        return (f'<div style="width:1080px;height:1920px;background:{self.bg};position:relative;overflow:hidden;color:{self.txt}">'
                f'<div style="padding:130px 90px 0;text-align:center">'
                f'<div style="font-size:{it.get("size",84)}px;font-weight:800;line-height:1.1;letter-spacing:-1px">{esc(it["title"])}<br><span style="color:{self.accent}">{esc(it["accent"])}</span></div>'
                f'<div style="font-size:38px;color:{self.mut};margin-top:30px;line-height:1.35;font-weight:500">{br(it["sub"])}</div></div>'
                f'<div style="position:absolute;left:50%;top:{it.get("phone_top",560)}px;transform:translateX(-50%)">{self.phone(it["screen"],1.72)}</div></div>')

    def tablet(self, it, W, H, rtl):
        ph = ''.join(f'<div style="margin-top:{60 if i % 2 else 0}px">{self.phone(k,1.08)}</div>' for i, k in enumerate(it["screens"][:2]))
        inner = (f'<div dir="{"rtl" if rtl else "ltr"}" style="width:1920px;height:1080px;display:flex;flex-direction:row;align-items:center;padding:0 110px;gap:70px;color:{self.txt}">'
                 f'<div style="flex:1"><div style="display:inline-flex;align-items:center;gap:14px;background:{self.accent}24;color:{self.accent};font-weight:700;font-size:26px;padding:10px 22px 10px 10px;border-radius:40px">'
                 f'{self.icon_img(40)}{esc(self.c["app_name"])}</div>'
                 f'<div style="font-size:{it.get("size",76)}px;font-weight:800;line-height:1.1;letter-spacing:-1px;margin-top:34px">{esc(it["title"])}<br><span style="color:{self.accent}">{esc(it["accent"])}</span></div>'
                 f'<div style="font-size:32px;color:{self.mut};margin-top:28px;line-height:1.4;font-weight:500">{br(it["sub"])}</div></div>'
                 f'<div style="display:flex;gap:40px;margin-top:80px">{ph}</div></div>')
        # dir="ltr" on the wrappers keeps the scaled 1920x1080 canvas anchored top-left (RTL would push it off-screen)
        return f'<div dir="ltr" style="width:{W}px;height:{H}px;background:{self.bg};overflow:hidden"><div dir="ltr" style="width:1920px;height:1080px;transform:scale({H/1080});transform-origin:0 0">{inner}</div></div>'

    def feature(self, f, rtl):
        side = "right" if rtl else "left"
        other = "left" if rtl else "right"
        rot = 6 if rtl else -6
        return (f'<div style="width:1024px;height:500px;background:{self.bg};position:relative;overflow:hidden;color:{self.txt}">'
                f'<div style="position:absolute;{side}:70px;top:0;bottom:0;width:540px;display:flex;flex-direction:column;justify-content:center">'
                f'<div style="display:flex;align-items:center;gap:16px">{self.icon_img(64)}<div style="font-size:34px;font-weight:800">{esc(self.c["app_name"])}</div></div>'
                f'<div style="font-size:{f.get("size",50)}px;font-weight:800;line-height:1.12;letter-spacing:-.5px;margin-top:26px">{esc(f["headline"])}<br><span style="color:{self.accent}">{esc(f["accent"])}</span></div>'
                f'<div style="font-size:21px;color:{self.mut};margin-top:18px;font-weight:500">{esc(f["tagline"])}</div></div>'
                f'<div style="position:absolute;{other}:-20px;top:58px;transform:rotate({rot}deg)">{self.phone(f["screen"],0.95)}</div></div>')

def page(body, w, h, font, rtl):
    return (f'<!doctype html><html dir="{"rtl" if rtl else "ltr"}"><head><meta charset="utf-8"><style>*{{box-sizing:border-box;margin:0;padding:0}}'
            f'html,body{{width:{w}px;height:{h}px;overflow:hidden}}body{{font-family:{font};-webkit-font-smoothing:antialiased}}</style></head><body>{body}</body></html>')

def check_texts(out, langs):
    errs = []
    for loc in langs:
        for fn, lim in LIMITS.items():
            p = out / loc / fn
            if not p.exists():
                errs.append(f"MISSING {p}")
                continue
            n = len(p.read_text(encoding="utf-8").strip())
            if n == 0 or n > lim:
                errs.append(f"{p}: {n} chars (limit {lim})")
    return errs

IMAGES = ["01_app_icon_512x512.png", "02_feature_graphic_1024x500.png"]

async def main():
    cfg_path = Path(sys.argv[1]).resolve()
    cfg, base = load(cfg_path), cfg_path.parent          # base = play_store_listing/_build
    out = base.parent                                     # out  = play_store_listing
    det = base / "languages.json"
    if det.exists():
        detected = set(load(det)["locales"])
        missing = sorted(detected - set(cfg["languages"]))
        if missing:
            print("ERROR: these app languages are missing from config.json: " + ", ".join(missing))
            print("Every language the app supports must get a listing. Add them and re-run.")
            sys.exit(1)
        extra = sorted(set(cfg["languages"]) - detected)
        if extra:
            print("WARNING: config has languages the app does not support: " + ", ".join(extra))
    r = R(cfg, base)
    font_default = cfg.get("font", "Inter,'Segoe UI',Roboto,sans-serif")

    # ---- icon: 512x512 opaque, shared by all locales
    icon_out = base / "icon_512.png"
    if cfg.get("icon"):
        im = Image.open(r.p(cfg["icon"])).convert("RGBA")
        bg = Image.new("RGBA", im.size, cfg["colors"].get("icon_bg", cfg["colors"]["bg1"]))
        Image.alpha_composite(bg, im).convert("RGB").resize((512, 512), Image.LANCZOS).save(icon_out)
    r.icon_path = str(icon_out)

    async with async_playwright() as p:
        exe = os.environ.get("CHROME_PATH")
        b = await p.chromium.launch(**({"executable_path": exe} if exe else {}), args=["--no-sandbox"])

        async def render(body, w, h, font, rtl, dest, raw=False):
            pg = await b.new_page(viewport={"width": w, "height": h})
            await pg.set_content(body if raw else page(body, w, h, font, rtl), wait_until="load")
            await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(250)
            dest.parent.mkdir(parents=True, exist_ok=True)
            await pg.screenshot(path=str(dest)); await pg.close()
            Image.open(dest).convert("RGB").save(dest)  # strip alpha

        if not cfg.get("icon"):
            await render(Path(r.p(cfg["icon_html"])).read_text(encoding="utf-8"), 512, 512, font_default, False, icon_out, raw=True)

        made = []
        for loc, L in cfg["languages"].items():
            rtl = L.get("dir") == "rtl"
            font = L.get("font", font_default)
            d = out / loc
            for sub in ("phone", "tablet_7in", "tablet_10in"):   # clean old images, keep the .txt files
                if (d / sub).exists():
                    shutil.rmtree(d / sub)
            d.mkdir(parents=True, exist_ok=True)
            shutil.copy(icon_out, d / IMAGES[0])
            await render(r.feature(L["feature"], rtl), 1024, 500, font, rtl, d / IMAGES[1])
            for i, it in enumerate(L["phone"], 1):
                await render(r.phone_shot(it), 1080, 1920, font, rtl, d / "phone" / f"phone_{i}_1080x1920.png")
            for i, it in enumerate(L.get("tablet", []), 1):
                await render(r.tablet(it, 1920, 1080, rtl), 1920, 1080, font, rtl, d / "tablet_7in" / f"tablet7_{i}_1920x1080.png")
                await render(r.tablet(it, 2560, 1440, rtl), 2560, 1440, font, rtl, d / "tablet_10in" / f"tablet10_{i}_2560x1440.png")
            made.append(loc)
            print(f"[ok] {loc}")
        await b.close()

    # ---- contact sheet per locale (review only, stays in _build/previews)
    prev = base / "previews"; prev.mkdir(exist_ok=True)
    for loc in made:
        shots = sorted((out / loc / "phone").glob("*.png"))
        sheet = Image.new("RGB", (max(360 * len(shots), 612), 640 + 300), "#000")
        for i, s in enumerate(shots):
            sheet.paste(Image.open(s).resize((360, 640)), (i * 360, 0))
        sheet.paste(Image.open(out / loc / IMAGES[1]).resize((612, 299)), (0, 641))
        sheet.save(prev / f"preview_{loc}.png")

    # ---- validation
    errs = check_texts(out, made)
    for loc in made:
        d = out / loc
        for f in d.rglob("*.png"):
            w, h = Image.open(f).size
            if f.name == IMAGES[0] and (w, h) != (512, 512): errs.append(f"{f}: {w}x{h}")
            if f.name == IMAGES[1] and (w, h) != (1024, 500): errs.append(f"{f}: {w}x{h}")
            if f.name not in IMAGES and max(w, h) > 2 * min(w, h): errs.append(f"{f}: aspect ratio > 2:1")
        n = len(list((d / "phone").glob("*.png")))
        if not 2 <= n <= 8: errs.append(f"{loc}: {n} phone screenshots (need 2-8)")
    if errs:
        print("VALIDATION ERRORS:\n" + "\n".join(errs))
        print("Fix the errors above and re-run; zips are created only when validation passes.")
        return
    print("VALIDATION OK\n\nlocale   | files | phone | zip")
    for loc in made:
        zp = shutil.make_archive(str(out / loc), "zip", root_dir=out, base_dir=loc)
        cnt = sum(1 for x in (out / loc).rglob("*") if x.is_file())
        print(f"{loc:8} | {cnt:5} | {len(list((out / loc / 'phone').glob('*.png'))):5} | {Path(zp).name}")
    print(f"\nListing folder: {out}\nPreviews (review only): {prev}")

if __name__ == "__main__":
    asyncio.run(main())
```
