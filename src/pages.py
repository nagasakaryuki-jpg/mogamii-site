"""サイトの文章と、各ページの中身。

- ふつうのコーポレートサイトとして書く。たとえ話、架空の商品やお店、見本の数字は使わない。
- 会社の情報は、確かめられた事実だけを載せる。
- 補足や種明かし（サイトの作り方の説明、断り書き、言いわけ）を添えない。なくても通じる文は消す。
- 遊びは、絵と動き（assets/js/）にまかせる。絵の説明（alt）は、見えているものをそのまま書く。

行の分けかたは phrase.py が決める。「、」ではないところで折りたいときは、その場所に「|」を書く。
"""
# サイトのURLと、最後に直した日。canonical、OGP、構造化データ、sitemap.xml、robots.txt に入る（check.py もこの値を見る）
SITE = "https://mogamii.com"
TODAY = "2026-12-31"
CORP = "Mogamii合同会社"
EMAIL = "info@mogamii.com"
EMAIL_WBR = EMAIL.replace("@", "<wbr>@")
FOUNDED, FOUNDED_ISO, AREA = "2024年8月13日", "2024-08-13", "神奈川県横浜市"
AD_NOTICE = "当社のSNSなどでの情報発信には、アフィリエイト広告が含まれる場合があります。"

# ---------------------------------------------------------------- 事業
# form：絵の形（assets/js/forms.js）、ground：絵の机の色、text：トップの短い紹介、lead と items：事業内容のページ
SERVICES = [
    dict(id="creative", name="広告クリエイティブ", form="creative", ground="yellow",
         alt="積み木でつくった、大きさのちがう4枚の広告。",
         text="バナーやSNS広告の画像を、企画とコピーからつくります。3DCGや生成AIを使った表現にも対応します。",
         lead="バナーやSNS広告の画像を、企画とコピーからつくります。切り口を変えた案をいくつか用意し、配信の結果を見ながら差し替えていきます。撮影の難しい商品や場面は、3DCGや生成AIで表現します。",
         items=["広告の企画・コピー", "バナー・SNS広告の画像", "動画のサムネイル", "3DCG・生成AIを使った画像", "配信中の広告の見直し"]),
    dict(id="lp", name="LP・Webサイト", form="web", ground="gray",
         alt="積み木でつくったWebページ。カーソルの形をした赤い三角が、ボタンを指している。",
         text="構成や文章づくりから、|デザイン、コーディングまで行います。公開後の改善もお受けします。",
         lead="広告から来た人が、迷わず申し込めるページをつくります。公開後も離脱の多い場所を調べ、改善を続けます。",
         items=["構成・文章", "デザイン・コーディング", "入力フォームの改善", "ABテスト・ヒートマップの分析", "表示速度の改善"]),
    dict(id="movie", name="動画・音楽", form="movie", ground="ink",
         alt="積み木でつくった、動画の再生画面と編集画面。赤い三角が、再生ボタンになっている。",
         text="広告動画の構成、絵コンテ、編集を行います。BGMもつくっています。",
         lead="広告動画を、構成から編集まで制作します。縦長や横長など、配信する場所に合わせて作り分けます。動画に付けるBGMもつくっています。",
         items=["広告動画の構成・絵コンテ", "編集・テロップ", "縦長・横長の作り分け", "BGMの制作", "生成AIでつくった映像の編集"]),
    dict(id="ads", name="デジタル広告の運用", form="ads", ground="mist",
         alt="積み木でつくった棒グラフ。カーソルの形をした赤い三角が、いちばん高い棒を引き上げている。",
         text="検索広告、SNS広告、動画広告など、|デジタル広告全般をお受けします。配信中の広告の見直しも|ご相談ください。",
         lead="デジタル広告全般をお受けします。検索広告、ディスプレイ広告、SNS広告、動画広告など、|商品や目的に合わせて媒体を選びます。すでに配信している広告の|見直しもご相談ください。",
         items=["媒体選びと予算の配分", "アカウント・キャンペーンの設計", "広告文・画像の制作と差し替え", "キーワードの追加と除外", "地域・時間帯・デバイス別の調整", "成約単価の改善"]),
    dict(id="auto", name="計測と自動化", form="auto", ground="yellow",
         alt="積み木でつくった、レポートと時計。赤い三角が、お知らせの印になっている。",
         text="広告の数字の集計、レポート、異常のお知らせ。毎日くり返している作業を、しくみに置きかえます。",
         lead="集計、レポート、異常の検知。毎日くり返している作業を、しくみに置きかえます。つくったあとも、放っておきません。止まったら気づけるように、見張りのしくみも一緒につくります。",
         items=["広告の数字の自動集計と、毎朝のレポート", "費用や成果が急に変わったときのお知らせ", "コンバージョン計測の設定と点検", "スプレッドシートへの入力や転記の自動化", "社内で使う小さなツールの開発"]),
    dict(id="media", name="自社メディア", form="media", ground="gray",
         alt="積み木でつくった、スマートフォンのSNSと、Webの読みものと、動画の画面。",
         text="SNS、Webメディア、YouTubeチャンネルを、自社でも企画・運営しています。",
         lead="SNS、Webメディア、YouTubeチャンネルを自社で運営しています。投稿や動画の企画、制作から|公開後の分析まで、|社内で行っています。"),
]

