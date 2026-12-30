"""行の分けかたを、組み立てのときに書きこむ。<main> の中の段落、箇条書き、見出しと、フッターの注記に当てる。

1. 「。」のあとで、いつも改行する。文ひとつが、行のまとまり（.ln）になる。
2. 1行に入りきらない文は、「、」のあとで折る。別のところで折りたい文と見出しは、原稿のその場所に「|」を書く。
3. それでも入りきらないときだけ、文節の切れ目で折る。語の途中では折らない。

規約のような長い文（long）は 2 を飛ばす。「、」でばかり折ると、行の長さがばらばらになるため。「|」は、折ってよいところを足す印になる。
ブラウザによって折れるところが変わらないように、CSS は word-break: keep-all にそろえて、折ってよいところはここで全部決める。
"""
import re

KANJI = "一-龥々"
# 前の文節から離さない言葉。「あった／場合は」「ことに／対して」のように、行の頭に来ると読みにくい
TIE = "場合|時点|際[はにの、]|間[でに]|中[でに]|[方者][がはのに]|対し|関[すし]|応じ|通じ|沿っ|伴っ|合わせ|除き|踏まえ|異なる|含[むみ]"
CUT = re.compile(
    # 文節の切れ目：かなから、漢字・カタカナ・英数字に変わるところ。
    # 「問い合わせ」「引き受け」のような、送りがな1字をはさんだ複合語と、「その他」「問い合わせ先」の中では切らない
    rf"(?<![{KANJI}][いきしちみりぎじびえけせめれげぜべ])(?<=[ぁ-ん])(?<![ごお])(?<!その(?=他))(?<!合わせ(?=先))(?!{TIE})(?=[{KANJI}ァ-ヴA-Za-z0-9])"
    # 「ご連絡」「お名前」は、頭の字の前で切る
    rf"|(?<=[ぁ-ん])(?=[ごお][{KANJI}])"
    # 「、」「。」のあとと、「「」「（」の手前（「以下「当社」」は切らない）
    r"|(?<=[、。])(?=[^、。」』）\s])|(?<=[^\s「（])(?<!以下)(?=[「（])")
DOT = re.compile(r"(?<=・)(?=.)")                          # 長い文では、「SNS・YouTube・…」の「・」のあとでも折ってよい
PAREN = re.compile(r"^[「（]|[」）々](?=[ぁ-ん])")  # Firefox は「個々の」の「々」のあとでも折る
COMMA = re.compile(r"(?<=、)(?=.)(?![^「（]*[」）])")     # かっこの中の「、」では分けない
BLOCK = re.compile(r"<(p|li|h1|h2|h3)\b([^>]*)>((?:(?!<(?:p|li|h[1-3]|ul|div|picture|button)\b).)*?)</\1>", re.S)
TAG = re.compile(r"(<[^>]+>)")
INLINE = re.compile(r"</?(?:a|strong)\b")  # 見出しの <span> は1行ずつの箱なので、あいだに印を入れると空の行ができる
ROOM = 17  # いちばんせまい画面（幅320px）で、1行に入る文字数
WIDE = 22  # ふつうのスマートフォン（幅390px）で、1行に入る文字数

nb = lambda s: f'<span class="nb">{s}</span>'
em = lambda s: sum(0.6 if c.isascii() else 1 for c in s)


def bundle(g):
    """かっこの始まりから終わりまでの文節を、途中で折れにくくする。長すぎるものは、文節で折る"""
    t = "".join(g)
    if len(g) > 1 and em(t) <= ROOM:
        return nb(t)
    s = "<wbr>".join(nb(q) if PAREN.search(q) else q for q in g)
    return f'<span class="cl">{s}</span>' if len(g) > 1 and em(t) <= WIDE else s


