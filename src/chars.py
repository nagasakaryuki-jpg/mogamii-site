"""サイトに出てくる文字を集める（書体の絞りこみと、その検査で使う）。"""
import pathlib
import re
import string
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASCII = string.ascii_letters + string.digits + string.punctuation + " "
MARKS = "・「」『』（）、。：；！？〜ー…％＆＠×→—©"
VOID = {"meta", "link", "br", "wbr", "img", "source", "input", "hr", "path", "rect", "circle", "polygon"}
HEAD = {"mail", "next__p"}  # 見出しのほかに、style.css で見出しの書体を当てているもの


class Collector(HTMLParser):
    """本文の文字と、見出しの書体（h1〜h3 と HEAD）で出る文字を分けて集める"""

    def __init__(self):
        super().__init__()
        self.stack, self.body, self.head = [], set(), set()

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            big = tag in ("h1", "h2", "h3") or bool(HEAD & set((dict(attrs).get("class") or "").split()))
            self.stack.append((tag, big or bool(self.stack and self.stack[-1][1])))

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        while self.stack and self.stack.pop()[0] != tag:
            pass

    def handle_data(self, s):
        if self.stack and self.stack[-1][0] in ("script", "style", "title"):
            return
        self.body |= set(s)
        if self.stack and self.stack[-1][1]:
            self.head |= set(s)


def js_text():
    """スクリプトが画面に出す文字（コメントを除いた日本語と記号）"""
    s = "\n".join(f.read_text(encoding="utf-8") for f in sorted((ROOT / "src" / "assets" / "js").glob("*.js")))
    s = re.sub(r"(?<!:)//[^\n]*|/\*.*?\*/", "", s, flags=re.S)
    return {c for c in s if ord(c) > 0x2000}


def collect():
    """(見出しの書体に要る文字, 本文の書体に要る文字)"""
    pages = sorted((ROOT / "public").glob("*.html"))
    if not pages:
        raise SystemExit("public/ にHTMLがありません。先に python3 src/build.py を実行してください。")
    c = Collector()
    for f in pages:
        c.stack = []
        c.feed(f.read_text(encoding="utf-8"))
    body = c.body | c.head | js_text()
    tidy = lambda s: "".join(sorted(x for x in s | set(ASCII) | set(MARKS) if not x.isspace() or x == " "))
    return tidy(c.head), tidy(body)
