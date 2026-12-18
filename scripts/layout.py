"""사이트 공용 부분: 탭 메뉴, 머리글, 바닥글, 페이지 원본 읽기.

페이지 본문의 원본은 site/pages/{ko,en}/<이름>.html에 있다. 파일 맨 앞의 주석에 title과 description을 적는다.
이 모듈이 공용 머리글과 바닥글을 붙여 public/ 아래의 실제 페이지를 만든다. 표준 라이브러리만 사용한다.
"""
import hashlib
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
PAGES = ROOT / "site" / "pages"
CSS = PUBLIC / "assets" / "site.css"
SITE = "https://agenticaikorea.org"

# (이름, 한국어 탭, 영어 탭). 주소는 /<이름>/, 영어는 /en/<이름>/이다. 순서가 메뉴 순서다.
TABS = [
    ("about", "소개", "About"),
    ("news", "소식", "News"),
    ("events", "행사", "Events"),
    ("projects", "프로젝트", "Projects"),
    ("study", "스터디", "Study Groups"),
    ("resources", "자료", "Resources"),
]
JOIN = ("join", "참여하기", "Join")
LABELS = {
    "ko": {"menu": "메뉴", "nav": "사이트 메뉴", "lang": "English", "lang_code": "en", "home": "첫 화면", "logo": "Agentic AI Korea 로고",
           "run": "운영: AAIF 앰버서더", "hoon": "조훈", "jh": "박정환"},
    "en": {"menu": "Menu", "nav": "Site menu", "lang": "한국어", "lang_code": "ko", "home": "Home", "logo": "Agentic AI Korea logo",
           "run": "Run by AAIF ambassadors", "hoon": "Hoon Jo", "jh": "Junghwan Park"},
}
GITHUB_ICON = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 0c4.42 0 8 3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-1.32-.27-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2-.82-2.2-.82-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A7.995 7.995 0 0 1 0 8c0-4.42 3.58-8 8-8Z"/></svg>'
MAIL_ICON = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1.75 2h12.5c.966 0 1.75.784 1.75 1.75v8.5A1.75 1.75 0 0 1 14.25 14H1.75A1.75 1.75 0 0 1 0 12.25v-8.5C0 2.784.784 2 1.75 2ZM1.5 12.251c0 .138.112.25.25.25h12.5a.25.25 0 0 0 .25-.25V5.809L8.38 9.397a.75.75 0 0 1-.76 0L1.5 5.809v6.442Zm13-8.181v-.32a.25.25 0 0 0-.25-.25H1.75a.25.25 0 0 0-.25.25v.32L8 7.88Z"/></svg>'
KAKAO_ICON = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1.75 1h8.5c.966 0 1.75.784 1.75 1.75v5.5A1.75 1.75 0 0 1 10.25 10H7.061l-2.574 2.573A1.458 1.458 0 0 1 2 11.543V10h-.25A1.75 1.75 0 0 1 0 8.25v-5.5C0 1.784.784 1 1.75 1ZM1.5 2.75v5.5c0 .138.112.25.25.25h1a.75.75 0 0 1 .75.75v2.19l2.72-2.72a.749.749 0 0 1 .53-.22h3.5a.25.25 0 0 0 .25-.25v-5.5a.25.25 0 0 0-.25-.25h-8.5a.25.25 0 0 0-.25.25Zm13 2a.25.25 0 0 0-.25-.25h-.5a.75.75 0 0 1 0-1.5h.5c.966 0 1.75.784 1.75 1.75v5.5A1.75 1.75 0 0 1 14.25 12H14v1.543a1.458 1.458 0 0 1-2.487 1.03L9.22 12.28a.749.749 0 0 1 .326-1.275.749.749 0 0 1 .734.215l2.22 2.22v-2.19a.75.75 0 0 1 .75-.75h1a.25.25 0 0 0 .25-.25Z"/></svg>'
DISCORD_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.317 4.3698a19.7913 19.7913 0 00-4.8851-1.5152.0741.0741 0 00-.0785.0371c-.211.3753-.4447.8648-.6083 1.2495-1.8447-.2762-3.68-.2762-5.4868 0-.1636-.3933-.4058-.8742-.6177-1.2495a.077.077 0 00-.0785-.037 19.7363 19.7363 0 00-4.8852 1.515.0699.0699 0 00-.0321.0277C.5334 9.0458-.319 13.5799.0992 18.0578a.0824.0824 0 00.0312.0561c2.0528 1.5076 4.0413 2.4228 5.9929 3.0294a.0777.0777 0 00.0842-.0276c.4616-.6304.8731-1.2952 1.226-1.9942a.076.076 0 00-.0416-.1057c-.6528-.2476-1.2743-.5495-1.8722-.8923a.077.077 0 01-.0076-.1277c.1258-.0943.2517-.1923.3718-.2914a.0743.0743 0 01.0776-.0105c3.9278 1.7933 8.18 1.7933 12.0614 0a.0739.0739 0 01.0785.0095c.1202.099.246.1981.3728.2924a.077.077 0 01-.0066.1276 12.2986 12.2986 0 01-1.873.8914.0766.0766 0 00-.0407.1067c.3604.698.7719 1.3628 1.225 1.9932a.076.076 0 00.0842.0286c1.961-.6067 3.9495-1.5219 6.0023-3.0294a.077.077 0 00.0313-.0552c.5004-5.177-.8382-9.6739-3.5485-13.6604a.061.061 0 00-.0312-.0286zM8.02 15.3312c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9555-2.4189 2.157-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.9555 2.4189-2.1569 2.4189zm7.9748 0c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9554-2.4189 2.1569-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.946 2.4189-2.1568 2.4189Z"/></svg>'


