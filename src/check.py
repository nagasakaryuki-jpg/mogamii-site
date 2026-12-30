#!/usr/bin/env python3
"""public/ を検査する。使い方: python3 src/check.py（確認用のビルドのときは --preview を付ける）

- 想定どおりのページだけがあり、内部リンク・アンカー・画像・書体・スクリプトの切れがないこと
- 外から読みこむものがないこと。スクリプトは自分のファイルと、CSPにハッシュを書いた1つだけ
- 外へつなぐ先がなく、CSPもそのとおりになっていること
- 画像に大きさと説明（alt）があり、AVIF・JPEG のファイルがそろっていること
- 積み木の絵の形と机の色が、スクリプト（forms.js）、CSS、敷く画像でそろっていること
- 住所の番地・電話番号・指定外のメールアドレス・使わない言葉が混ざっていないこと
- 折り返しの印が、画面に出る文字として残っていないこと
- 全ページのフッターに広告の表記があること
- 必須タグ、sitemap.xml、robots.txt、検索エンジン向けの設定
- 絞りこんだ書体に、画面に出る文字がそろっていること
"""
import base64
import hashlib
import html
import json
import pathlib
import re
import sys
import unicodedata
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

import pages as P
from chars import collect

SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent / "public"
PREVIEW = "--preview" in sys.argv
SITE = P.SITE + "/"
EMAIL, AREA = P.EMAIL, P.AREA
ALLOWED_EXTERNAL = set()

PAGES = ["index.html", "services.html", "company.html", "contact.html", "privacy.html", "disclaimer.html"]
EXPECTED_HTML = set(PAGES) | {"404.html"}
SITEMAP_URLS = {SITE + ("" if p == "index.html" else p) for p in PAGES}
AD_TEXT = "アフィリエイト広告が含まれる場合があります"
SEP = r"[-‐‑–—―ー－ ]"
FORBIDDEN = [
    # 所在地と連絡先（神奈川県横浜市と、メールアドレスまで）
    (r"(?<![\d.])(?:0\d{1,4}|\+81" + SEP + r"?\d{1,4})" + SEP + r"?[(（]?\d{1,4}[)）]?" + SEP + r"\d{3,4}(?!\d)", "電話番号らしき文字列がある"),
    (r"(?<![\d.])0\d{9,10}(?![\d.])", "電話番号らしき数字の並びがある"),
    (r"電話番号|\bTEL\b|\bFAX\b", "電話番号の項目がある"),
    (r"横浜市\s*[^\s<、。，．」）)]{1,6}区", "横浜市の区名以降の所在地がある"),
    (r"(?:鶴見|神奈川|保土[ケヶが]谷|磯子|金沢|港北|戸塚|港南|瀬谷|青葉|都筑|西|中|南|旭|緑|栄|泉)区", "横浜市の区名がある"),
    (r"\d+丁目|\d+番地|\d+番\d+号|(?<![\d-])\d{1,3}-\d{1,3}-\d{1,3}(?![\d-])", "番地らしき文字列がある"),
    (r"〒|(?<![\d-])\d{3}-\d{4}(?![\d-])", "郵便番号らしき文字列がある"),
]
WORDS = [
    (r"必ず|絶対|【要確認】|TODO", "使わない言葉がある"),
    (r"記事", "記事メディアの言い回し（記事）がある"),
    (r"架空|見本|通り雨", "架空の商品や見本の言い回しがある"),
    (r"部品でできて|その場で描いて|大切にしていること", "種明かしや、どの会社にも当てはまる心がけの言い回しがある"),
    (r"Google\s?広告|Yahoo!?\s?広告|Meta\s?広告", "広告の媒体をしぼった言い回しがある（デジタル広告全般を受ける）"),
]
# このほかの載せない言葉は、リポジトリの外の一覧から読む（1行に「正規表現<タブ>理由」）。一覧がなければ飛ばす
NG_LIST = SRC.parent.parent / "載せない言葉.txt"
if NG_LIST.exists():
    WORDS += [tuple(l.split("\t")) for l in NG_LIST.read_text(encoding="utf-8").splitlines() if "\t" in l]
REQUIRED_TEXT = {
    "privacy.html": ["取得する情報", "利用目的", "Cookie", "アクセス解析", "アフィリエイトプログラム", "第三者", "安全管理", "開示", "改定", EMAIL,
                     "制定日：2026年11月13日"],
    "disclaimer.html": ["アフィリエイトプログラムに参加しています", "景品表示法", "ステルスマーケティング", "2023年10月1日", "「PR」", "「広告」",
                        "掲載情報の正確性", "リンク先", "著作権"],
    "contact.html": [f'href="mailto:{EMAIL}"', "返信を差し控えることがあります", "営業"],
}
VISIBLE = {".html", ".xml", ".txt", ".svg"}


