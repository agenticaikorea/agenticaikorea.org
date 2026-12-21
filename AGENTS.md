# agenticaikorea.org

Agentic AI Korea 커뮤니티 웹사이트 저장소다. 이 저장소는 공개 저장소이고 이 파일도 공개된다.

## 구성

- 사이트 생성기 없는 정적 사이트다. 표준 라이브러리 파이썬 스크립트가 원본을 읽어 `public/`의 페이지를 만들고 그 결과를 커밋한다.
- 위쪽 탭은 소개(`/about/`), 소식(`/news/`), 행사(`/events/`), 프로젝트(`/projects/`), 스터디(`/study/`), 자료(`/resources/`)이고 오른쪽 끝에
  참여하기 버튼(`/join/`)이 있다. 영어는 같은 주소를 `/en/` 아래에 둔다(2026-12-17). 탭 이름, 순서, 개수는 바꿀 수 있지만 주소는 공유되고 검색에 남으므로
  바꾸지 않는다. 탭 목록은 `scripts/layout.py`의 `TABS`에 있다.
- 탭 페이지의 본문 원본은 `site/pages/ko/<이름>.html`과 `site/pages/en/<이름>.html`이다. 첫 화면은 `home.html`, 오류 페이지는 `404.html`이다.
  파일 맨 앞의 주석에 `title`과 `description`을 적는다. 카카오톡과 디스코드 아이콘은 `{{icon:kakao}}`, `{{icon:discord}}`로 적는다.
  머리글, 탭 메뉴, 언어 전환, 바닥글은 `scripts/layout.py`가 붙인다. 스타일은 `public/assets/site.css` 1개다.
- 원본이나 스타일을 바꾼 뒤 `python3 -B scripts/build.py`를 실행한다. `public/`의 `index.html`과 `404.html`은 이 스크립트가 만든 결과라
  직접 수정하지 않는다. `python3 -B scripts/build.py --check`는 만들어 둔 페이지가 원본과 같은지만 확인한다.
- 사이트에 올라가는 파일은 `public/` 안에만 둔다. `public/` 밖의 파일(이 파일, README, `site/`, `scripts/` 등)은 사이트 주소로 열리지 않는다.
- 배포는 Cloudflare Workers(정적 자산)로 한다. 첫 배포는 운영자가 직접 하고 그 뒤로는 Workers Builds가 `main`
  브랜치에 푸시될 때마다 자동으로 배포한다. Worker 설정은 `wrangler.jsonc`이고 Worker 이름 `agenticaikorea-org`는
  Cloudflare 쪽 이름과 같아야 한다. 사용자 도메인 `agenticaikorea.org`도 이 파일의 `routes`로 지정한다.
  이 파일에 계정 값과 토큰을 넣지 않는다. DNS 레코드, 메일 같은 Cloudflare 계정 쪽 설정은 이 저장소에서 하지 않는다.
- 원본을 수정하고 `build.py`로 페이지를 만든 뒤 `main`에 push하면 된다. `wrangler.jsonc`의 `name`, `routes`, 바인딩(KV, D1, R2 등)을
  바꾸려면 push 전에 Cloudflare 계정을 관리하는 운영자(조훈)에게 먼저 알린다. 빌드에 사용하는 토큰은 이 도메인과 Worker 배포에
  필요한 권한만 가지고 있어서 바인딩을 더하면 권한이 없어 빌드가 실패한다. 빌드가 실패해도 공개 사이트는 이전 버전이 유지된다.
  `compatibility_date`처럼 Cloudflare 자원에 영향이 없는 값은 알리지 않아도 된다.
- 공개 전에 확인하려면 `main`이 아닌 브랜치에서 작업하고 `main`으로 PR을 연다. Workers Builds가 그 브랜치의 미리 보기를 만들고
  주소는 `<브랜치 이름>-agenticaikorea-org.<계정의 workers.dev 서브도메인>.workers.dev` 형태다. PR에 주소 댓글은 달리지 않는다.
  브랜치 이름은 소문자와 하이픈으로 짓는다. 미리 보기 주소는 아는 사람 누구나 열 수 있고 검색 엔진에는 노출되지 않는다.
