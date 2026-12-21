#!/usr/bin/env python3
"""AAIF 모임(chapter)의 공개 캘린더와 블로그를 읽어 첫 화면의 모임 행사 목록을 갱신한다.

읽는 곳: 모임 사이트의 events.ics와 blog/rss.xml, 모임의 Luma 캘린더.
Luma 캘린더에는 재단이 해외 콘퍼런스(AGNTCon + MCPCon 등)를 함께 올린다. 장소 칸이 Luma가 아닌 다른 사이트의 행사 페이지
주소인 행사는 그런 재단 행사로 보고 목록에서 뺀다. 재단 행사는 행사 탭에서 재단 행사 페이지로 안내한다.
쓰는 곳: site/pages/{ko,en}/events.html의 chapters:start, chapters:end 사이(전체 목록),
       site/pages/{ko,en}/home.html의 chapters-home:start, chapters-home:end 사이(첫 화면의 최근 행사).
원본을 바꾼 뒤 scripts/build.py로 public/의 페이지를 다시 만든다.
하나라도 읽지 못하면 아무것도 바꾸지 않고 실패로 끝낸다. 표준 라이브러리만 사용한다.
"""
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit

CHAPTERS = [
    {"slug": "seoul", "ko": "서울", "en": "Seoul", "luma": "cal-f9ucCBzVCUbMOWW", "luma_page": "https://luma.com/aaif-seoul"},
    {"slug": "busan", "ko": "부산", "en": "Busan", "luma": None, "luma_page": None},
]
SITE = "https://aaif-community.github.io/{slug}/"
LUMA = "https://api.lu.ma/ics/get?entity=calendar&id={id}"
SINCE = date(2025, 12, 9)  # 에이전틱 AI 재단 출범일. 그 전의 행사는 넣지 않는다.
HOSTS = {"luma.com", "aaif-community.github.io"}
LUMA_HOSTS = {"luma.com", "lu.ma"}
KST = timezone(timedelta(hours=9))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402
import layout  # noqa: E402

EVENTS = {lang: layout.PAGES / lang / "events.html" for lang in ("ko", "en")}
HOMES = {lang: layout.PAGES / lang / "home.html" for lang in ("ko", "en")}
START, END = "<!-- chapters:start -->", "<!-- chapters:end -->"
HOME_START, HOME_END = "<!-- chapters-home:start -->", "<!-- chapters-home:end -->"
HOME_ROWS = 3  # 첫 화면에는 최근 행사 3개만 보여 준다.

TEXT = {
    "ko": {"date": "날짜", "chapter": "모임", "event": "행사", "upcoming": "예정", "posts": "모임 블로그",
           "none": "행사 일정이 정해지면 이 목록에 추가됩니다.", "site": "{name} 모임 사이트", "luma": "{name} 모임 Luma",
           "all": "전체 행사 보기", "all_url": "/events/"},
    "en": {"date": "Date", "chapter": "Chapter", "event": "Event", "upcoming": "Upcoming", "posts": "Chapter blogs",
           "none": "Events are added to this list once they are scheduled.", "site": "{name} chapter site", "luma": "{name} chapter on Luma",
           "all": "All events", "all_url": "/en/events/"},
}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "agenticaikorea.org chapter list"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode("utf-8")


def safe(url):
    """허용한 사이트의 https 주소만 링크로 사용한다."""
    parts = urlsplit(url)
    return url if parts.scheme == "https" and parts.hostname in HOSTS else None


def unescape(value):
    return re.sub(r"\\(.)", lambda m: "\n" if m[1] in "nN" else m[1], value)


def parse_ics(text, source):
    if not text.startswith("BEGIN:VCALENDAR") or "END:VCALENDAR" not in text:
        raise ValueError(f"{source}: 캘린더 형식이 아니다")
    text = re.sub(r"\r?\n[ \t]", "", text)
    events = []
    for block in text.split("BEGIN:VEVENT")[1:]:
        field = {}
        for line in block.split("END:VEVENT")[0].splitlines():
            key, sep, value = line.partition(":")
            if sep:
                field.setdefault(key.split(";")[0], value.strip())
        start = field["DTSTART"]
        if start.endswith("Z"):
            day = datetime.strptime(start, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).astimezone(KST).date()
        else:
            day = datetime.strptime(start[:8], "%Y%m%d").date()
        luma = re.search(r"https://luma\.com/[A-Za-z0-9_-]+", unescape(field.get("DESCRIPTION", "")))
        place = unescape(field.get("LOCATION", "")).strip()
        host = urlsplit(place).hostname if re.match(r"https?://", place) else None
        events.append({
            "day": day,
            "title": re.sub(r" · AAIF [^·]+$", "", unescape(field["SUMMARY"])).strip(),
            "page": safe(field.get("URL", "")),
            "luma": luma[0] if luma else None,
            "external": bool(host) and host.removeprefix("www.") not in LUMA_HOSTS,
        })
    return events