class Scan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.refs, self.tags, self.meta, self.links, self.bad, self.scripts = [], [], [], {}, [], [], []
        self.lang, self.title, self.open, self.imgs = None, "", None, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "meta":
            key = a.get("name") or a.get("property") or a.get("http-equiv")
            if key:
                self.meta[key] = a.get("content", "")
        if tag == "link":
            self.links.append(a)
        if tag == "script":
            self.scripts.append([a, ""])
        if tag == "img":
            self.imgs.append((tag, a))
        for key in ("srcset", "imagesrcset"):
            self.refs += [(tag, key, u.split()[0], a) for u in (a.get(key) or "").split(",") if u.strip()]
        self.open = tag if tag in ("script", "title") else self.open
        self.bad += [k for k in a if k.startswith("on") or k == "style"]
        for attr in ("href", "src", "poster", "action", "data", "formaction"):
            if a.get(attr):
                self.refs.append((tag, attr, a[attr], a))

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if tag == self.open:
            self.open = None

    def handle_data(self, data):
        if self.open == "title":
            self.title += data
        elif self.open == "script":
            self.scripts[-1][1] += data


def scan(path):
    s = Scan()
    s.feed(path.read_text(encoding="utf-8"))
    return s


def unmark(text):
    """phrase.py が書きこんだ、折り返しの印を取りのぞく"""
    old = None
    while old != text:
        old, text = text, re.sub(r'<span class="(?:nb|cl|ln)">((?:(?!</?span).)*)</span>', r"\1", text.replace("<wbr>", ""), flags=re.S)
    return text


def plain(text):
    """言葉を探すための文字列。SVGの座標とスクリプト、ファイルの版の印（?v=…）を除き、全角の英数字を半角にそろえる"""
    text = re.sub(r"<svg\b.*?</svg>|<script\b.*?</script>|\?v=[0-9a-f]+", " ", text, flags=re.S)
    return unicodedata.normalize("NFKC", html.unescape(unmark(text)))


def check_refs(p, s, parsed, errors, external):
    rel = p.name
    for tag, attr, url, a in s.refs:
        if tag == "link" and a.get("rel") == "canonical":
            continue
        parts = urlsplit(url)
        if parts.scheme in ("http", "https") or (not parts.scheme and parts.netloc):
            external.add(url)
            if tag != "a":
                errors.append(f"{rel}: 外部のものを読みこんでいる <{tag} {attr}> {url}")
            elif url not in ALLOWED_EXTERNAL:
                errors.append(f"{rel}: 許可していない外部リンク {url}")
            elif "noopener" not in (a.get("rel") or ""):
                errors.append(f"{rel}: 外部リンクに rel=noopener がない {url}")
            continue
        if parts.scheme == "mailto":
            if url != f"mailto:{EMAIL}":
                errors.append(f"{rel}: 想定外の mailto {url}")
            continue
        if parts.scheme:
            errors.append(f"{rel}: 想定外のスキーム {url}")
            continue
        path = unquote(parts.path)
        target = ROOT / path.lstrip("/") if path.startswith("/") else (p.parent / path if path else p)
        if target.is_dir():
            target = target / "index.html"
        if not target.exists():
            errors.append(f"{rel}: リンク切れ {url}")
        elif parts.fragment and target.suffix == ".html" and parts.fragment not in parsed[target.resolve()].ids:
            errors.append(f"{rel}: アンカー切れ {url}")


