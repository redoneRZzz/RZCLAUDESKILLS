"""Render a Be4TradingForex Reel (1080x1920, 30fps, MP4) from a JSON scene spec.

Usage: python make_reel.py <scenes.json> <output.mp4> [background.png]
  background.png (optional): an ORIGINAL topic image (1080 wide, ideally ~2400 tall) blended softly behind the text
  with a slow vertical drift. Owner rule 2026-11-14: Reels use an original background drawn for the topic.
Also writes <output>_contact.png (6 preview stills side by side).

scenes.json = list of scenes: {"duration": 5, "elements": [[appear_at, kind, payload], ...]}
Element kinds and payloads (y = vertical position in px, 0..1920):
  label   "TEXT"                         small gold tag (fixed near top, y=430)
  title   ["text", size, "color", y]     bold centered line
  text    ["text", size, "color", y]     semibold centered line
  big     ["text", size, "color", y]     bold centered (use for the key result)
  card    ["text", size, "color", y]     text in a rounded box
  divider y                              gold horizontal line
  row     ["key", "value", y]            key/value line in a box (height 100, space rows by 120)
  arrow   y                              gold down-arrow
  brand   y                              gold pill "Be4TradingForex.com"
Colors: white, gold, muted, red, green.
Fonts are Windows Segoe UI: avoid emoji in the video (they don't render).
"""
import subprocess, sys, json
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

W, H, FPS = 1080, 1920, 30
SPEC, OUT = sys.argv[1], sys.argv[2]
FONTS = "C:/Windows/Fonts/"
def F(name, size): return ImageFont.truetype(FONTS + name, size)
BOLD, SEMI = "segoeuib.ttf", "seguisb.ttf"
try: F(SEMI, 10)
except OSError: SEMI = BOLD

BG1, BG2 = (11, 22, 40), (20, 38, 66)
COLORS = {"gold": (245, 197, 24), "white": (255, 255, 255), "muted": (160, 178, 204),
          "red": (239, 83, 80), "green": (76, 175, 80), "blue": (91, 140, 255)}
GOLD, MUTED, CARD = COLORS["gold"], COLORS["muted"], (28, 48, 80)

def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

base = Image.new("RGB", (W, H), BG1)
bd = ImageDraw.Draw(base)
for y in range(H):
    k = y / H
    bd.line([(0, y), (W, y)], fill=tuple(int(BG1[i] + (BG2[i] - BG1[i]) * k) for i in range(3)))
BGIMG = sys.argv[3] if len(sys.argv) > 3 else None   # optional original background (e.g. a topic chart, 1080 wide, taller than 1920)
if BGIMG:
    BGSRC = Image.open(BGIMG).convert("RGB")
    if BGSRC.width != W:
        BGSRC = BGSRC.resize((W, int(BGSRC.height * W / BGSRC.width)))
    BG_ALPHA = 0.30  # keep it soft so the text stays readable
    TEXT_BAND = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _tb = ImageDraw.Draw(TEXT_BAND)
    for y in range(H):  # fully dims 400-1500 (text zone), fades out over 120 px at each edge; also the top header strip
        a = 0
        if 400 <= y <= 1500: a = 200
        elif 280 <= y < 400: a = int(200 * (y - 280) / 120)
        elif 1500 < y <= 1620: a = int(200 * (1620 - y) / 120)
        if y < 200: a = max(a, 170)
        if a: _tb.line([(0, y), (W, y)], fill=BG1 + (a,))
else:
    pts = [(0, 1650), (150, 1600), (300, 1630), (450, 1540), (600, 1570), (750, 1470), (900, 1500), (1080, 1400)]
    bd.line(pts, fill=(45, 75, 120), width=6)
    for p in pts[1:-1]: bd.ellipse([p[0]-9, p[1]-9, p[0]+9, p[1]+9], fill=(200, 160, 30))

SCENES, t0 = [], 0.0
for sc in json.load(open(SPEC, encoding="utf-8")):
    SCENES.append((t0, t0 + sc["duration"], sc["elements"])); t0 += sc["duration"]