COMPANY_ROWS = [
    ("会社名", CORP), ("設立", FOUNDED), ("所在地", AREA),
    ("事業内容", "広告クリエイティブの制作<br>LP・Webサイトの制作<br>動画・音楽の制作<br>デジタル広告の運用<br>計測と自動化<br>自社メディアの運営"),
    ("お問い合わせ", f'<a href="mailto:{EMAIL}">{EMAIL_WBR}</a>'),
]


# ---------------------------------------------------------------- 部品
def stage(c, s, sizes, attr=""):
    """積み木の絵。画像を敷いておき、描けるようになったら canvas に入れかわる"""
    return (f'<div class="stage g-{s["ground"]}" data-form="{s["form"]}" data-theme="{s["ground"]}"{attr}>'
            f'{c["pic"](s["form"] + "-" + s["ground"], s["alt"], sizes, cls="stage__p")}</div>')


def company_table():
    rows = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in COMPANY_ROWS)
    return f'<dl class="corp">{rows}</dl>'


def mail_block():
    return f"""<p><a class="btn btn--l" href="mailto:{EMAIL}">メールを送る</a></p>
      <p class="mail"><span class="mail__a">{EMAIL_WBR}</span><button type="button" class="btn btn--s" id="copy" data-mail="{EMAIL}" hidden>アドレスをコピー</button><span role="status" id="copied"></span></p>"""


BUILDING = dict(form="corp", ground="mist", alt="積み木でつくった会社の建物。いちばん上の2つの窓が、ロゴと同じ目になっている。")
LETTER = dict(form="mail", ground="letter", alt="積み木でつくった封筒。中の手紙に、ロゴと同じ目が付いている。")


