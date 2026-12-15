#!/usr/bin/env python3
"""news/의 마크다운 글로 소식 페이지를 만든다.

읽는 곳: news/<YYYY-MM>-<이름>.md (머리말에 title, date, author, title_en, summary_en. author_en은 선택)
쓰는 곳: public/news/<YYYY-MM>-<이름>/index.html, public/news/index.html,
         public/index.html과 public/en/index.html의 news:start, news:end 사이(첫 화면의 소식 블록)

글에 쓸 수 있는 마크다운은 제목(##, ###), 문단, 굵게(**), 코드(`), 링크, 그림, 표, 목록(-)이다.
이 밖의 문법(인용, 코드 블록, 번호 목록, HTML 등)이 나오면 페이지를 만들지 않고 실패로 끝낸다.
취소선은 지원하지 않는다. 날짜 범위의 "~"를 그대로 둔다.

  python3 scripts/build_news.py           # 페이지를 다시 만든다
  python3 scripts/build_news.py --check   # 만들어 둔 페이지가 원고와 같은지만 확인한다
"""
import html
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEWS = ROOT / "news"
PUBLIC = ROOT / "public"
HOME = PUBLIC / "index.html"
HOME_EN = PUBLIC / "en" / "index.html"
SITE = "https://agenticaikorea.org"
START, END = "<!-- news:start -->", "<!-- news:end -->"
NAME_RE = re.compile(r"^(\d{4})-(\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*$")
LEAD = "한국 개발자분들께 의미 있는 AAIF와 에이전틱 AI 소식을 정리합니다."
LEAD_EN = "AAIF and agentic AI news for developers in Korea, in Korean."

NEWS_CSS = """.topbar { background: var(--ink); color: var(--paper); padding: 14px 0; }
.topbar a { color: var(--paper); text-decoration: none; font-weight: 600; }
.topbar .wrap { display: flex; justify-content: space-between; align-items: center; }
.topbar nav a { font-weight: 500; color: #d9d9d9; margin-left: 16px; }
.news-card { border: 1px solid var(--line); padding: 20px 24px; }
.news-card .date { font-size: 14px; color: var(--ink-3); }
.news-card h3 { margin: 4px 0 8px; font-size: 20px; font-weight: 600; line-height: 1.35; }
.news-card h3 a { text-decoration: none; }
.news-card p { margin: 0 0 8px; color: var(--ink-2); }
.news-card a.more { font-weight: 600; }
.news-list { list-style: none; margin: 0; padding: 0; }
.news-list li { border-bottom: 1px solid var(--line); padding: 18px 0; }
.news-list .date { font-size: 14px; color: var(--ink-3); }
.news-list a.t { display: block; font-size: 19px; font-weight: 600; text-decoration: none; margin: 2px 0 6px; }
.news-list p { margin: 0; color: var(--ink-2); }
.lang-note { color: var(--ink-3); font-size: 14px; }
article { padding: 40px 0 8px; }
article h1 { font-size: 32px; font-weight: 600; letter-spacing: -0.02em; line-height: 1.25; margin: 0 0 8px; }
article .meta { color: var(--ink-3); font-size: 14px; margin-bottom: 28px; }
article h2 { margin-top: 40px; font-size: 23px; }
article p { margin: 0 0 16px; }
article table { margin: 8px 0 20px; }
article code { background: var(--paper-2); padding: 1px 5px; border-radius: 4px; font-size: 14px; }
article ul { padding-left: 20px; }
article .sources { font-size: 14px; color: var(--ink-2); }
figure.pic { margin: 24px 0 28px; }
figure.pic img { display: block; max-width: 100%; height: auto; border: 1px solid var(--line); }
figure.pic figcaption { margin-top: 8px; font-size: 13px; color: var(--ink-3); }
"""


class Unsupported(ValueError):
    pass


def esc(text):
    return html.escape(text, quote=True)


def safe_url(url, where):
    if re.match(r"^https?://", url) or (url.startswith("/") and not url.startswith("//")):
        return url
    raise Unsupported(f"{where}: 링크는 http, https 또는 /로 시작해야 한다: {url}")


INLINE = re.compile(
    r"(?P<code>`[^`]+`)"
    r"|!\[(?P<ialt>[^\]]*)\]\((?P<isrc>[^)\s]+)(?:\s+\"(?P<ititle>[^\"]*)\")?\)"
    r"|\[(?P<text>[^\]]+)\]\((?P<href>[^)\s]+)\)"
)