- `wrangler.jsonc`에는 `"workers_dev": false`와 `"preview_urls": true`를 적어 둔다. 적지 않으면 운영 배포 때 미리 보기 주소가
  꺼진다. `workers_dev`는 공개 사이트와 같은 내용이 workers.dev 주소로 따로 열리지 않게 끈 값이다. 이 값들을 바꾸려면 운영자에게
  먼저 알린다.
- 한국어 페이지는 `/`, 영어 페이지는 `/en/`에 둔다. 머리글 오른쪽의 English/한국어 링크는 같은 탭의 다른 언어 페이지로 간다. 브라우저 언어로 자동 전환하지 않는다.
  영어로 내용을 모두 옮기는 탭은 소개, 행사, 프로젝트, 자료, 참여하기다. 소식은 제목과 요약만, 스터디는 소개만 영어로 둔다.
  행사 후기 같은 게시물은 한국어로만 올린다. 게시물을 올리면 `/en/` 첫 화면 목록에 영어 제목과 한두 줄 요약을 더하고
  한국어 글이라고 표시한다. 영어판이 없는 한국어 게시물의 English 버튼은 `/en/`으로 연결한다.
- AAIF 모임(chapter) 행사 목록은 `scripts/update_chapters.py`가 만든다. 행사 탭 원본(`events.html`)의 `chapters:start`와 `chapters:end` 사이에는
  전체 목록, 첫 화면 원본(`home.html`)의 `chapters-home:start`와 `chapters-home:end` 사이에는 최근 행사 3개가 들어간다. 이 표시 사이는 직접 수정하지 않는다.
  스크립트는 원본을 바꾼 뒤 `build.py`로 페이지를 다시 만든다. `.github/workflows/update-chapters.yml`이 하루에 1번 모임 사이트의 `events.ics`, `blog/rss.xml`과 Luma 캘린더를
  읽고 바뀐 것이 있을 때만 `main`에 커밋한다. 하나라도 읽지 못하면 목록을 그대로 둔다. 모임을 더하려면 스크립트의 `CHAPTERS`를 수정한다.
  행사의 본문은 복사하지 않고 제목, 날짜, 모임, 링크만 보여 준다.
  목록에는 국내 모임 행사만 넣는다. 재단은 모임의 Luma 캘린더에 해외 콘퍼런스(AGNTCon + MCPCon 등)를 함께 올리는데, 장소 칸이 Luma가 아닌
  다른 사이트의 행사 페이지 주소인 행사는 스크립트가 뺀다. 재단 행사는 행사 탭에서 재단 행사 페이지(`https://aaif.io/events/`)로 안내한다(2026-12-22).
  한국어 문구에서 AAIF chapter는 "모임"으로 적고 영어는 "Chapter" 그대로 둔다(2026-12-13).
- 소식 글은 `news/<YYYY-MM>-<이름>.md`에 둔다(이름은 소문자, 숫자, 하이픈). 머리말에 `title`, `date`(YYYY-MM-DD), `author`,
  `title_en`, `summary_en`을 적고 필요하면 `summary`, `author_en`을 더한다. `summary`가 없으면 첫 문단의 앞 2문장이 목록과 첫 화면에 나온다.
  주소는 `/news/<YYYY-MM>-<이름>/`이다. 글은 한국어로만 올린다. 영어 쪽에는 `/en/` 첫 화면에 최근 글 1편, `/en/news/` 목록에 모든 글의 영어 제목과
  요약을 보여 주고 한국어 글로 연결한다.
- 글을 넣거나 수정한 뒤 `python3 -B scripts/build_news.py`를 실행한다(`build.py`와 같다). 글 페이지, `/news/`와 `/en/news/` 목록, 첫 화면 원본의
  `news:start`와 `news:end` 사이를 다시 만들고 사이트 전체를 다시 만든다. 이 부분은 직접 수정하지 않는다. `python3 -B scripts/build_news.py --check`는
  만들어 둔 페이지가 원고와 같은지만 확인한다. 그다음 브랜치에서 PR을 열고 미리 보기를 운영자가 확인한 뒤 병합한다.