def esc(text):
    return html.escape(text, quote=True)


def url_for(lang, name):
    """원본 이름을 사이트 주소로 바꾼다. home은 첫 화면, 404는 오류 페이지다."""
    prefix = "/en" if lang == "en" else ""
    if name == "home":
        return prefix + "/"
    if name == "404":
        return prefix + "/404.html"
    return f"{prefix}/{name}/"


def public_path(lang, name):
    base = PUBLIC / "en" if lang == "en" else PUBLIC
    if name == "home":
        return base / "index.html"
    if name == "404":
        return base / "404.html"
    return base / name / "index.html"


def read_fragment(text, where):
    """맨 앞 주석의 '이름: 값' 줄을 읽고 나머지를 본문으로 돌려준다."""
    if not text.startswith("<!--\n") or "\n-->\n" not in text:
        raise ValueError(f"{where}: 맨 앞에 title과 description을 적은 주석이 없다")
    head, body = text[5:].split("\n-->\n", 1)
    meta = {}
    for line in head.splitlines():
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"{where}: 주석 줄은 '이름: 값' 형식이어야 한다: {line}")
        meta[key.strip()] = value.strip()
    for key in ("title", "description"):
        if not meta.get(key):
            raise ValueError(f"{where}: 주석에 {key}가 없다")
    return meta, body.strip("\n")


def css_href():
    digest = hashlib.sha256(CSS.read_bytes()).hexdigest()[:10]
    return f"/assets/site.css?v={digest}"


def header(lang, tab, other):
    t = LABELS[lang]
    home = url_for(lang, "home")
    links = []
    for name, ko, en in TABS:
        current = ' aria-current="page"' if name == tab else ""
        links.append(f'<a href="{url_for(lang, name)}"{current}>{ko if lang == "ko" else en}</a>')
    join_current = ' aria-current="page"' if tab == JOIN[0] else ""
    join = f'<a class="join-btn" href="{url_for(lang, JOIN[0])}"{join_current}>{JOIN[1] if lang == "ko" else JOIN[2]}</a>'
    other = other or url_for(t["lang_code"], "home")
    return f"""<header class="site">
  <div class="wrap bar">
    <a class="brand" href="{home}"><img src="/assets/logo-512.png" alt="" width="36" height="36"><span>Agentic AI Korea</span></a>
    <input type="checkbox" id="menu-toggle" class="menu-toggle">
    <label for="menu-toggle" class="menu-btn"><span class="sr">{t["menu"]}</span><i></i></label>
    <nav class="tabs" aria-label="{t["nav"]}">
      {"".join(links)}
      {join}
    </nav>
    <a class="lang-switch" href="{other}" hreflang="{t["lang_code"]}" lang="{t["lang_code"]}">{t["lang"]}</a>
  </div>
</header>"""


