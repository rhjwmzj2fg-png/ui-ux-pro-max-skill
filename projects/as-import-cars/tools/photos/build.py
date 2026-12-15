"""Photo pipeline for the AS-Import&Sales Cars site.

Downloads the chosen photos (free licences: CC0, CC BY, CC BY-SA; Flickr or
Wikimedia Commons, see selection.json),
crops and colour-grades them the same way, writes the responsive WebP/JPEG files
the site expects, fills the photo credits on index.html and regenerates credits.html.

Needs Python 3.8+ and Pillow (pip install pillow). Run from anywhere:

    python3 tools/photos/build.py sheet            # contact sheets of all candidates -> tools/photos/.cache/sheets/
    python3 tools/photos/build.py build            # download + process the picked photo of every slot
    python3 tools/photos/build.py build bmw-x5 --pick bmw-x5=2 --focus bmw-x5=0.45,0.6
    python3 tools/photos/build.py page             # only regenerate credits.html / inline credits

--pick and --focus are saved back into selection.json, so a later plain `build` keeps them.
Focus is the crop anchor: 0,0 keeps the top-left, 1,1 the bottom-right, 0.5,0.5 the centre.
"""
import argparse
import hashlib
import html
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
except ImportError:  # pragma: no cover
    sys.exit("Pillow is required: pip install pillow")

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(os.path.dirname(HERE))
SELECTION = os.path.join(HERE, "selection.json")
CREDITS = os.path.join(HERE, "credits.json")
CACHE = os.path.join(HERE, ".cache")
OUT = os.path.join(SITE, "assets", "img", "cars")
UA = "AS-Import-Site-PhotoBuild/1.0 (static site build; one-off download of credited CC images) python-urllib"
PAUSE = 2.5  # seconds between requests: be polite to the photo hosts

NAMES = {
    "hero": "Главный экран: BMW i7", "band": "Фото-пауза между разделами", "vw-multivan": "Volkswagen Multivan",
    "mercedes-e": "Mercedes-Benz E-Класс", "bmw-x5": "BMW X5", "kia-carnival": "Kia Carnival",
    "hyundai-elantra": "Hyundai Elantra", "genesis-gv70": "Genesis GV70", "zeekr-001": "Zeekr 001",
    "byd-han": "BYD Han", "voyah-free": "Voyah Free",
    "bg-cars": "Фон раздела «Примеры»: салон Genesis GV70", "bg-invite": "Фон блока отзывов: BMW 4 серии, кабриолет",
    "bg-request": "Фон раздела заявки: Genesis GV70 в дороге",
}
SOURCES = {"flickr": "Flickr", "commons": "Wikimedia Commons"}
SIZES = {"hero": [1024, 1600, 2400], "band": [1024, 1600, 2400],
         "bg-cars": [640, 1024], "bg-invite": [640, 1024], "bg-request": [640, 1024]}
DEFAULT_SIZES = [640, 1024, 1600]


# ---------------------------------------------------------------- download
def thumb_url(original, width):
    """Standard Wikimedia thumbnail URL for an upload.wikimedia.org original."""
    m = re.match(r"(https://upload\.wikimedia\.org/wikipedia/commons)/(\w/\w\w)/(.+)$", original)
    if not m:
        return original
    base, path, name = m.groups()
    return "%s/thumb/%s/%s/%dpx-%s" % (base, path, name, width, name)


