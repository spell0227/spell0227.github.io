#!/usr/bin/env python3
"""產生舊網址 spell0227.github.io/<舊repo>/... 的轉址頁，轉到新網站 jh-islands.web.app。

用法（在 jh-planets 先組好網站，再跑這支）：
    python3 jh-islands/tools/assemble.py jh-islands . /tmp/_site     # 在 jh-planets 裡
    python3 tools/make_redirects.py /tmp/_site                        # 在這個 repo 裡

對新網站上每一個 .html，在這個 repo 對應的舊路徑放一個小網頁：
  - <link rel="canonical"> 指向新網址（告訴 Google 正式網址在哪）
  - <meta http-equiv="refresh" content="0"> 立刻轉過去（Google 視為永久轉址）
  - location.replace(...) 把網址後面的 ?…、#… 一起帶過去（例如 ?party=房號）
沒對應到的舊網址由 404.html 用同樣的對照表轉過去。
舊 repo（jh-islands、jh-games…）的 GitHub Pages 必須關著，這裡的檔案才會生效。
"""
import html, os, re, shutil, sys

NEW = "https://jh-islands.web.app"
# 舊路徑開頭 → 新路徑開頭（舊的是各 repo 的 GitHub Pages 網址）
MAP = {
    "jh-islands": "jh-islands",
    "bio-islands": "bio-islands",
    "math-islands": "math-islands",
    "sci-islands": "sci-islands",
    "social-islands": "social-islands",
    "chinese-islands": "chinese-islands",
    "english-islands": "english-islands",
    "jh-games": "jh-games",
    "jh-battle": "jh-games/battle",
    "jh-hospital": "jh-games/bio/hospital",
    "jh-rich": "jh-life/rich",
    "jh-life": "jh-life",
}

PAGE = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="canonical" href="{url}">
<script>location.replace({js}+location.search+location.hash)</script>
<meta http-equiv="refresh" content="0; url={url}">
</head>
<body style="font-family:system-ui,sans-serif;padding:2em;line-height:1.7">
<p>網站已經搬家，正在帶你到新網址：<br><a href="{url}">{url}</a></p>
</body>
</html>
"""


def title_of(path):
    try:
        s = open(path, encoding="utf-8", errors="ignore").read(20000)
    except OSError:
        return ""
    m = re.search(r"<title[^>]*>(.*?)</title>", s, re.S | re.I)
    return html.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else ""


def main(site, out):
    n = 0
    for old, new in MAP.items():
        src = os.path.join(site, new)
        dst = os.path.join(out, old)
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        if not os.path.isdir(src):
            print("找不到", src, file=sys.stderr)
            continue
        for root, dirs, files in os.walk(src):
            dirs[:] = sorted(d for d in dirs if not d.startswith("."))
            for f in sorted(files):
                if not f.endswith(".html") or f == "404.html":
                    continue
                rel = os.path.relpath(os.path.join(root, f), src).replace(os.sep, "/")
                path = rel[: -len("index.html")] if rel == "index.html" or rel.endswith("/index.html") else rel
                url = f"{NEW}/{new}/{path}"
                t = title_of(os.path.join(root, f)) or "網站已搬家"
                target = os.path.join(dst, rel)
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with open(target, "w", encoding="utf-8") as fh:
                    fh.write(PAGE.format(title=html.escape(t), url=html.escape(url),
                                         js=html.escape(repr(url).replace("'", '"'), quote=False)))
                n += 1
    print(f"產生 {n} 個轉址頁")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
