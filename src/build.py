#!/usr/bin/env python3
"""Mogamii合同会社 コーポレートサイト 静的サイトビルダー

文章（pages.py と content/）と、画像（assets/img/）、動き（assets/js/）から public/ を作る。
使い方: python3 src/build.py            本番用（検索エンジンに載せる）
        python3 src/build.py --preview  確認用（検索エンジンに載せない）

- ビルドのたびに public/ を空にしてから作る。public/ に直接ファイルを置かない。
- 外部ライブラリは使わない。作られるページも、外部のスクリプト・書体・画像・解析タグを読み込まない（CSPでも止めている）。
- 書体は src/assets/fonts/ に置いた、サイトで使う文字だけに絞ったもの。
  文章を変えたら python3 src/subset_fonts.py を実行する（fonttools と brotli が必要）。
- 画像は src/assets/img/ の AVIF（大きさちがい）と JPEG。一覧は index.json（art/export.py が作る）。
"""
import base64
import hashlib
import html
import json
import pathlib
import re
import shutil
import sys

import pages
from markdown import md
from phrase import article, line, phrase

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
ASSETS = SRC / "assets"
OUT = ROOT / "public"
PREVIEW = "--preview" in sys.argv

SITE = pages.SITE
CORP = pages.CORP
EMAIL = pages.EMAIL
E = lambda s: html.escape(s, quote=True)


def digest(*paths):
    """版の番号（変えたときだけ読みなおしてもらう）"""
    h = hashlib.sha256()
    for p in paths:
        h.update(p.read_bytes())
    return h.hexdigest()[:8]


# ---------------------------------------------------------------- 画像
IMG = json.loads((ASSETS / "img" / "index.json").read_text(encoding="utf-8"))
_v = {f.name: digest(f) for f in (ASSETS / "img").iterdir() if f.suffix in (".avif", ".jpg")}
src = lambda file: f"/assets/img/{file}?v={_v[file]}"
srcset = lambda name: ", ".join(f"{src(f'{name}-{w}.avif')} {w}w" for w in IMG[name]["widths"])


def pic(name, alt, sizes="100vw", eager=False, cls=""):
    """AVIF と、AVIF が読めないブラウザのための JPEG"""
    d = IMG[name]
    load = ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'
    return (f'<picture{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}><source type="image/avif" srcset="{srcset(name)}" sizes="{sizes}">'
            f'<img src="{src(name + ".jpg")}" width="{d["w"]}" height="{d["h"]}" alt="{E(alt)}"{load}></picture>')


# ---------------------------------------------------------------- ロゴ
_logo = json.loads((SRC / "brand" / "logo.json").read_text(encoding="utf-8"))


def logo_svg(cls="logo__svg"):
    """社名の最後の i 2つの点を、目にしたロゴ。黒い丸が、カーソルのほうを見る。"""
    vb = " ".join(str(v) for v in _logo["viewBox"])
    eyes = ""
    for x, y, w, h in _logo["eyes"]:
        eyes += (f'<g class="eye"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffc917"/>'
                 f'<circle class="pupil" cx="{x + w / 2:.1f}" cy="{y + h / 2:.1f}" r="{h * .28:.1f}" fill="#1b1e24"/></g>')
    return (f'<svg class="{cls}" viewBox="{vb}" role="img" aria-label="{CORP}" focusable="false">'
            f'<path d="{_logo["d"]}" fill="currentColor"/>{eyes}</svg>')


FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><clipPath id="r"><rect width="64" height="64" rx="13"/></clipPath>'
           '<g clip-path="url(#r)"><rect width="64" height="64" fill="#ffc917"/><rect x="30.5" width="3" height="64" fill="#1b1e24"/>'
           '<circle cx="16" cy="32" r="9.5" fill="#1b1e24"/><circle cx="48" cy="32" r="9.5" fill="#1b1e24"/></g></svg>\n')

# ---------------------------------------------------------------- <head>
BOOT = "document.documentElement.classList.add('js')"   # JavaScriptが使えるときだけ出すもののため
BOOT_HASH = "sha256-" + base64.b64encode(hashlib.sha256(BOOT.encode()).digest()).decode()
CSP = ("default-src 'none'; script-src 'self' '" + BOOT_HASH + "'; style-src 'self'; img-src 'self' data:; connect-src 'self'; "
       "font-src 'self'; base-uri 'none'; form-action 'none'")


def head(p, ver):
    path = "" if p["file"] == "index.html" else p["file"]
    canon = f"{SITE}/{path}"
    home = p["file"] == "index.html"
    robots = ""
    if PREVIEW:
        no = "noindex, nofollow, noarchive, nosnippet, noimageindex"
        robots = f'<meta name="robots" content="{no}">\n<meta name="googlebot" content="{no}">\n'
    elif p.get("noindex"):
        robots = '<meta name="robots" content="noindex">\n'
    ld = ""
    if home:
        data = {"@context": "https://schema.org", "@type": "Organization", "name": CORP, "alternateName": "Mogamii",
                "url": f"{SITE}/", "logo": f"{SITE}/apple-touch-icon.png", "email": EMAIL,
                "foundingDate": pages.FOUNDED_ISO, "description": p["desc"],
                "address": {"@type": "PostalAddress", "addressCountry": "JP", "addressRegion": "神奈川県", "addressLocality": "横浜市"}}
        ld = f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>\n'
    # 積み木の絵があるページだけ、絵を動かすスクリプトも読む
    mods = ["site.js"] if p.get("plain") else ["site.js", "blocks.js", "forms.js", "stage.js", "scene.js"]
    pre = "".join(f'<link rel="modulepreload" href="/assets/js/{m}?v={ver["js"]}">\n' for m in mods)
    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>{E(p["title"])}</title>