def fetch(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 4000:
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if not (data[:2] == b"\xff\xd8" or data[:4] == b"\x89PNG"):
                raise RuntimeError("response is not an image (%d bytes)" % len(data))
            with open(dest, "wb") as f:
                f.write(data)
            time.sleep(PAUSE)
            return dest
        except urllib.error.HTTPError as e:
            if e.code == 429:  # the host asks us to back off: stop rather than hammer it
                sys.exit("The photo host answered 429 for %s\nWikimedia rate-limits some networks (robot policy). "
                         "Try again later or from another network; finished files are kept." % url)
            raise
        except (urllib.error.URLError, RuntimeError) as e:
            print("  retry:", e, file=sys.stderr)
            time.sleep(10 * (attempt + 1))
    sys.exit("The photo host keeps refusing %s\nTry again later "
             "or from another network." % url)


def source(c, want):
    """Commons: the smallest standard thumbnail at least `want` px wide. Flickr: the given file."""
    if c.get("source") == "flickr" or c["width"] <= want:
        return c["original"], "orig"
    return thumb_url(c["original"], want), str(want)


# ---------------------------------------------------------------- image ops
def ratio(aspect):
    a, b = aspect.split(":")
    return float(a) / float(b)


def crop(im, r, fx, fy):
    W, H = im.size
    if W / H > r:
        nw = round(H * r)
        x = round((W - nw) * fx)
        return im.crop((x, 0, x + nw, H))
    nh = round(W / r)
    y = round((H - nh) * fy)
    return im.crop((0, y, W, y + nh))


def grade(im):
    """One quiet grade for every photo, so the set reads as one series on the dark site."""
    im = ImageEnhance.Color(im).enhance(0.86)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    return ImageEnhance.Brightness(im).enhance(0.96)


def process(slug, slot, credits):
    c = slot["candidates"][slot.get("pick", 0)]
    hero = slug == "hero"
    url, tag = source(c, 3840 if hero else 1920)
    ext = os.path.splitext(urllib.parse.unquote(url))[1].lower() or ".jpg"
    key = hashlib.sha1(url.encode("utf-8")).hexdigest()[:10]  # keyed by URL, so a new pick never reuses a stale file
    raw = fetch(url, os.path.join(CACHE, "raw", "%s-%s-%s%s" % (slug, key, tag, ext)))
    im = Image.open(raw)
    im.load()
    im = im.convert("RGB")
    r = ratio(slot.get("aspect", "4:3"))
    fx, fy = slot.get("focus", [0.5, 0.5])
    im = grade(crop(im, r, fx, fy))
    os.makedirs(OUT, exist_ok=True)
    widths = {}
    for label in SIZES.get(slug, DEFAULT_SIZES):
        base = os.path.join(OUT, "%s-%d" % (slug, label))
        w = min(label, im.width)
        if widths and w <= max(widths.values()):  # never upscale: drop sizes the source cannot fill
            for ext in (".jpg", ".webp"):
                if os.path.exists(base + ext):
                    os.remove(base + ext)
            continue
        out = im.resize((w, round(w / r)), Image.LANCZOS)
        if w <= 1024:
            out = out.filter(ImageFilter.UnsharpMask(radius=0.8, percent=40, threshold=2))
        out.save(base + ".jpg", quality=84, optimize=True, progressive=True)
        out.save(base + ".webp", quality=82, method=6)
        widths[str(label)] = w
    credits[slug] = {k: c.get(k, "") for k in ("file", "page", "artist", "license", "license_url")}
    credits[slug]["source"] = SOURCES.get(c.get("source", "commons"), "Wikimedia Commons")
    credits[slug]["widths"] = widths
    print("  %-16s %s (%s)" % (slug, c["file"], c["license"]))


# ---------------------------------------------------------------- contact sheets
def sheets(sel):
    from PIL import ImageFont  # noqa: F401  (default bitmap font is enough)
    os.makedirs(os.path.join(CACHE, "sheets"), exist_ok=True)
    tw, th = 330, 220
    for slug, slot in sel.items():
        cands = slot["candidates"]
        sheet = Image.new("RGB", (tw * len(cands), th + 18), (24, 24, 26))
        d = ImageDraw.Draw(sheet)
        for i, c in enumerate(cands):
            url, tag = source(c, 330)
            key = hashlib.sha1(url.encode("utf-8")).hexdigest()[:10]
            raw = fetch(url, os.path.join(CACHE, "thumbs", "%s-%s.jpg" % (slug, key)))
            im = Image.open(raw).convert("RGB")
            im.thumbnail((tw, th))
            sheet.paste(im, (i * tw + (tw - im.width) // 2, (th - im.height) // 2))
            d.text((i * tw + 6, th + 3), "#%d %s" % (i, c["license"]), fill=(230, 200, 120))
        path = os.path.join(CACHE, "sheets", slug + ".jpg")
        sheet.save(path, quality=85)
        print("  sheet", path)


# ---------------------------------------------------------------- credits
def esc(s):
    return html.escape(s or "", quote=True)


def short(a, n=48):
    a = " ".join((a or "").split())
    return a if len(a) <= n else a[: n - 2].rstrip() + "…"


def lic_link(c):
    if c.get("license_url"):
        return '<a href="%s" target="_blank" rel="noopener license">%s</a>' % (esc(c["license_url"]), esc(c["license"]))
    return esc(c["license"])


def inline_credit(c):
    return 'Фото: <a href="%s" target="_blank" rel="noopener">%s</a> · %s · %s' % (
        esc(c["page"]), esc(short(c["artist"])), lic_link(c), esc(c.get("source", "Wikimedia Commons")))


def fix_srcsets(s, credits):
    """Rewrite srcset/imagesrcset for every built slot from the widths really written."""
    def rep_attr(m):
        attr, val = m.group(1), m.group(2)
        mm = re.search(r"assets/img/cars/([a-z0-9-]+)-\d+\.(webp|jpg)", val)
        if not mm or mm.group(1) not in credits or not credits[mm.group(1)].get("widths"):
            return m.group(0)
        slug, ext = mm.group(1), mm.group(2)
        ws = credits[slug]["widths"]
        return '%s="%s"' % (attr, ", ".join("assets/img/cars/%s-%s.%s %dw" % (slug, k, ext, v) for k, v in ws.items()))
    s = re.sub(r'(srcset|imagesrcset)="([^"]*)"', rep_attr, s)

    def rep_src(m):  # src / href must name a file that exists
        slug, label, ext = m.group(2), m.group(3), m.group(4)
        ws = credits.get(slug, {}).get("widths")
        if not ws or label in ws:
            return m.group(0)
        best = max((k for k in ws if int(k) <= int(label)), key=int, default=min(ws, key=int))
        return "%sassets/img/cars/%s-%s.%s" % (m.group(1), slug, best, ext)
    return re.sub(r'((?:src|href)=")assets/img/cars/([a-z0-9-]+)-(\d+)\.(webp|jpg)', rep_src, s)


def fill_inline(credits):
    p = os.path.join(SITE, "index.html")
    s = open(p, encoding="utf-8").read()

    def rep(m):
        c = credits.get(m.group(2))
        return m.group(1) + (inline_credit(c) if c else "") + m.group(3)

    s = re.sub(r'(<p class="car__credit" data-credit="([a-z0-9-]+)">)(?:.*?)(</p>)', rep, s, flags=re.S)
    s = fix_srcsets(s, credits)
    open(p, "w", encoding="utf-8").write(s)


FONTS_AND_CODE = [
    ("Manrope", "The Manrope Project Authors", "SIL Open Font License 1.1", "assets/fonts/LICENSE-Manrope.txt"),
    ("Cormorant Garamond", "The Cormorant Project Authors", "SIL Open Font License 1.1", "assets/fonts/LICENSE-CormorantGaramond.txt"),
    ("GSAP, ScrollTrigger, SplitText", "GreenSock", "GSAP Standard License (no charge)", "https://gsap.com/standard-license"),
    ("Lenis", "darkroom.engineering", "MIT License", "assets/vendor/LICENSE-lenis.txt"),
]


def credits_page(credits):
    order = [k for k in NAMES if k in credits]
    cards = []
    for slug in order:
        c = credits[slug]
        thumb = "%s-%d.jpg" % (slug, SIZES.get(slug, DEFAULT_SIZES)[0])
        cards.append(
            '      <li class="credit">\n'
            '        <img src="assets/img/cars/%s" alt="%s" width="640" height="480" loading="lazy" decoding="async">\n'
            '        <div><b>%s</b><span>Автор: %s</span><span>Лицензия: %s</span>'
            '<a href="%s" target="_blank" rel="noopener">Исходный файл: %s</a></div>\n'
            "      </li>" % (thumb, esc(NAMES[slug]), esc(NAMES[slug]), esc(c["artist"]), lic_link(c), esc(c["page"]), esc(c["file"])))
    lics = sorted({credits[k]["license"].split(" ")[0] + (" " + credits[k]["license"].split(" ")[1] if credits[k]["license"].startswith("CC BY") else "")
                   for k in order}) if order else []
    sa = any("SA" in credits[k]["license"] for k in order)
    photos = (
        "    <p>Все фотографии автомобилей на сайте — реальные снимки, опубликованные авторами на&nbsp;%s "
        "под свободными лицензиями (%s). Автомобили на фото — примеры моделей для подбора, "
        "а&nbsp;не автомобили в&nbsp;наличии.</p>\n"
        "    <p>Для сайта снимки кадрированы и&nbsp;приведены к&nbsp;единой цветовой обработке (лёгкое снижение насыщенности "
        "и&nbsp;яркости).%s</p>\n    <ul class=\"credits\">\n%s\n    </ul>\n" % (
            " и&nbsp;".join(sorted({credits[k].get("source", "Wikimedia Commons") for k in order})),
            ", ".join(l.replace(" ", "&nbsp;") for l in lics),
            " Обработанные версии фотографий под лицензиями CC&nbsp;BY-SA распространяются на&nbsp;тех же условиях, что и&nbsp;оригиналы."
            if sa else "", "\n".join(cards))
        if cards else
        "    <p>Фотографии автомобилей добавляются: у&nbsp;каждого снимка здесь будут указаны автор, лицензия и&nbsp;исходный файл.</p>\n")
    rows = "\n".join(
        '      <li><b>%s</b> — %s · <a href="%s"%s>%s</a></li>' % (
            esc(n), esc(a), esc(u), "" if u.startswith("assets/") else ' target="_blank" rel="noopener"', esc(l))
        for n, a, l, u in FONTS_AND_CODE)
    return PAGE % {"photos": photos, "rows": rows}


PAGE = """<!doctype html>
<html lang="ru" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Источники фотографий — AS-Import&amp;Sales Cars</title>
<meta name="description" content="Авторы и лицензии фотографий, шрифтов и библиотек на сайте AS-Import&amp;Sales Cars.">
<meta name="theme-color" content="#0b0b0c">
<link rel="icon" href="assets/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="stylesheet" href="assets/css/style.css">
<script>document.documentElement.className = 'js';</script>
</head>
<body>
<a class="skip-link" href="#main">Перейти к содержанию</a>
<header class="site-header is-scrolled">
  <div class="header__inner">
    <a class="brand" href="index.html" aria-label="AS-Import&amp;Sales Cars — на главную"><img class="logo-mark" src="assets/img/logo.svg" alt="AS-Import&amp;Sales Cars" width="2172" height="724" decoding="async"></a>
    <div class="header__actions" style="margin-left:auto">
      <a class="btn btn--ghost btn--sm" href="index.html#cars">
        <span class="btn__label"><span data-text="К автомобилям">К автомобилям</span></span>
        <span class="btn__icon"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12H4M10 6l-6 6 6 6"/></svg></span>
      </a>
    </div>
  </div>
</header>
<main id="main" class="page">
  <div class="container">
    <p class="eyebrow">Документы</p>
    <h1 style="margin-top:28px">Источники фотографий</h1>
%(photos)s
    <h2>Шрифты и библиотеки</h2>
    <ul class="credits-list">
%(rows)s
    </ul>
  </div>
</main>
<footer class="footer" style="padding-top:0">
  <div class="container">
    <div class="footer-bottom">
      <p>© <span data-year>2026</span> AS-Import&amp;Sales Cars · <a href="tel:+79319635016">+7 (931) 963-50-16</a></p>
      <nav aria-label="Документы"><a href="index.html">На главную</a><a href="privacy.html">Политика конфиденциальности</a></nav>
    </div>
  </div>
</footer>
<script>document.querySelectorAll('[data-year]').forEach(function (e) { e.textContent = new Date().getFullYear(); });</script>
</body>
</html>
"""


def write_pages(credits):
    fill_inline(credits)
    with open(os.path.join(SITE, "credits.html"), "w", encoding="utf-8") as f:
        f.write(credits_page(credits))
    print("credits: %d photos credited, credits.html written" % len(credits))


# ---------------------------------------------------------------- cli
def kv(items, cast):
    out = {}
    for it in items or []:
        k, _, v = it.partition("=")
        out[k] = cast(v)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["sheet", "build", "page"])
    ap.add_argument("slugs", nargs="*", help="limit to these slots")
    ap.add_argument("--pick", action="append", help="slug=N  use candidate N for that slot")
    ap.add_argument("--focus", action="append", help="slug=fx,fy  crop anchor between 0 and 1")
    a = ap.parse_args()

    sel = json.load(open(SELECTION, encoding="utf-8"))
    changed = False
    for k, v in kv(a.pick, int).items():
        if not 0 <= v < len(sel[k]["candidates"]):
            sys.exit("%s has candidates 0..%d" % (k, len(sel[k]["candidates"]) - 1))
        sel[k]["pick"] = v
        changed = True
    for k, v in kv(a.focus, lambda s: [float(x) for x in s.split(",")]).items():
        sel[k]["focus"] = v
        changed = True
    if changed:
        with open(SELECTION, "w", encoding="utf-8") as f:
            json.dump(sel, f, ensure_ascii=False, indent=2)
            f.write("\n")
    todo = {k: v for k, v in sel.items() if not a.slugs or k in a.slugs}
    credits = json.load(open(CREDITS, encoding="utf-8")) if os.path.exists(CREDITS) else {}

    if a.cmd == "sheet":
        sheets(todo)
        return
    if a.cmd == "build":
        for slug, slot in todo.items():
            process(slug, slot, credits)
            with open(CREDITS, "w", encoding="utf-8") as f:
                json.dump(credits, f, ensure_ascii=False, indent=2)
                f.write("\n")
    write_pages(credits)


if __name__ == "__main__":
    main()