def chapter_events(ch):
    """모임 사이트와 Luma에 모두 있는 행사는 Luma 주소로 합치고 모임 사이트 쪽을 남긴다."""
    url = SITE.format(slug=ch["slug"]) + "events.ics"
    events = parse_ics(fetch(url), url)
    if ch["luma"]:
        url = LUMA.format(id=ch["luma"])
        known = {e["luma"] for e in events if e["luma"]}
        events += [e for e in parse_ics(fetch(url), url) if e["luma"] not in known and not e["external"]]
    return [{**e, "ch": ch, "url": e["page"] or e["luma"]} for e in events if e["day"] >= SINCE and (e["page"] or e["luma"])]


def chapter_posts(ch):
    channel = ET.fromstring(fetch(SITE.format(slug=ch["slug"]) + "blog/rss.xml")).find("channel")
    if channel is None:
        raise ValueError(f"{ch['slug']}: RSS 형식이 아니다")
    posts = []
    for item in channel.findall("item"):
        url = safe(item.findtext("link", ""))
        if url:
            posts.append({"day": parsedate_to_datetime(item.findtext("pubDate")).date(), "title": item.findtext("title", ""), "url": url, "ch": ch})
    return posts


def row(item, lang, today):
    t = TEXT[lang]
    tag = f' <span class="tag">{t["upcoming"]}</span>' if item["day"] >= today else ""
    return (f'          <tr><td>{item["day"].isoformat()}{tag}</td><td>{item["ch"][lang]}</td>'
            f'<td><a href="{html.escape(item["url"])}">{html.escape(item["title"])}</a></td></tr>')


def table(items, lang, label, today):
    t = TEXT[lang]
    return "\n".join([
        '      <table class="chapters">',
        f'        <thead><tr><th>{t["date"]}</th><th>{t["chapter"]}</th><th>{label}</th></tr></thead>',
        "        <tbody>", *(row(i, lang, today) for i in items), "        </tbody>", "      </table>"])


def render(lang, events, posts, today):
    t = TEXT[lang]
    parts = [table(events, lang, t["event"], today) if events else f'      <p class="lead">{t["none"]}</p>']
    if posts:
        parts.append(table(posts, lang, t["posts"], date.max))
    links = []
    for ch in CHAPTERS:
        links.append(f'<a href="{SITE.format(slug=ch["slug"])}">{t["site"].format(name=ch[lang])}</a>')
        if ch["luma_page"]:
            links.append(f'<a href="{ch["luma_page"]}">{t["luma"].format(name=ch[lang])}</a>')
    parts.append(f'      <p class="chapter-links">{" ".join(links)}</p>')
    return "\n".join(parts)


def render_home(lang, events, today):
    t = TEXT[lang]
    parts = [table(events[:HOME_ROWS], lang, t["event"], today) if events else f'      <p class="lead">{t["none"]}</p>']
    parts.append(f'      <p class="chapters-more"><a class="more-link" href="{t["all_url"]}">{t["all"]}</a></p>')
    return "\n".join(parts)


def main():
    today = datetime.now(KST).date()
    newest = lambda i: i["day"]
    events = sorted((e for ch in CHAPTERS for e in chapter_events(ch)), key=newest, reverse=True)
    posts = sorted((p for ch in CHAPTERS for p in chapter_posts(ch)), key=newest, reverse=True)
    sources = {}
    for lang in ("ko", "en"):
        path = EVENTS[lang]
        sources[path] = layout.replace_block(path.read_text(encoding="utf-8"), START, END,
                                             render(lang, events, posts, today), str(path.relative_to(layout.ROOT)))
        path = HOMES[lang]
        sources[path] = layout.replace_block(path.read_text(encoding="utf-8"), HOME_START, HOME_END,
                                             render_home(lang, events, today), str(path.relative_to(layout.ROOT)))
    files, stale = build.build_all(sources)
    for path, text in sources.items():  # 소식 블록까지 반영된 첫 화면 원본은 build_all의 결과를 쓴다.
        files.setdefault(path, text)
    print(f"행사 {len(events)}건, 글 {len(posts)}건")
    return build.write(files, stale)


if __name__ == "__main__":
    sys.exit(main())