def check_page(p, s, errors):
    rel, text = p.name, unmark(p.read_text(encoding="utf-8"))
    ng = lambda m: errors.append(f"{rel}: {m}")
    # ---- 必須タグ
    if s.lang != "ja":
        ng("html lang が ja ではない")
    if not s.title.strip():
        ng("title がない")
    if s.tags.count("h1") != 1:
        ng(f"h1 が {s.tags.count('h1')} 個ある")
    for key in ("viewport", "description", "og:title", "og:description", "og:url", "og:type", "og:site_name", "og:image", "twitter:card"):
        if not s.meta.get(key):
            ng(f"meta {key} がない")
    canon = [l.get("href", "") for l in s.links if l.get("rel") == "canonical"]
    if canon != [SITE + ("" if rel == "index.html" else rel)] or s.meta.get("og:url") != canon[0]:
        ng(f"canonical / og:url が正しくない {canon}")
    og = s.meta.get("og:image", "")
    if not og.startswith(SITE) or not (ROOT / urlsplit(og).path.lstrip("/")).exists():
        ng(f"og:image が正しくない {og}")
    dup = {i for i in s.ids if s.ids.count(i) > 1}
    if dup:
        ng(f"同じ id が2つ以上ある {sorted(dup)}")
    # ---- 検索エンジン向けの設定
    noindex = "noindex" in s.meta.get("robots", "")
    if noindex != (PREVIEW or rel == "404.html"):
        ng("noindex の付き方が、本番用・確認用の区別と合っていない")
    # ---- スクリプトとCSP
    if {"iframe", "object", "embed", "style", "base"} & set(s.tags):
        ng("使わないタグがある（iframe / object / embed / style / base）")
    for tag, a in s.imgs:
        if not (a.get("alt") or a.get("aria-label") or "").strip() or not a.get("width") or not a.get("height"):
            ng(f"{tag} に説明か大きさがない {a.get('src') or a.get('poster')}")
    if s.bad:
        ng(f"インラインのスタイルやイベント属性がある {sorted(set(s.bad))}")
    hashes = []
    for a, code in s.scripts:
        if a.get("type") == "application/ld+json":
            json.loads(code)
        elif a.get("src"):
            if a.get("type") != "module" or not a["src"].startswith("/assets/js/"):
                ng(f"想定外のスクリプト {a}")
        else:
            hashes.append("'sha256-" + base64.b64encode(hashlib.sha256(code.encode()).digest()).decode() + "'")
    want = {"default-src": ["'none'"], "script-src": ["'self'"] + hashes, "style-src": ["'self'"], "img-src": ["'self'", "data:"],
            "connect-src": ["'self'"], "font-src": ["'self'"], "base-uri": ["'none'"], "form-action": ["'none'"]}
    csp = {d.split()[0]: d.split()[1:] for d in s.meta.get("Content-Security-Policy", "").split(";") if d.strip()}
    if csp != want or len(hashes) != 1:
        ng("CSP が想定と違う")
    # ---- 広告の表記と、共通メニュー
    foot = re.search(r'<p class="foot__pr">(.*?)</p>', text, re.S)
    if not foot or AD_TEXT not in foot.group(1) or '<span class="pr">PR</span>' not in foot.group(1) or "/disclaimer.html#ad" not in foot.group(1):
        ng("フッターに広告の表記がない")
    if f"© {P.CORP}" not in text:
        ng("コピーライトの表記がない")
    for page in PAGES:
        if f'href="/{"" if page == "index.html" else page}"' not in text:
            ng(f"{page} へのリンクがない")
    # ---- 所在地とメールアドレス
    for v in re.findall(r"所在地</(?:dt|th)>\s*<(?:dd|td)>(.*?)</(?:dd|td)>", text, re.S):
        if v.strip() != AREA:
            ng(f"所在地が「{AREA}」ではない（{v.strip()}）")
    for mail in set(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", plain(text))) - {EMAIL}:
        ng(f"想定外のメールアドレス {mail}")
    for must in REQUIRED_TEXT.get(rel, []):
        if must not in text:
            ng(f"「{must}」がない")
    # ---- 折り返しの印
    if "|" in re.sub(r"<[^>]+>", "", text[text.index("<main"):text.index("</main>")]):
        ng("原稿に書いた、折る場所の印（|）が残っている")
    if "<wbr><span>" in p.read_text(encoding="utf-8"):
        ng("見出しの行と行のあいだに、折り返しの印が入っている（空の行ができる）")


def check_assets(parsed, errors):
    for f in (ROOT / "assets" / "js").glob("*.js"):
        t = f.read_text(encoding="utf-8")
        for url in set(re.findall(r"https?://[^\s'\"`)]+", t)):
            if not url.startswith("http://www.w3.org/"):
                errors.append(f"{f.name}: 想定外の接続先 {url}")
        for name in re.findall(r"from '\./([\w-]+\.js)", t):
            if not (f.parent / name).exists():
                errors.append(f"{f.name}: 読みこむファイルがない {name}")
        if re.search(r"\beval\(|new Function|innerHTML\s*=\s*`", t):
            errors.append(f"{f.name}: 使わない書き方がある（eval など）")
        for pat, why in WORDS:
            hit = re.search(pat, t)
            if hit:
                errors.append(f"{f.name}: {why}（{hit.group(0)}）")
    css = (ROOT / "assets" / "style.css").read_text(encoding="utf-8")
    if "@import" in css:
        errors.append("style.css: @import がある")
    # トップページ専用の #id の指定が、ほかのページの見出しの目印に当たらないこと
    styled = set(re.findall(r"#([A-Za-z][\w-]*)", re.sub(r"\{[^{}]*\}", "{}", css)))
    for p, s in parsed.items():
        if p.name != "index.html" and styled & set(s.ids):
            errors.append(f"{p.name}: トップページ用のCSSと名前がぶつかる id {sorted(styled & set(s.ids))}")
    for url in re.findall(r"url\(\s*[\"']?([^\"')]+)", css):
        if not url.startswith("data:") and not (ROOT / "assets" / url.split("?")[0]).exists():
            errors.append(f"style.css: 参照先がない {url}")
    # ---- 書体に入っていない字がないか
    have = json.loads((SRC / "fonts" / "chars.json").read_text(encoding="utf-8"))
    for key, need in zip(("head", "body"), collect()):
        lack = "".join(sorted(set(need) - set(have[key])))
        if lack:
            errors.append(f"書体（{key}）に入っていない字がある: {lack} → subset_fonts.py を実行する")


def check_art(parsed, errors):
    """積み木の絵。形と机の色が forms.js にあり、敷く画像と、ページの背景の色がそろっていること"""
    js = (SRC / "assets" / "js" / "forms.js").read_text(encoding="utf-8")
    css = (SRC / "assets" / "style.css").read_text(encoding="utf-8")
    themes = dict(re.findall(r"^  (\w+): paint\('(#[0-9a-f]{6})'", js, re.M))
    forms = set(re.findall(r"^  (\w+)\(", js[js.index("export const FORMS"):], re.M))
    for name, color in themes.items():
        if f".g-{name}{{background:{color}}}" not in css:
            errors.append(f"机の色が、forms.js と style.css でちがう: {name} {color}")
    used = set()
    for p, s in parsed.items():
        text = p.read_text(encoding="utf-8")
        for form, theme in re.findall(r'data-form="(\w+)" data-theme="(\w+)"', text):
            if form not in forms or theme not in themes:
                errors.append(f"{p.name}: forms.js にない形か色 {form} / {theme}")
            if f"/assets/img/{form}-{theme}.jpg" not in text:
                errors.append(f"{p.name}: 敷く画像が、動く絵とちがう {form} / {theme}")
        for form in re.findall(r'<a [^>]*data-form="(\w+)"', text):
            if form not in forms:
                errors.append(f"{p.name}: forms.js にない形 {form}")
        used |= set(re.findall(r"/assets/img/([\w-]+)\.jpg", text))
    spare = set(json.loads((SRC / "assets" / "img" / "index.json").read_text(encoding="utf-8"))) - used
    if spare:
        errors.append(f"どのページでも使っていない画像がある {sorted(spare)}")


def main():
    errors, external = [], set()
    if not ROOT.is_dir():
        print("NG: public/ がありません。先に python3 src/build.py を実行してください。")
        return 1
    files = sorted(f for f in ROOT.rglob("*") if f.is_file())
    parsed = {p.resolve(): scan(p) for p in files if p.suffix == ".html"}
    found = {p.name for p in parsed}
    if found != EXPECTED_HTML:
        errors.append(f"ページの過不足: ない {sorted(EXPECTED_HTML - found)} / 余分 {sorted(found - EXPECTED_HTML)}")
    for f in files:
        if f.suffix in VISIBLE:
            text = plain(f.read_text(encoding="utf-8"))
            for pat, why in FORBIDDEN + WORDS:
                hit = re.search(pat, text)
                if hit:
                    errors.append(f"{f.relative_to(ROOT)}: {why}（{hit.group(0)}）")
    for p, s in parsed.items():
        check_page(p, s, errors)
        check_refs(p, s, parsed, errors, external)
    check_assets(parsed, errors)
    check_art(parsed, errors)
    # ---- sitemap.xml と robots.txt
    locs = re.findall(r"<loc>(.*?)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
    if sorted(locs) != sorted(SITEMAP_URLS):
        errors.append(f"sitemap.xml の中身が想定と違う {locs}")
    rb = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if PREVIEW != bool(re.search(r"^Disallow:\s*/\s*$", rb, re.M)) or (not PREVIEW and f"Sitemap: {SITE}sitemap.xml" not in rb):
        errors.append("robots.txt の中身が、本番用・確認用の区別と合っていない")
    size = {k: sum(f.stat().st_size for f in files if f.suffix == k) for k in (".js", ".css", ".woff2", ".avif", ".jpg")}
    print(f"{'確認用' if PREVIEW else '本番用'}のビルドを検査: {' '.join(sorted(found))}")
    print(f"ファイルの重さ（圧縮前、全ページの合計）: トップのHTML {(ROOT / 'index.html').stat().st_size // 1024}KB、" + "、".join(f"{k[1:]} {v // 1024}KB" for k, v in size.items()))
    print("外部リンク:", *(sorted(external) or ["なし"]))
    if not NG_LIST.exists():
        print(f"注意: {NG_LIST.name} が見つからないので、その言葉の検査は飛ばしました")
    for e in errors:
        print("NG:", e)
    print("結果:", "OK" if not errors else f"{len(errors)} 件の問題")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