# ---------------------------------------------------------------- トップ
def home(c):
    lis = "".join(f'<li><a href="/services.html#{s["id"]}" data-form="{s["form"]}">{s["name"]}</a></li>' for s in SERVICES)
    cards = "".join(f"""<li class="card">{stage(c, s, "(max-width:699px) 90vw, 52vw", " data-enter")}
      <h3 class="h3"><a href="/services.html#{s["id"]}">{s["name"]}</a></h3><p>{s["text"]}</p></li>""" for s in SERVICES)
    return f"""<section class="hero g-mist" id="top" aria-labelledby="h1">
  <div class="in hero__in">
    <div class="hero__say">
      <h1 class="hero__h" id="h1"><span>マーケティングと</span><span>クリエイティブの</span><span>会社です。</span></h1>
      <p class="hero__lead">広告、LP・Webサイト、動画の制作から、|デジタル広告の運用、効果測定までお受けしています。</p>
    </div>
    <div class="hero__slot" id="slot">{c["pic"]("creative-mist", "積み木でつくった、大きさのちがう4枚の広告。同じ積み木が、Webページ、動画の画面、棒グラフ、レポート、スマートフォンの形に、順番に組みかわる。", "(max-width:899px) 100vw, 50vw", eager=True)}</div>
    <nav class="hero__nav" aria-label="事業"><ul class="hero__list" id="list">{lis}</ul></nav>
    <button type="button" class="hero__stop" id="stop" aria-label="絵の動きを止める" title="絵の動きを止める" hidden></button>
  </div>
</section>

<section class="sec about" aria-labelledby="about-h">
  <div class="in about__in">
    <h2 class="h2 h2--l" id="about-h">制作と運用の両方を|手がけています</h2>
    <p class="about__p">広告は、出してみないと|分からないことがたくさんあります。配信の結果を見ながら、|次のバナーやLPをつくります。</p>
  </div>
</section>

<section class="svc" id="services" aria-labelledby="services-h">
  <div class="in">
    <h2 class="h2" id="services-h">事業内容</h2>
    <ul class="cards">{cards}</ul>
    <p class="svc__all"><a class="btn btn--l" href="/services.html">事業内容を見る</a></p>
  </div>
</section>

<section class="sec sec--mist" id="company" aria-labelledby="company-h">
  <div class="in co">
    {stage(c, BUILDING, "(max-width:899px) 90vw, 46vw", " data-enter")}
    <div class="co__t"><h2 class="h2" id="company-h">会社概要</h2>{company_table()}</div>
  </div>
</section>

<section class="ask g-letter" id="contact" data-form="mail" data-theme="letter" data-intro aria-labelledby="ask-h">
  <div class="in ask__in">
    <div class="ask__t">
      <h2 class="h2 h2--l" id="ask-h">お問い合わせ</h2>
      <p>お仕事のご相談は、メールで受け付けています。企画や予算が決まっていない|段階でもかまいません。</p>
      {mail_block()}
      <p class="more"><a href="/contact.html">お問い合わせのご案内</a></p>
    </div>
    <div class="ask__slot">{c["pic"]("mail-letter", LETTER["alt"], "(max-width:899px) 100vw, 46vw")}</div>
  </div>
</section>"""


# ---------------------------------------------------------------- 下層ページ
def phead(c, h1, lead, form="", ground="mist", alt=""):
    """下層ページの頭。絵があるページと、文字だけのページがある"""
    text = f'<h1 class="phead__h">{h1}</h1><p class="lead">{lead}</p>'
    if not form:
        return f'<section class="phead phead--t"><div class="in">{text}</div></section>'
    return f"""<section class="phead g-{ground}" data-form="{form}" data-theme="{ground}">
  <div class="in phead__in"><div class="phead__t">{text}</div>
  <div class="phead__slot">{c["pic"](form + "-" + ground, alt, "(max-width:899px) 100vw, 46vw", eager=True)}</div></div></section>"""


def ask():
    return """<div class="next"><div class="in"><p class="next__p">ご相談、お問い合わせは、|メールで受け付けています。</p>
      <p><a class="btn btn--l" href="/contact.html">お問い合わせ</a></p></div></div>"""


def services(c):
    toc = "".join(f'<li><a href="#{s["id"]}" data-form="{s["form"]}">{s["name"]}</a></li>' for s in SERVICES)
    rows = ""
    for s in SERVICES:
        lis = "".join(f"<li>{x}</li>" for x in s.get("items", []))
        rows += f"""<section class="svd card" id="{s["id"]}" aria-labelledby="{s["id"]}-h">
      {stage(c, s, "(max-width:899px) 90vw, 46vw", " data-enter")}
      <div class="svd__b">
        <h2 class="svd__h" id="{s["id"]}-h">{s["name"]}</h2>
        <p class="svd__lead">{s["lead"]}</p>{f'<ul class="svd__l">{lis}</ul>' if lis else ""}
      </div>
    </section>"""
    return phead(c, "事業内容", "広告の制作と運用を中心に、|6つの事業を行っています。", "parts", alt="白、黒、黄色、灰色の積み木と、赤い三角を、きちんと並べたところ。") + \
        f'<nav class="toc" aria-label="事業の一覧"><div class="in"><ul>{toc}</ul></div></nav><div class="in svds">{rows}</div>{ask()}'


