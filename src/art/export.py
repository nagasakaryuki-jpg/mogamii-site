#!/usr/bin/env python3
"""積み木の絵を画像に書き出し、AVIF（大きさちがい）と JPEG、一覧 index.json、共有されたときの画像 ogp.jpg を作る。

使い方: python src/art/export.py      （Google Chrome と Pillow 11.3 以上が要る）
  形や色（src/assets/js/forms.js）を変えたら、これを実行してから build.py を動かす。
  画像は、動く絵の下に敷くもの。絵が動く前と、WebGL2 が使えないブラウザで見える。
"""
import functools
import http.server
import json
import pathlib
import subprocess
import tempfile
import threading

from PIL import Image

SRC = pathlib.Path(__file__).resolve().parent.parent
OUT = SRC / "assets" / "img"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LIST = ["creative-mist", "creative-yellow", "web-gray", "movie-ink", "ads-mist", "auto-yellow", "media-gray", "parts-mist", "corp-mist", "mail-letter", "lost-mist"]
W, WIDTHS, JPG = 1520, (760, 1520), 1000


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def shoot(tmp, url, w, h):
    """Chrome でページを開いて、等倍で撮る"""
    png = pathlib.Path(tmp) / "shot.png"
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-color-profile=srgb", "--force-device-scale-factor=1", "--use-angle=metal", "--virtual-time-budget=4000",
                    f"--user-data-dir={tmp}/chrome", f"--window-size={w},{h}", f"--screenshot={png}", url], check=True, capture_output=True, timeout=90)
    return Image.open(png).convert("RGB").crop((0, 0, w, h))


def main():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(SRC)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.iterdir():
        f.unlink()
    index, total, base = {}, 0, f"http://127.0.0.1:{server.server_port}"
    with tempfile.TemporaryDirectory() as tmp:
        for name in LIST:
            form, ground = name.split("-")
            im = shoot(tmp, f"{base}/art/still.html?form={form}&ground={ground}&w={W}", W, round(W * .8))
            sizes = []
            for w in WIDTHS:
                p = OUT / f"{name}-{w}.avif"
                (im if w == W else im.resize((w, round(w * .8)), Image.LANCZOS)).save(p, quality=84, speed=3, subsampling="4:4:4")
                sizes.append(p.stat().st_size)
            im.resize((JPG, round(JPG * .8)), Image.LANCZOS).save(OUT / f"{name}.jpg", quality=86, subsampling=0, optimize=True, progressive=True)
            index[name] = dict(w=JPG, h=round(JPG * .8), widths=list(WIDTHS))
            total += sum(sizes)
            print(f"{name:16} AVIF " + " / ".join(f"{s / 1024:.0f}KB" for s in sizes) + f"  JPEG {(OUT / (name + '.jpg')).stat().st_size / 1024:.0f}KB  机の色 {im.getpixel((3, 3))}")
        shoot(tmp, f"{base}/brand/ogp.html", 1200, 630).save(OUT.parent / "ogp.jpg", quality=90, subsampling=0, optimize=True, progressive=True)
    (OUT / "index.json").write_text(json.dumps(index, indent=1) + "\n", encoding="utf-8")
    print(f"AVIF 合計 {total // 1024}KB")


if __name__ == "__main__":
    main()