def cut(t, long=False):
    """文節の切れ目に <wbr> を入れる。かっこを含む文節は、ひとかたまりにする。keep-all でも、かっこのところでは折れるため
    （どのブラウザも「）における」の「）」のあとで折る。iOS 27 の Safari は、balance を重ねると「「」のすぐあとでも折る）"""
    out, g = [], []
    for q in (q for s in CUT.split(t) for q in (DOT.split(s) if long else [s])):
        g.append(q)
        if len(re.findall("[「（]", "".join(g))) <= len(re.findall("[」）]", "".join(g))):  # かっこが閉じている
            # 「（」の手前の文節は、つないでおく。「…は、当社の／Webサイト／（mogamii.com…」のような、短い行を残さないため
            while g[0][:1] == "（" and len(out) > 1 and out[-2][-1][-1] not in "、。・" and em("".join(out[-2] + out[-1])) < ROOM:
                out[-2:] = [out[-2] + out[-1]]
            out.append(g)
            g = []
    return "<wbr>".join(map(bundle, out + [[q] for q in g]))


def sentences(inner):
    """「。」で文に分ける。かっこの中の「。」では分けない。「。」がリンクなどの中にあるときは、そのタグを閉じたあとで分ける"""
    out, now, depth, paren, done = [], "", 0, 0, False
    for t in re.split(r"(<[^>]+>|[「（」）。])", inner):
        if done and depth == 0 and t.strip() and not t.startswith("</"):
            out.append(now)
            now, done = "", False
        now += t
        if t.startswith("<"):
            depth += -1 if t.startswith("</") else 0 if re.match(r"<(br|wbr|img)\b", t) else 1
        paren += (t in ("「", "（")) - (t in ("」", "）"))
        done = done or (t == "。" and paren == 0)
    return out + [now] if now.strip() else out


def inside(s, long=False):
    """タグはそのままにして、文字のところだけに印を入れる。太字とリンクの前後にも入れる
    （印がないと、iOS の Safari は「…において、」と、次の太字のあいだで折らず、太字の語の途中で折る）"""
    out, bare, at = [], "", 0  # at：印を入れるところ。前の文字か、閉じたタグのすぐうしろ。0 のときは入れない
    cuts = {m.start() for m in CUT.finditer(TAG.sub("", s))}
    for p in TAG.split(s):
        if p.startswith("<"):
            out.append(p)
            at = 0 if not INLINE.match(p) else len(out) if at and p.startswith("</") else at
        elif p:
            if at and len(bare) in cuts:
                out.insert(at, "<wbr>")
            out.append(cut(p, long))
            bare, at = bare + p, len(out)
    return "".join(out)


def line(s, long=False):
    """1つの文に、折ってよいところの印を付ける"""
    parts = s.split("|") if "|" in s else [s] if long or "<" in s else COMMA.split(s)
    if long or (len(parts) == 1 and "<" in s):
        return "<wbr>".join(inside(p, long) for p in parts)
    # 1行に入る長さなら分けない。長いものは、まず次の行へ送り、それでも入らないときに中で折る（.cl）
    return "<wbr>".join(nb(p) if em(TAG.sub("", p)) <= ROOM else f'<span class="cl">{inside(p)}</span>' for p in parts)


def block(m, long=False):
    tag, attrs, inner = m.groups()
    if 'class="ln"' in inner or 'class="btn' in inner or re.fullmatch(r"\s*<a\b[^>]*>[^<]*</a>\s*", inner) and tag not in ("h2", "h3"):
        return m.group()  # 済んでいるもの、ボタン、メニューのリンク
    if tag[0] == "h":
        inner = line(inner) if "|" in inner else inside(inner)
    elif tag == "li" and "。" not in inner:
        inner = line(inner, long)
    else:
        inner = "".join(f'<span class="ln">{line(s, long)}</span>' for s in sentences(inner))
    return f"<{tag}{attrs}>{inner}</{tag}>"


def article(html, long=True):
    """原稿（content/）からつくった文章。見出しは phrase() にまかせる"""
    return BLOCK.sub(lambda m: m.group() if m[1][0] == "h" else block(m, long), html)


def phrase(page):
    """ページ全体を受け取り、<main> の中に印を書きこんで返す"""
    a, b = page.index("<main"), page.index("</main>")
    return page[:a] + BLOCK.sub(block, page[a:b]) + page[b:]