DURATION = t0

def centered(d, y, s, font, fill):
    d.text(((W - d.textlength(s, font=font)) / 2, y), s, font=font, fill=fill)

def draw_el(img, kind, payload, a, dy):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    al = int(255 * a)
    def c(col): return (COLORS[col] if isinstance(col, str) else col) + (al,)
    if kind == "label":
        f = F(BOLD, 44); x = (W - d.textlength(payload, font=f)) / 2
        d.rectangle([x - 70, 452 + dy, x - 30, 462 + dy], fill=c(GOLD))
        d.text((x, 430 + dy), payload, font=f, fill=c(GOLD))
    elif kind in ("title", "text", "big"):
        s, size, col, y = payload
        centered(d, y + dy, s, F(BOLD if kind != "text" else SEMI, size), c(col))
    elif kind == "card":
        s, size, col, y = payload
        f = F(BOLD, size); w = d.textlength(s, font=f)
        d.rounded_rectangle([(W - w) / 2 - 50, y + dy - 20, (W + w) / 2 + 50, y + dy + size + 40], 28, fill=c(CARD))
        centered(d, y + dy, s, f, c(col))
    elif kind == "divider":
        d.rectangle([180, payload + dy, W - 180, payload + dy + 8], fill=c(GOLD))
    elif kind == "row":
        k, v, y = payload
        d.rounded_rectangle([110, y + dy, W - 110, y + dy + 100], 24, fill=c(CARD))
        d.text((160, y + dy + 18), k, font=F(SEMI, 54), fill=c(MUTED))
        f = F(BOLD, 60)
        d.text((W - 160 - d.textlength(v, font=f), y + dy + 14), v, font=f, fill=c("white"))
    elif kind == "arrow":
        y = payload + dy
        d.polygon([(W/2 - 50, y), (W/2 + 50, y), (W/2, y + 70)], fill=c(GOLD))
    elif kind == "brand":
        y = payload + dy
        f = F(BOLD, 64); s = "Be4TradingForex.com"; w = d.textlength(s, font=f)
        d.rounded_rectangle([(W - w) / 2 - 50, y - 20, (W + w) / 2 + 50, y + 100], 50, fill=c(GOLD))
        centered(d, y, s, f, c(BG1))
    img.alpha_composite(layer)

def frame(t):
    if BGIMG:  # slow vertical drift over the whole Reel
        off = int((BGSRC.height - H) * (t / DURATION)) if BGSRC.height > H else 0
        img = Image.blend(base, BGSRC.crop((0, off, W, off + H)), BG_ALPHA).convert("RGBA")
        img.alpha_composite(TEXT_BAND)  # soft dark band behind the text so chart lines never cross words
    else:
        img = base.convert("RGBA")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, int(W * t / DURATION), 12], fill=GOLD)
    d.text((60, 120), "Be4TradingForex", font=F(BOLD, 40), fill=MUTED)
    for s0, s1, els in SCENES:
        last = s1 == DURATION
        if not (s0 <= t < s1 or (last and t >= s0)): continue
        lt = t - s0
        out = 1.0 if last else ease((s1 - t) / 0.35)
        for at, kind, payload in els:
            p = ease((lt - at) / 0.45)
            if p > 0: draw_el(img, kind, payload, p * out, int((1 - p) * 60))
    return img.convert("RGB")

cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
       "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
       "-c:a", "aac", "-shortest", "-movflags", "+faststart", OUT]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
for i in range(int(DURATION * FPS)):
    p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait()

# contact sheet: one still near the end of each scene
sheet = Image.new("RGB", (370 * len(SCENES), 640), "white")
for i, (s0, s1, _) in enumerate(SCENES):
    sheet.paste(frame(s1 - 0.5).resize((360, 640)), (i * 370, 0))
sheet.save(OUT.rsplit(".", 1)[0] + "_contact.png")
print("done", p.returncode, f"{DURATION:.1f}s")
