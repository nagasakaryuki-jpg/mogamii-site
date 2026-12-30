"""原稿（簡易Markdown）を HTML に変える。外部ライブラリは使わない。

使えるもの: ## と ### の見出し（{#id} で id を指定）、- の箇条書き、| の表（1列目が項目名）、
**強調**、[文字](URL)、段落。「<」で始まる行は、HTMLとしてそのまま通す。
"""
import html
import re


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)


def table(rows):
    cells = lambda r: [inline(c.strip()) for c in r.strip("|").split("|")]
    th = "".join(f'<th scope="col">{c}</th>' for c in cells(rows[0]))
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" if k else f'<th scope="row">{c}</th>' for k, c in enumerate(cells(r))) + "</tr>" for r in rows[2:])
    return f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def heading(s, count):
    level, title, given = re.match(r"^(#{2,3}) (.*?)(?:\s*\{#([\w-]+)\})?$", s).groups()
    if len(level) == 3:
        return f"<h3>{inline(title)}</h3>"
    count[0] += 1
    return f'<h2 id="{given or f"sec-{count[0]}"}">{inline(title)}</h2>'


def md(text):
    """空行で区切ったまとまりごとに変える"""
    out, count = [], [0]
    for block in re.split(r"\n\s*\n", text.strip()):
        rows = [r.strip() for r in block.strip().split("\n")]
        if rows[0].startswith("<"):
            out.append("\n".join(rows))
        elif rows[0].startswith("## ") or rows[0].startswith("### "):
            out.append(heading(rows[0], count))
        elif rows[0].startswith("- "):
            out.append("<ul>" + "".join(f"<li>{inline(r[2:])}</li>" for r in rows) + "</ul>")
        elif rows[0].startswith("|"):
            out.append(table(rows))
        else:
            out.append(f"<p>{inline(''.join(rows))}</p>")
    return "\n".join(out)