def footer(lang):
    t = LABELS[lang]
    return f"""<footer>
  <div class="wrap">
    <div>
      <p>© 2026 Agentic AI Korea</p>
      <p>{t["run"]} <a href="https://www.linkedin.com/in/hoonjo/">{t["hoon"]}</a>, <a href="https://www.linkedin.com/in/9bow/">{t["jh"]}</a></p>
    </div>
    <div class="links">
      <p><a href="https://github.com/agenticaikorea">{GITHUB_ICON}GitHub</a></p>
      <p><a href="mailto:contact@agenticaikorea.org">{MAIL_ICON}contact@agenticaikorea.org</a></p>
    </div>
  </div>
</footer>"""


def layout(lang, path, title, description, body, tab=None, other=None, kind="website", body_class=""):
    """완성된 HTML 페이지를 만든다. other는 다른 언어의 같은 페이지 주소다."""
    url = SITE + path
    alt = ""
    if other:
        ko, en = (path, other) if lang == "ko" else (other, path)
        alt = (f'<link rel="alternate" hreflang="ko" href="{SITE}{ko}">\n'
               f'<link rel="alternate" hreflang="en" href="{SITE}{en}">\n')
        if ko == "/":
            alt += f'<link rel="alternate" hreflang="x-default" href="{SITE}/">\n'
    cls = f' class="{body_class}"' if body_class else ""
    locale = "en_US" if lang == "en" else "ko_KR"
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="only light">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{alt}<link rel="canonical" href="{url}">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<meta property="og:type" content="{kind}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:image" content="{SITE}/assets/og-image.png">
<meta property="og:locale" content="{locale}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="{css_href()}">
</head>
<body{cls}>
{header(lang, tab, other)}
{body}
{footer(lang)}
</body>
</html>
"""


def page_title(meta, lang, name):
    return "Agentic AI Korea" if name == "home" else f'{meta["title"]} | Agentic AI Korea'


def build_pages(overrides=None):
    """site/pages의 원본으로 public의 페이지를 만든다. overrides는 아직 저장하지 않은 원본(경로: 내용)이다."""
    overrides = overrides or {}
    files = {}
    for lang in ("ko", "en"):
        for src in sorted((PAGES / lang).glob("*.html")):
            name = src.stem
            text = overrides.get(src) or src.read_text(encoding="utf-8")
            meta, body = read_fragment(text, f"{src.relative_to(ROOT)}")
            body = body.replace("{{icon:kakao}}", KAKAO_ICON).replace("{{icon:discord}}", DISCORD_ICON)
            if "{{" in body:
                raise ValueError(f"{src.relative_to(ROOT)}: 알 수 없는 {{{{...}}}} 표시가 있다")
            other_lang = "en" if lang == "ko" else "ko"
            other = url_for(other_lang, name) if (PAGES / other_lang / src.name).exists() and name != "404" else None
            tab = name if name in {t[0] for t in TABS} | {JOIN[0]} else None
            files[public_path(lang, name)] = layout(
                lang, url_for(lang, name), page_title(meta, lang, name), meta["description"], body,
                tab=tab, other=other, body_class=meta.get("body_class", ""))
    return files


def replace_block(text, start, end, block, where):
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"{where}: {start}, {end} 표시가 1개씩 있어야 한다")
    head, rest = text.split(start)
    indent = head[head.rfind("\n") + 1:]
    return head + start + "\n" + block + "\n" + indent + end + rest.split(end)[1]
