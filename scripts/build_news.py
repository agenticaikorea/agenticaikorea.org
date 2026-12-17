#!/usr/bin/env python3
"""news/의 마크다운 글로 소식 페이지를 만든다.

읽는 곳: news/<YYYY-MM>-<이름>.md (머리말에 title, date, author, title_en, summary_en. author_en은 선택)
쓰는 곳: public/news/<YYYY-MM>-<이름>/index.html, public/news/index.html, public/en/news/index.html,
         site/pages/ko/home.html과 site/pages/en/home.html의 news:start, news:end 사이(첫 화면의 소식 블록)
머리글, 탭 메뉴, 바닥글은 scripts/layout.py에서 붙인다. 실행하면 scripts/build.py로 사이트 전체를 다시 만든다.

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
sys.path.insert(0, str(Path(__file__).resolve().parent))
import layout  # noqa: E402

HOME = layout.PAGES / "ko" / "home.html"
HOME_EN = layout.PAGES / "en" / "home.html"
START, END = "<!-- news:start -->", "<!-- news:end -->"
NAME_RE = re.compile(r"^(\d{4})-(\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*$")
LEAD = "한국 개발자분들께 의미 있는 AAIF와 에이전틱 AI 소식을 정리합니다."
LEAD_EN = "AAIF and agentic AI news for developers in Korea, in Korean."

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


def news_block(posts, lang):
    if not posts:
        return '      <p class="lead">아직 올린 소식이 없습니다.</p>' if lang == "ko" else '      <p class="lead">No news yet.</p>'
    p = posts[0]
    if lang == "ko":
        return (f'      <div class="news-card">\n'
                f'        <div class="date">{korean_date(p["date"])} | 글쓴이 {esc(p["author"])}</div>\n'
                f'        <h3><a href="{p["url"]}">{esc(p["title"])}</a></h3>\n'
                f'        <p>{esc(p["summary"])}</p>\n'
                f'        <a class="more" href="{p["url"]}">전체 글 보기</a> &nbsp; <a href="/news/">지난 소식 목록</a>\n'
                f"      </div>")
    return (f'      <div class="news-card">\n'
            f'        <div class="date">{english_date(p["date"])} | by {esc(p["author_en"])}</div>\n'
            f'        <h3><a href="{p["url"]}" hreflang="ko">{esc(p["title_en"])}</a></h3>\n'
            f'        <p>{esc(p["summary_en"])}</p>\n'
            f'        <a class="more" href="{p["url"]}" hreflang="ko">Read the post (Korean)</a> &nbsp; '
            f'<a href="/en/news/">All news</a>\n'
            f"      </div>")


def build(sources=None):
    """소식 페이지와 첫 화면 원본의 소식 블록을 만든다. sources는 아직 저장하지 않은 원본(경로: 내용)이다."""
    sources = sources or {}
    posts = sorted((read_post(p) for p in NEWS.glob("*.md")), key=lambda p: (p["date"], p["name"]), reverse=True)
    files = {}
    for p in posts:
        body = (f'<main><div class="wrap"><article>\n<h1>{esc(p["title"])}</h1>\n'
                f'<div class="meta">{korean_date(p["date"])} | 글쓴이 {esc(p["author"])}</div>\n{p["body"]}\n'
                f"</article></div></main>")
        files[PUBLIC / "news" / p["name"] / "index.html"] = layout.layout(
            "ko", p["url"], f'{p["title"]} | Agentic AI Korea', p["summary"], body, tab="news", kind="article")
    items = "\n".join(
        f'<li><div class="date">{korean_date(p["date"])}</div><a class="t" href="{p["url"]}">{esc(p["title"])}</a>'
        f'<p>{esc(p["summary"])}</p></li>' for p in posts)
    listing = (f'<main class="page"><div class="page-head"><div class="wrap">\n<h1>소식</h1>\n<p class="lead">{LEAD}</p>\n'
               f'</div></div><section><div class="wrap">\n<ul class="news-list">\n{items}\n</ul>\n</div></section></main>')
    files[PUBLIC / "news" / "index.html"] = layout.layout("ko", "/news/", "소식 | Agentic AI Korea", LEAD, listing,
                                                          tab="news", other="/en/news/")
    items_en = "\n".join(
        f'<li><div class="date">{english_date(p["date"])} | by {esc(p["author_en"])}</div>'
        f'<a class="t" href="{p["url"]}" hreflang="ko">{esc(p["title_en"])}</a>'
        f'<p>{esc(p["summary_en"])} <span class="lang-note">(Post in Korean)</span></p></li>' for p in posts)
    listing_en = (f'<main class="page"><div class="page-head"><div class="wrap">\n<h1>News</h1>\n<p class="lead">{LEAD_EN}</p>\n'
                  f'</div></div><section><div class="wrap">\n<ul class="news-list">\n{items_en}\n</ul>\n</div></section></main>')
    files[PUBLIC / "en" / "news" / "index.html"] = layout.layout("en", "/en/news/", "News | Agentic AI Korea", LEAD_EN, listing_en,
                                                                 tab="news", other="/news/")
    for lang, home in (("ko", HOME), ("en", HOME_EN)):
        text = sources.get(home) or home.read_text(encoding="utf-8")
        files[home] = layout.replace_block(text, START, END, news_block(posts, lang), str(home.relative_to(ROOT)))
    stale = [d for d in (PUBLIC / "news").glob("*/") if d.is_dir() and not (NEWS / f"{d.name}.md").exists()]
    return files, stale


if __name__ == "__main__":
    import build as site_build  # noqa: E402
    sys.exit(site_build.main(sys.argv[1:]))