<meta name="description" content="{E(p["desc"])}">
{robots}<link rel="canonical" href="{canon}">
<meta property="og:title" content="{E(p["title"])}">
<meta property="og:description" content="{E(p["desc"])}">
<meta property="og:type" content="{"website" if home else "article"}">
<meta property="og:url" content="{canon}">
<meta property="og:site_name" content="{CORP}">
<meta property="og:locale" content="ja_JP">
<meta property="og:image" content="{SITE}/assets/ogp.jpg?v={ver["ogp"]}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="マーケティングとクリエイティブの会社です。Mogamii合同会社。積み木でつくった広告。">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{"#ffc917" if p.get("yellow") else "#eef1f3"}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script>{BOOT}</script>
<link rel="preload" href="/assets/fonts/line-seed-jp-700.woff2?v={ver["font"]}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/zen-kaku-gothic-new-500.woff2?v={ver["font"]}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css?v={ver["css"]}">
{pre}<script type="module" src="/assets/js/{mods[-1]}?v={ver["js"]}"></script>
{ld}</head>"""


# ---------------------------------------------------------------- 頭と足もと
NAV = [("事業内容", "/services.html"), ("会社概要", "/company.html"), ("お問い合わせ", "/contact.html")]


def bar(file):
    here = "/" + ("" if file == "index.html" else file)
    li = lambda label, url: f'<li><a href="{url}"{" aria-current=page" if url == here else ""}{" class=bar__cta" if url == "/contact.html" else ""}>{label}</a></li>'
    lis = "".join(li(*n) for n in NAV)
    return f"""<header class="bar" id="bar">
  <a class="logo" href="/">{logo_svg()}</a>
  <nav class="bar__nav" aria-label="メインメニュー"><ul>{lis}</ul></nav>
  <details class="menu" id="menu"><summary>メニュー</summary><nav aria-label="メニュー"><ul>{lis}</ul></nav></details>
</header>"""


def footer():
    links = [("トップ", "/")] + NAV + [("プライバシーポリシー", "/privacy.html"), ("広告掲載について・免責事項", "/disclaimer.html")]
    lis = "".join(f'<li><a href="{u}">{t}</a></li>' for t, u in links)
    return f"""<footer class="foot">
  <div class="in foot__in">
    <a class="logo logo--foot" href="/">{logo_svg()}</a>
    <nav aria-label="フッターメニュー"><ul class="foot__nav">{lis}</ul></nav>
    <p class="foot__pr"><span class="pr">PR</span>{line(pages.AD_NOTICE)}<a href="/disclaimer.html#ad">広告掲載について</a></p>
    <p class="foot__c"><small>© {CORP}</small></p>
  </div>
</footer>"""


def document(p, main_html, ver):
    cls = "home" if p["file"] == "index.html" else ("sub sub--y" if p.get("yellow") else "sub")
    return f"""{head(p, ver)}
<body class="{cls}">
<a class="skip" href="#main">本文へ移動</a>
{bar(p["file"])}
<main id="main">
{main_html}
</main>
{footer()}
</body>
</html>
"""


# ---------------------------------------------------------------- 書き出し
def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets" / "js").mkdir(parents=True)

    js = sorted((ASSETS / "js").glob("*.js"))
    fonts = sorted((ASSETS / "fonts").glob("*.woff2"))
    ver = {"css": digest(ASSETS / "style.css", *fonts), "js": digest(*js), "font": digest(*fonts) if fonts else "0", "ogp": digest(ASSETS / "ogp.jpg")}
    for f in js:  # 読みこみ先にも同じ版の番号を付けて、新旧が混ざらないようにする
        t = re.sub(r"(from|import)(\s*\(?\s*)'(\./[\w-]+\.js)'", rf"\1\2'\3?v={ver['js']}'", f.read_text(encoding="utf-8"))
        (OUT / "assets" / "js" / f.name).write_text(t, encoding="utf-8")
    css = (ASSETS / "style.css").read_text(encoding="utf-8")
    (OUT / "assets" / "style.css").write_text(re.sub(r"(fonts/[\w-]+\.woff2)", rf"\1?v={ver['font']}", css), encoding="utf-8")
    shutil.copytree(ASSETS / "fonts", OUT / "assets" / "fonts", ignore=shutil.ignore_patterns(".*"))
    shutil.copytree(ASSETS / "img", OUT / "assets" / "img", ignore=shutil.ignore_patterns(".*", "index.json"))
    shutil.copy2(ASSETS / "ogp.jpg", OUT / "assets" / "ogp.jpg")
    for f in (ASSETS / "root").iterdir():
        if not f.name.startswith("."):
            shutil.copy2(f, OUT / f.name)
    (OUT / "favicon.svg").write_text(FAVICON, encoding="utf-8")

    ctx = dict(pic=pic, logo=logo_svg, md=lambda name, long=True: article(md((SRC / "content" / "pages" / name).read_text(encoding="utf-8")), long))
    for p in pages.PAGES:
        (OUT / p["file"]).write_text(phrase(document(p, p["main"](ctx), ver)), encoding="utf-8")

    urls = "".join(f"<url><loc>{SITE}/{'' if p['file'] == 'index.html' else p['file']}</loc><lastmod>{pages.TODAY}</lastmod></url>"
                   for p in pages.PAGES if not p.get("noindex"))
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(
        "User-agent: *\nDisallow: /\n" if PREVIEW else f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"public/ を作りました（{'確認用' if PREVIEW else '本番用'}、{len(pages.PAGES)}ページ、{size / 1024:,.0f}KB、版 {ver}）")


if __name__ == "__main__":
    main()
