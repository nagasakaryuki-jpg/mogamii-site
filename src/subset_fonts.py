#!/usr/bin/env python3
"""書体を、サイトで使う文字だけに絞って src/assets/fonts/ に作り直す。

使い方: python3 src/build.py && python3 src/subset_fonts.py && python3 src/build.py
        （1回目のビルドで文字を集め、書体を作り、2回目のビルドで public/ に入れる）
必要なもの: pip install fonttools brotli
元の書体（すべて SIL Open Font License 1.1）は src/fonts/ にある。
- LINE Seed JP Bold … 見出しと、大きな数字
- Zen Kaku Gothic New Medium / Bold … 本文
"""
import json

from fontTools import subset
from fontTools.ttLib import TTFont

from chars import ROOT, collect

SRC = ROOT / "src" / "fonts"
OUT = ROOT / "src" / "assets" / "fonts"


def make(src_name, out_name, text):
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["palt", "kern", "liga", "ccmp", "locl", "tnum"]
    opts.drop_tables += ["DSIG", "vhea", "vmtx", "VORG"]
    opts.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
    font = TTFont(SRC / src_name)
    missing = [c for c in text if ord(c) not in font.getBestCmap()]
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    font.flavor = "woff2"
    out = OUT / out_name
    font.save(out)
    print(f"  {out.name}: {len(text)}字、{out.stat().st_size:,}バイト" + (f"、書体にない字 {''.join(missing)}" if missing else ""))


def main():
    head, body = collect()
    OUT.mkdir(parents=True, exist_ok=True)
    make("LINESeedJP-Bold.ttf", "line-seed-jp-700.woff2", head)
    make("ZenKakuGothicNew-Medium.ttf", "zen-kaku-gothic-new-500.woff2", body)
    make("ZenKakuGothicNew-Bold.ttf", "zen-kaku-gothic-new-700.woff2", body)
    # check.py が「書体に入っていない字がないか」を見るための控え
    (SRC / "chars.json").write_text(json.dumps({"head": head, "body": body}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