def inline(text, where):
    """코드, 링크를 먼저 떼어 내고 나머지를 이스케이프한 뒤 굵게를 처리한다."""
    out = []
    pos = 0
    for m in INLINE.finditer(text):
        out.append(bold(esc(text[pos:m.start()])))
        if m["code"]:
            out.append(f"<code>{esc(m['code'][1:-1])}</code>")
        elif m["isrc"] is not None:
            raise Unsupported(f"{where}: 그림은 문단 하나에 그림 하나만 둔다")
        else:
            out.append(f'<a href="{esc(safe_url(m["href"], where))}">{bold(esc(m["text"]))}</a>')
        pos = m.end()
    out.append(bold(esc(text[pos:])))
    joined = "".join(out)
    if "**" in joined:
        raise Unsupported(f"{where}: 짝이 맞지 않는 ** 가 있다")
    return joined


def bold(escaped):
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)


FIGURE = re.compile(r'^!\[(?P<alt>[^\]]*)\]\((?P<src>[^)\s]+)(?:\s+"(?P<title>[^"]*)")?\)$')
UNSUPPORTED = re.compile(r"^(>|```|~~~|\d+[.)]\s|\*\s|\+\s|<|#\s|#{4,}\s|---+$|\*\*\*+$|___+$|\s+\S)")


def cells(line):
    line = line.strip()
    if not (line.startswith("|") and line.endswith("|")):
        raise Unsupported(f"표의 줄은 |로 시작하고 끝나야 한다: {line}")
    return [c.strip() for c in line[1:-1].split("|")]