- 소식 글에 사용할 수 있는 마크다운은 제목(`##`, `###`), 문단, 굵게, 코드, 링크, 그림, 표, 목록(`-`)이다. 인용, 코드 블록, 번호 목록,
  HTML이 나오면 스크립트가 페이지를 만들지 않고 줄 번호를 알려 준다. 취소선은 지원하지 않아서 "28~29일"의 "~"가 그대로 나온다.
  그림은 사이트에 올리지 않고 원래 주소를 건다. `![대체 문구](주소 "설명")`이 그림과 설명으로 바뀐다. `## 출처` 다음 목록은 작은 글씨로
  나온다.
- 로고는 `public/assets/`에 둔다. 로고 원본과 생성 스크립트는 운영진의 비공개 저장소에 있다.

## 지킬 것

- 이 저장소의 파일, 커밋 메시지, 이슈에 비공개 저장소 이름, 로컬 절대 경로, 연락처, 예산, 영수증을 적지 않는다.
- 에이전틱 AI 재단(AAIF)의 로고 마크는 재단의 허락을 먼저 받은 뒤에만 넣는다.
- 라이선스는 코드가 Apache-2.0, 글과 직접 만든 그림이 CC BY 4.0이다(2026-12-20). 다른 사람에게 권리가 있는 사진, 그림, 글꼴 또는 로고를 더하면 README의 "라이선스를
  적용하지 않는 것" 표에 파일과 권리자를 더한다. 사진은 촬영자의 동의가 있어야 하고 얼굴이 나온 사람의 동의도 확인한다.
- 색은 검정 `#000000`, 흰색 `#FFFFFF`, 강조 주황 `#FF702D`를 기본으로 한다. 글꼴은 Instrument Sans다.
- 사이트에 실리는 한국어 문구는 운영자 명의로 나가는 글이다. 문구를 바꾸면 운영자의 검토를 받은 뒤 푸시한다.
- 자격증 할인 배너는 운영자 개인 사이트(`promo.kuberneteslab.dev`)로 연결한다. 할인율과 기간은 그 사이트의 공개
  정보만 사용하고 다른 할인 경로와 비교하는 문장을 넣지 않는다.
  배너 그림은 `public/assets/lf-cert-ko.png`에 사본을 둔다. 광고 차단 목록(EasyList의 `://promo.` 규칙)이 다른 사이트의 `promo.`
  주소 그림을 막아서 원래 주소를 걸면 차단 프로그램을 사용하는 방문자에게 배너가 보이지 않는다(2026-12-15 확인). 원래 그림
  (`https://promo.kuberneteslab.dev/images/readme/banner-ko-light.png`)이 바뀌면 사본도 바꾼다. 링크는 그 사이트로 그대로 건다.

## 용어

"에이전틱 AI"와 "AI 에이전트"는 뜻이 달라서 용도에 따라 나눠 사용한다(2026-12-16). 에이전틱 AI 재단도 분야는 "agentic AI", 프로젝트가 다루는
대상은 "AI agents"로 나눠 사용한다.

| 용도 | 한국어 | 영어 | 예 |
|---|---|---|---|
| 고유명사 | 그대로 둔다 | 그대로 둔다 | Agentic AI Korea, 에이전틱 AI 재단(Agentic AI Foundation), Agentic AI Night Seoul |
| 분야, 흐름, 소식 | 에이전틱 AI | agentic AI | "AAIF와 에이전틱 AI 소식", "에이전틱 AI 분야의 오픈소스 프로젝트" |
| 실제로 동작하는 소프트웨어 | AI 에이전트 | AI agent | "AI 에이전트끼리 통신하고 협업하도록 하는 오픈 프로토콜" |
| 커뮤니티가 다루는 범위 | AI 에이전트 오픈소스 | open source for AI agents | 첫 화면 소개 문장, Discord 카드 |

- 커뮤니티 이름은 분야(Agentic AI)로 지었다. 무엇을 하는 곳인지는 읽기 쉬운 "AI 에이전트 오픈소스"로 풀어서 설명한다.
- 같은 문장의 한국어와 영어는 같은 쪽 용어로 맞춘다.
- 영어의 agentic AI는 일반 명사라 문장 안에서는 소문자로 적는다("AAIF and agentic AI news"). 제목, 헤딩, 탭, 버튼처럼 단어마다 대문자로 적는
  자리에서는 "Agentic AI"로 적는다("Agentic AI News"). 에이전틱 AI 재단과 리눅스 재단도 이렇게 적는다(2026-12-16 확인).