def company(c):
    return phead(c, "会社概要", "横浜のマーケティングと|クリエイティブの会社です。", "corp", alt=BUILDING["alt"]) + f"""<section class="sec" aria-labelledby="info-h"><div class="in half">
      <h2 class="h2" id="info-h">基本情報</h2><div>{company_table()}</div></div></section>
    <section class="sec sec--top" aria-labelledby="logo-h"><div class="in half">
      <h2 class="h2" id="logo-h">ロゴについて</h2><div class="sign">{c["logo"]("sign__svg")}
      <p>社名の終わりにある2つの点を、目に見立てています。つくる目と数字を読む目の|両方を持つ、という意味です。</p></div></div></section>{ask()}"""


def contact(c):
    return phead(c, "お問い合わせ", "ご相談、お問い合わせは、|メールで受け付けています。", "mail", "letter", LETTER["alt"]) + \
        f'<div class="in doc"><h2 id="mail">メールアドレス</h2>{mail_block()}{c["md"]("contact.md", long=False)}</div>'


def privacy(c):
    return phead(c, "プライバシー<wbr>ポリシー", "個人情報やCookieなどの|取り扱いを定めています。") + f'<div class="in doc">{c["md"]("privacy.md")}</div>'


def disclaimer(c):
    return phead(c, "広告掲載について・<wbr>免責事項", "広告掲載の方針と、掲載情報などの免責事項です。") + f'<div class="in doc">{c["md"]("disclaimer.md")}</div>'


def notfound(c):
    return f"""<section class="phead lost g-mist" data-form="lost" data-theme="mist"><div class="in phead__in">
      <div class="phead__t"><h1 class="phead__h">ページが<wbr>見つかりません</h1>
      <p class="lead">お探しのページは、移動したか、なくなった可能性があります。</p>
      <p class="lost__b"><a class="btn btn--l" href="/">トップページへ</a></p></div>
      <div class="phead__slot">{c["pic"]("lost-mist", "ちらかった積み木。白い板に、ロゴと同じ目が付いている。", "(max-width:899px) 100vw, 46vw", eager=True)}</div></div></section>"""


DESC = "Mogamii合同会社は、横浜のマーケティングクリエイティブ会社です。広告、LP・Webサイト、動画の制作から、デジタル広告の運用、効果測定までお受けしています。"
PAGES = [
    dict(file="index.html", title=f"{CORP}｜横浜のマーケティングクリエイティブ会社", desc=DESC, main=home),
    dict(file="services.html", title=f"事業内容｜{CORP}", main=services,
         desc="Mogamii合同会社の事業内容です。広告クリエイティブ、LP・Webサイト、動画・音楽、デジタル広告の運用、計測と自動化、自社メディアの運営について紹介します。"),
    dict(file="company.html", title=f"会社概要｜{CORP}", main=company,
         desc="Mogamii合同会社の会社概要です。設立は2024年8月13日、所在地は神奈川県横浜市です。"),
    dict(file="contact.html", title=f"お問い合わせ｜{CORP}", main=contact, yellow=True,
         desc="Mogamii合同会社へのお問い合わせ窓口です。お問い合わせは、メール（info@mogamii.com）で受け付けています。"),
    dict(file="privacy.html", title=f"プライバシーポリシー｜{CORP}", main=privacy, plain=True,
         desc="Mogamii合同会社のプライバシーポリシーです。Webサイト（mogamii.com）や情報発信における、個人情報やCookieなどの取り扱いを定めています。"),
    dict(file="disclaimer.html", title=f"広告掲載について・免責事項｜{CORP}", main=disclaimer, plain=True,
         desc="Mogamii合同会社の広告掲載の方針と、掲載情報・リンク・著作権についての免責事項です。"),
    dict(file="404.html", title=f"ページが見つかりません｜{CORP}", main=notfound, noindex=True,
         desc="お探しのページは見つかりませんでした。"),
]
