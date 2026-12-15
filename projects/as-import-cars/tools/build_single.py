"""Bundle the whole site into ONE self-contained HTML file for sending.

The result opens with a double click, offline, from a messenger or e-mail
attachment: styles, scripts, fonts and photos are embedded, and the
«Источники фотографий» and «Политика конфиденциальности» pages (plus the font
and library licences) open as in-page panels instead of separate files.

    python3 tools/build_single.py [out.html]      # default: AS-Import-Sales-Cars.html next to index.html

Needs Python 3.8+ and Pillow (for the small thumbnails on the credits panel).
The regular multi-file site (index.html + assets/) is still what goes on hosting.
"""
import base64, io, os, re, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARS = os.path.join(ROOT, "assets", "img", "cars")
MIME = {".webp": "image/webp", ".jpg": "image/jpeg", ".png": "image/png", ".svg": "image/svg+xml", ".woff2": "font/woff2"}


def read(rel, mode="r"):
    with open(os.path.join(ROOT, rel), mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f:
        return f.read()


def data_uri(rel):
    return "data:%s;base64,%s" % (MIME[os.path.splitext(rel)[1]], base64.b64encode(read(rel, "rb")).decode())


def best_webp(src):
    """assets/img/cars/<slot>-<w>.jpg -> data URI of the widest <slot>-*.webp."""
    slot = re.match(r"assets/img/cars/(.+)-\d+\.(?:jpg|webp)$", src).group(1)
    widths = [int(m.group(1)) for f in os.listdir(CARS) for m in [re.match(re.escape(slot) + r"-(\d+)\.webp$", f)] if m]
    return data_uri("assets/img/cars/%s-%d.webp" % (slot, max(widths)))


def thumb(src, width=420):
    im = Image.open(os.path.join(ROOT, src)).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=74, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def inline_script(code):
    return "<script>\n" + re.sub(r"</(script)", r"<\\/\1", code, flags=re.I).replace("<!--", "<\\!--") + "\n</script>"


def doc_main(page):
    """Inner HTML of <main class="page"> of a sub-page."""
    html = read(page)
    m = re.search(r'<main id="main" class="page">(.*?)</main>', html, re.S)
    return m.group(1).strip("\n")


def panel(pid, title_id, inner):
    inner = inner.replace("<h1", '<h1 id="%s" tabindex="-1"' % title_id, 1)
    inner = re.sub(r'href="index\.html#([\w-]+)"', r'href="#\1" data-doc-close', inner)
    inner = inner.replace('href="index.html"', 'href="#main" data-doc-close')
    return (
        '<div class="sf-doc" id="%s" role="dialog" aria-modal="true" aria-labelledby="%s" hidden data-lenis-prevent>\n'
        '  <div class="sf-doc__bar"><a class="btn btn--ghost btn--sm" href="#main" data-doc-close>'
        '<span class="btn__label"><span data-text="Вернуться на сайт">Вернуться на сайт</span></span>'
        '<span class="btn__icon"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12H4M10 6l-6 6 6 6"/></svg></span></a></div>\n'
        '  <div class="page">\n%s\n  </div>\n</div>\n' % (pid, title_id, inner)
    )


def licence_panel(pid, name, rel):
    text = read(rel).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return panel(pid, pid + "-title", '  <div class="container">\n    <p class="eyebrow">Лицензия</p>\n'
                 '    <h1 style="margin-top:28px">%s</h1>\n    <pre class="sf-licence">%s</pre>\n  </div>' % (name, text))


SF_CSS = """
/* ---- single-file build: in-page document panels ---- */
.sf-doc { position: fixed; inset: 0; z-index: 300; overflow-y: auto; overscroll-behavior: contain; -webkit-overflow-scrolling: touch; background: var(--bg); color: var(--fg); }
.sf-doc[hidden] { display: none; }
.sf-doc:target { display: block; }
.sf-doc__bar { position: sticky; top: 0; z-index: 2; display: flex; justify-content: flex-end; padding: 16px var(--pad); background: linear-gradient(180deg, var(--bg) 62%, rgba(21, 21, 24, 0)); }
.sf-doc .page { padding-top: clamp(8px, 3vw, 40px); }
.sf-doc h1:focus { outline: none; }
.sf-licence { white-space: pre-wrap; font: .86rem/1.6 ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; color: var(--fg-2); max-width: 80ch; }
html.sf-lock, html.sf-lock body { overflow: hidden; }
"""

SF_JS = """
(function () {
  var d = document, root = d.documentElement, open = null, opener = null;
  function show(id, from) {
    var el = d.getElementById(id); if (!el) return;
    if (open && open !== el) open.hidden = true; else if (!open) opener = from || d.activeElement;
    el.hidden = false; el.scrollTop = 0; open = el;
    root.classList.add('sf-lock'); if (window.__lenis) window.__lenis.stop();
    var h = el.querySelector('h1'); if (h) h.focus({ preventScroll: true });
  }
  function hide() {
    if (!open) return; open.hidden = true; open = null;
    root.classList.remove('sf-lock'); if (window.__lenis) window.__lenis.start();
    if (opener && opener.focus) opener.focus({ preventScroll: true });
  }
  d.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#doc-"]');
    if (a) { e.preventDefault(); e.stopPropagation(); show(a.getAttribute('href').slice(1), a); return; }
    var c = e.target.closest('[data-doc-close]');
    if (!c) return;
    hide();
    /* "back to the site" just closes; a link to a section closes and lets the site scroll there */
    if (c.getAttribute('href') === '#main') { e.preventDefault(); e.stopPropagation(); }
  }, true);
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && open) hide(); });
})();
"""


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "AS-Import-Sales-Cars.html")
    html = read("index.html")

    # Head: drop things that only make sense on a web server.
    html = re.sub(r"<script>\s*/\* Font preloads only over http.*?</script>\n", "", html, flags=re.S)
    html = re.sub(r'<link rel="preload" as="image"[^>]*>\n', "", html)
    html = re.sub(r'<meta property="og:image"[^>]*>\n', "", html)
    html = re.sub(r'<link rel="apple-touch-icon"[^>]*>\n', "", html)
    html = html.replace('href="assets/img/favicon.png"', 'href="%s"' % data_uri("assets/img/favicon.png"))

    # Styles with fonts embedded.
    css = read("assets/css/style.css")
    css = re.sub(r'url\("\.\./fonts/([^"]+)"\)', lambda m: 'url("%s")' % data_uri("assets/fonts/" + m.group(1)), css)
    html = html.replace('<link rel="stylesheet" href="assets/css/style.css">', "<style>\n" + css + SF_CSS + "</style>")

    # Scripts: deferred files become inline scripts at the end of <body>, same order.
    srcs = re.findall(r'<script src="([^"]+)" defer></script>\n', html)
    html = re.sub(r'<script src="[^"]+" defer></script>\n', "", html)
    scripts = "\n".join(inline_script(read(s)) for s in srcs) + "\n" + inline_script(SF_JS.strip())

    # Photos: one embedded WebP per <picture> (the widest one built).
    def picture(m):
        img = re.search(r"<img[^>]*>", m.group(0)).group(0)
        src = re.search(r'\ssrc="([^"]+)"', img).group(1)
        img = re.sub(r'\s(?:srcset|sizes)="[^"]*"', "", img).replace('src="%s"' % src, 'src="%s"' % best_webp(src))
        return "<picture>" + img + "</picture>"
    html = re.sub(r"<picture>.*?</picture>", picture, html, flags=re.S)
    logo = data_uri("assets/img/logo.svg")
    html = html.replace('src="assets/img/logo.svg"', 'src="%s"' % logo)

    # Sub-pages become in-page panels.
    html = html.replace('href="privacy.html" target="_blank" rel="noopener"', 'href="#doc-privacy"')
    html = html.replace('href="privacy.html"', 'href="#doc-privacy"').replace('href="credits.html"', 'href="#doc-credits"')
    credits = doc_main("credits.html")
    credits = re.sub(r'src="(assets/img/cars/[^"]+)"', lambda m: 'src="%s"' % thumb(m.group(1)), credits)
    credits = credits.replace('href="assets/fonts/LICENSE-Manrope.txt"', 'href="#doc-lic-manrope"')
    credits = credits.replace('href="assets/fonts/LICENSE-CormorantGaramond.txt"', 'href="#doc-lic-cormorant"')
    credits = credits.replace('href="assets/vendor/LICENSE-lenis.txt"', 'href="#doc-lic-lenis"')
    privacy = doc_main("privacy.html").replace('href="credits.html"', 'href="#doc-credits"')
    panels = (panel("doc-credits", "doc-credits-title", credits) + panel("doc-privacy", "doc-privacy-title", privacy)
              + licence_panel("doc-lic-manrope", "Manrope — SIL Open Font License 1.1", "assets/fonts/LICENSE-Manrope.txt")
              + licence_panel("doc-lic-cormorant", "Cormorant Garamond — SIL Open Font License 1.1", "assets/fonts/LICENSE-CormorantGaramond.txt")
              + licence_panel("doc-lic-lenis", "Lenis — MIT License", "assets/vendor/LICENSE-lenis.txt"))

    html = html.replace("</body>", panels + scripts + "\n</body>", 1)

    left = sorted(set(re.findall(r'(?:src|href)="((?:assets/|[a-z]+\.html)[^"]*)"', html)))
    if left:
        sys.exit("still pointing at separate files: %s" % left)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("%s  %.1f MB" % (out, os.path.getsize(out) / 1e6))


if __name__ == "__main__":
    main()