def render_body(lines, name):
    out = []
    i = 0
    sources_next = False
    while i < len(lines):
        line = lines[i]
        where = f"{name}:{i + 1}"
        if not line.strip():
            i += 1
            continue
        if UNSUPPORTED.match(line):
            raise Unsupported(f"{where}: 지원하지 않는 마크다운이다: {line[:40]}")
        if line.startswith("## ") or line.startswith("### "):
            level = 2 if line.startswith("## ") else 3
            text = line[level + 1:].strip()
            out.append(f"<h{level}>{inline(text, where)}</h{level}>")
            sources_next = level == 2 and text == "출처"
            i += 1
            continue
        if line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{inline(lines[i][2:].strip(), f'{name}:{i + 1}')}</li>")
                i += 1
            cls = ' class="sources"' if sources_next else ""
            out.append(f"<ul{cls}>\n" + "\n".join(items) + "\n</ul>")
            continue
        if line.startswith("|"):
            head = cells(line)
            if i + 1 >= len(lines) or not re.match(r"^\|(\s*:?-{3,}:?\s*\|)+$", lines[i + 1].strip()):
                raise Unsupported(f"{where}: 표의 둘째 줄은 |---| 구분선이어야 한다")
            i += 2
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                row = cells(lines[i])
                if len(row) != len(head):
                    raise Unsupported(f"{name}:{i + 1}: 표의 칸 수가 머리 줄과 다르다")
                rows.append("<tr>" + "".join(f"<td>{inline(c, f'{name}:{i + 1}')}</td>" for c in row) + "</tr>")
                i += 1
            out.append("<table>\n<thead><tr>" + "".join(f"<th>{inline(c, where)}</th>" for c in head)
                       + "</tr></thead>\n<tbody>\n" + "\n".join(rows) + "\n</tbody>\n</table>")
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(## |### |- |\|)", lines[i]):
            if UNSUPPORTED.match(lines[i]):
                raise Unsupported(f"{name}:{i + 1}: 지원하지 않는 마크다운이다: {lines[i][:40]}")
            para.append(lines[i].strip())
            i += 1
        fig = FIGURE.match(para[0]) if len(para) == 1 else None
        if fig:
            cap = f"<figcaption>{esc(fig['title'])}</figcaption>" if fig["title"] else ""
            out.append(f'<figure class="pic"><img src="{esc(safe_url(fig["src"], where))}" alt="{esc(fig["alt"])}" '
                       f'loading="lazy">{cap}</figure>')
        else:
            out.append("<p>" + "\n".join(inline(p, where) for p in para) + "</p>")
    return "\n".join(out)


def read_post(path):
    name = path.stem
    m = NAME_RE.match(name)
    if not m:
        raise Unsupported(f"{path.name}: 파일 이름은 YYYY-MM-이름.md(소문자, 숫자, 하이픈)여야 한다")
    text = path.read_text(encoding="utf-8")
    fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not fm:
        raise Unsupported(f"{path.name}: 머리말(---로 감싼 title, date, author)이 없다")
    meta = {}
    for line in fm[1].splitlines():
        key, sep, value = line.partition(":")
        if not sep:
            raise Unsupported(f"{path.name}: 머리말 줄은 '이름: 값' 형식이어야 한다: {line}")
        meta[key.strip()] = value.strip()
    for key in ("title", "date", "author", "title_en", "summary_en"):
        if not meta.get(key):
            raise Unsupported(f"{path.name}: 머리말에 {key}가 없다")
    day = date.fromisoformat(meta["date"])
    if (day.year, day.month) != (int(m[1]), int(m[2])):
        raise Unsupported(f"{path.name}: 파일 이름의 연월과 date가 다르다")
    lines = text[fm.end():].split("\n")
    body = render_body(lines, path.name)
    first = next(l for l in lines if l.strip() and not l.startswith(("#", "|", "-", "!")))
    plain = re.sub(r"`([^`]+)`", r"\1", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", first)).replace("**", "")
    sentences = re.findall(r".+?(?:다\.|요\.|\.)(?=\s|$)", plain)
    summary = meta.get("summary") or (" ".join(s.strip() for s in sentences[:2]) if sentences else plain)
    return {"name": name, "title": meta["title"], "date": day, "author": meta["author"],
            "summary": summary, "body": body, "url": f"/news/{name}/",
            "title_en": meta["title_en"], "summary_en": meta["summary_en"],
            "author_en": meta.get("author_en") or meta["author"]}


def english_date(day):
    return f"{day.strftime('%B')} {day.day}, {day.year}"


def korean_date(day):
    return f"{day.year}년 {day.month}월 {day.day}일"


def site_parts():
    """첫 화면의 스타일, 글꼴 링크, 바닥글을 그대로 가져와 소식 페이지가 같은 모양을 갖게 한다."""
    home = HOME.read_text(encoding="utf-8")
    style = re.search(r"<style>\n(.*?)</style>", home, re.S)[1]
    fonts = "\n".join(re.findall(r'<link rel="(?:preconnect|stylesheet)"[^>]*>', home))
    footer = re.search(r"<footer>.*?</footer>", home, re.S)[0]
    footer_en = re.search(r"<footer>.*?</footer>", HOME_EN.read_text(encoding="utf-8"), re.S)[0]
    if NEWS_CSS not in style:
        raise Unsupported("public/index.html의 <style>에 소식 CSS가 없다. build_news.py의 NEWS_CSS를 그대로 넣는다")
    return style, fonts, footer, footer_en


def page(title, description, path, body, style, fonts, footer, kind="website", lang="ko", other=None):
    """other: 다른 언어의 같은 페이지 주소. 있으면 hreflang으로 잇고 머리 띠의 언어 링크가 그 주소로 간다."""
    url = SITE + path
    if lang == "en":
        bar = ('<a href="/en/">Agentic AI Korea</a><nav><a href="/en/news/">News</a>'
               f'<a href="{other or "/"}" hreflang="ko" lang="ko">한국어</a></nav>')
        locale = "en_US"
    else:
        bar = ('<a href="/">Agentic AI Korea</a><nav><a href="/news/">소식</a>'
               f'<a href="{other or "/en/"}" hreflang="en" lang="en">English</a></nav>')
        locale = "ko_KR"
    alt = ""
    if other:
        ko, en = (path, other) if lang == "ko" else (other, path)
        alt = (f'<link rel="alternate" hreflang="ko" href="{SITE}{ko}">\n'
               f'<link rel="alternate" hreflang="en" href="{SITE}{en}">\n')
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="only light">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}">
{alt}<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<meta property="og:type" content="{kind}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:image" content="{SITE}/assets/og-image.png">
<meta property="og:locale" content="{locale}">
<meta name="twitter:card" content="summary_large_image">
{fonts}
<style>
{style}</style>
</head>
<body>
<div class="topbar"><div class="wrap">{bar}</div></div>
{body}
{footer}
</body>
</html>
"""


def build():
    posts = sorted((read_post(p) for p in NEWS.glob("*.md")), key=lambda p: (p["date"], p["name"]), reverse=True)
    style, fonts, footer, footer_en = site_parts()
    files = {}
    for p in posts:
        body = (f'<main><div class="wrap"><article>\n<h1>{esc(p["title"])}</h1>\n'
                f'<div class="meta">{korean_date(p["date"])} | 글쓴이 {esc(p["author"])}</div>\n{p["body"]}\n'
                f"</article></div></main>")
        files[PUBLIC / "news" / p["name"] / "index.html"] = page(
            f'{p["title"]} | Agentic AI Korea', p["summary"], p["url"], body, style, fonts, footer, "article")
    items = "\n".join(
        f'<li><div class="date">{korean_date(p["date"])}</div><a class="t" href="{p["url"]}">{esc(p["title"])}</a>'
        f'<p>{esc(p["summary"])}</p></li>' for p in posts)
    listing = (f'<main><section><div class="wrap">\n<h2>소식</h2>\n<p class="lead">{LEAD}</p>\n'
               f'<ul class="news-list">\n{items}\n</ul>\n</div></section></main>')
    files[PUBLIC / "news" / "index.html"] = page("소식 | Agentic AI Korea", LEAD, "/news/", listing, style, fonts, footer,
                                                 other="/en/news/")
    items_en = "\n".join(
        f'<li><div class="date">{english_date(p["date"])} | by {esc(p["author_en"])}</div>'
        f'<a class="t" href="{p["url"]}" hreflang="ko">{esc(p["title_en"])}</a>'
        f'<p>{esc(p["summary_en"])} <span class="lang-note">(Post in Korean)</span></p></li>' for p in posts)
    listing_en = (f'<main><section><div class="wrap">\n<h2>News</h2>\n<p class="lead">{LEAD_EN}</p>\n'
                  f'<ul class="news-list">\n{items_en}\n</ul>\n</div></section></main>')
    files[PUBLIC / "en" / "news" / "index.html"] = page("News | Agentic AI Korea", LEAD_EN, "/en/news/", listing_en, style,
                                                        fonts, footer_en, lang="en", other="/news/")
    home = HOME.read_text(encoding="utf-8")
    if home.count(START) != 1 or home.count(END) != 1:
        raise Unsupported("public/index.html에 news:start, news:end 표시가 1개씩 있어야 한다")
    if posts:
        p = posts[0]
        block = (f'      <div class="news-card">\n'
                 f'        <div class="date">{korean_date(p["date"])} | 글쓴이 {esc(p["author"])}</div>\n'
                 f'        <h3><a href="{p["url"]}">{esc(p["title"])}</a></h3>\n'
                 f'        <p>{esc(p["summary"])}</p>\n'
                 f'        <a class="more" href="{p["url"]}">전체 글 보기</a> &nbsp; <a href="/news/">지난 소식 목록</a>\n'
                 f"      </div>")
    else:
        block = '      <p class="lead">아직 올린 소식이 없습니다.</p>'
    head, rest = home.split(START)
    files[HOME] = head + START + "\n" + block + "\n      " + END + rest.split(END)[1]
    home_en = HOME_EN.read_text(encoding="utf-8")
    if home_en.count(START) != 1 or home_en.count(END) != 1:
        raise Unsupported("public/en/index.html에 news:start, news:end 표시가 1개씩 있어야 한다")
    if posts:
        p = posts[0]
        block_en = (f'      <div class="news-card">\n'
                    f'        <div class="date">{english_date(p["date"])} | by {esc(p["author_en"])}</div>\n'
                    f'        <h3><a href="{p["url"]}" hreflang="ko">{esc(p["title_en"])}</a></h3>\n'
                    f'        <p>{esc(p["summary_en"])}</p>\n'
                    f'        <a class="more" href="{p["url"]}" hreflang="ko">Read the post (Korean)</a> &nbsp; '
                    f'<a href="/en/news/">All news</a>\n'
                    f"      </div>")
    else:
        block_en = '      <p class="lead">No news yet.</p>'
    head, rest = home_en.split(START)
    files[HOME_EN] = head + START + "\n" + block_en + "\n      " + END + rest.split(END)[1]
    stale = [d for d in (PUBLIC / "news").glob("*/") if d.is_dir() and not (NEWS / f"{d.name}.md").exists()]
    return files, stale


def main(argv):
    try:
        files, stale = build()
    except (Unsupported, ValueError) as e:
        print(f"실패: {e}", file=sys.stderr)
        return 1
    changed = [f for f, text in files.items() if not f.exists() or f.read_text(encoding="utf-8") != text]
    if "--check" in argv:
        for f in changed:
            print(f"원고와 다르다: {f.relative_to(ROOT)}", file=sys.stderr)
        for d in stale:
            print(f"원고가 없는 페이지: {d.relative_to(ROOT)}", file=sys.stderr)
        return 1 if changed or stale else 0
    for f in changed:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(files[f], encoding="utf-8")
        print(f"썼다: {f.relative_to(ROOT)}")
    for d in stale:
        print(f"원고가 없는 페이지가 남아 있다. 지울지 확인한다: {d.relative_to(ROOT)}", file=sys.stderr)
    print(f"글 {sum(1 for f in files if f.parent.parent == PUBLIC / 'news')}편")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
