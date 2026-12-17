#!/usr/bin/env python3
"""사이트 전체를 다시 만든다.

site/pages의 탭 페이지 원본, news/의 소식 글로 public/의 페이지를 만든다. 공용 머리글, 탭 메뉴, 바닥글은 layout.py에 있다.
public/ 아래의 페이지 파일(index.html, 404.html)은 이 스크립트가 만든 결과라 직접 수정하지 않는다.

  python3 -B scripts/build.py           # 페이지를 다시 만든다
  python3 -B scripts/build.py --check   # 만들어 둔 페이지가 원본과 같은지만 확인한다
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_news  # noqa: E402
import layout  # noqa: E402


def build_all(sources=None):
    """sources: 아직 저장하지 않은 원본(경로: 내용). 모임 행사 갱신처럼 원본을 바꾼 뒤 사이트를 만들 때 사용한다."""
    sources = dict(sources or {})
    news_files, stale = build_news.build(sources)
    sources.update({p: t for p, t in news_files.items() if layout.PAGES in p.parents})
    files = dict(news_files)
    files.update(layout.build_pages(sources))
    return files, stale


def write(files, stale, check=False):
    changed = [f for f, text in files.items() if not f.exists() or f.read_text(encoding="utf-8") != text]
    if check:
        for f in changed:
            print(f"원본과 다르다: {f.relative_to(layout.ROOT)}", file=sys.stderr)
        for d in stale:
            print(f"원고가 없는 소식 페이지: {d.relative_to(layout.ROOT)}", file=sys.stderr)
        return 1 if changed or stale else 0
    for f in changed:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(files[f], encoding="utf-8")
        print(f"저장: {f.relative_to(layout.ROOT)}")
    for d in stale:
        print(f"원고가 없는 소식 페이지가 남아 있다. 지울지 확인한다: {d.relative_to(layout.ROOT)}", file=sys.stderr)
    print(f"페이지 {sum(1 for f in files if layout.PUBLIC in f.parents)}개, 바뀐 파일 {len(changed)}개")
    return 0


def main(argv):
    try:
        files, stale = build_all()
    except ValueError as e:
        print(f"실패: {e}", file=sys.stderr)
        return 1
    return write(files, stale, check="--check" in argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
