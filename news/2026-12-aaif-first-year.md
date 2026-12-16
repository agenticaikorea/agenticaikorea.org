---
title: 에이전틱 AI 재단(AAIF)의 첫해와 한국에서 있었던 일
date: 2026-12-15
author: 조훈
author_en: Hoon Jo
title_en: The Agentic AI Foundation's first year, and what happened in Korea
summary_en: AAIF turned one on December 9, 2026. The post covers the first-year numbers, five things MCP and skills users should check now, AAIF news from Korea, and how to take part in 2027.
---

리눅스 재단 산하 에이전틱 AI 재단(AAIF, Agentic AI Foundation)이 2026년 12월 9일로 발족 1년이 되었습니다. AAIF는 MCP(Model Context Protocol)를 비롯한 에이전틱 AI 분야의 오픈소스 프로젝트를 호스팅하는 재단입니다. 저는 AAIF **앰버서더**(Ambassador)로 활동하고 있는데, AAIF 소식은 대부분 영어로 나오고 한국과 관련된 소식은 여러 곳에 흩어져 있어서 한 번에 보기가 쉽지 않습니다. 그래서 한국의 개발자분들께 도움이 되도록 첫해의 숫자, 해외 소식, 한국 소식 그리고 2027년에 참여할 수 있는 방법을 정리해 보았습니다.

## 숫자로 정리한 AAIF의 첫해

사무총장이 AAIF 블로그에 올린 1주년 글과 agentgateway 6개월 정리 글에 나온 첫해의 숫자를 표로 정리하면 다음과 같습니다.

| 항목 | 첫해의 숫자 |
|---|---|
| 회원사 | 49곳에서 310곳 |
| AAIF가 호스팅하는 프로젝트 | 3개에서 10개 |
| MCP SDK 다운로드 | 누적 50억 회 이상 |
| agentgateway 컨테이너 이미지 풀(pull) | 2026년에 1억 회 이상 |
| 코드 기여자 | 7,027명 |
| 메인테이너(maintainer) | 154명 |
| 앰버서더 | 143명 |
| **지역 모임**(chapter) | 86곳 |

![2026년 1월부터 12월까지 agentgateway 컨테이너 이미지 풀 누적 횟수가 1억 회까지 늘어난 그래프](https://cdn.sanity.io/images/4o10fa7h/production/788ba9a10d2e91f27280aa409e6c60666510cba8-768x475.svg "agentgateway 컨테이너 이미지 풀의 누적 횟수. 출처: AAIF 블로그의 agentgateway 6개월 정리 글")

프로젝트는 MCP, goose 그리고 AGENTS.md 3개로 시작했습니다. 여기에 6월에 agentgateway, 8월에 A2A(Agent2Agent) 그리고 9월에 Agent Router가 더해졌고 10월 22일에는 Agent Skills, Open Responses, OpenEnv 그리고 OpenSandbox 4개가 함께 발표되었습니다.

표의 마지막에 있는 지역 모임은 도시마다 행사를 여는 AAIF의 커뮤니티를 말합니다. 개인적으로는 코드 기여자, 앰버서더 그리고 지역 모임의 숫자를 관심 있게 보았습니다. 이 3가지는 한국에서도 개인이 직접 참여해서 늘릴 수 있는 숫자이기 때문입니다.

## MCP와 스킬 사용자가 지금 확인할 5가지

보안부터 살펴보면 12월 5일에 나온 MCP 참조 서버 v2.7.0이 **보안 권고** 32건을 수정했고 치명 등급 5건은 모두 `mcp-server-git`에 있었습니다. 그런데 12월 11일에 나온 v2.8.0부터 `mcp-server-git`은 저장소에 설정된 필터와 훅을 Git처럼 실행하도록 바뀌었습니다. 그래서 버전을 올리는 것과 함께 이 서버는 신뢰하는 저장소에만 연결하시기 바랍니다. MCP Inspector와 Go SDK에도 보안 수정이 나왔지만 한국어 공지는 찾지 못했습니다. 따라서 버전을 고정해 두셨다면 MCP Inspector는 2.19.0, Go SDK는 1.9.0 이상으로 직접 올리시면 됩니다.

**공급망 사고**도 3건이 보고되었습니다. PyPI의 `zotero-mcp-server` 악성 버전, GitHub의 가짜 MCP 서버 저장소 그리고 트로이 목마를 심은 스킬 사본으로 시작해 공개 스캐너의 안전 판정을 받으며 마켓플레이스와 저장소 480곳 이상으로 번진 공격입니다. MCP 디렉터리의 순위나 스캐너의 통과 판정, 스타 수만 보지 말고 받은 서버와 스킬은 신뢰할 수 없는 코드로 다루시는 게 좋겠습니다.

오픈AI(OpenAI) 등 4개 회사는 12월에 지침과 스킬을 에이전트 사이에서 옮길 수 있게 하자는 **Interoperable Context** 공개 서한을 내고 워킹그룹 참여를 받기 시작했습니다. 서한에 적힌 형식은 MCP, AGENTS.md, Agent Skills 그리고 Agent Plugins이고 지원 기업 목록에는 한국의 솔트룩스도 있습니다. 사용 중인 지침과 스킬이 이 형식인지 확인해 보시면 좋을 것 같고 서한은 공식 한국어판으로도 읽을 수 있습니다.

![OpenAI, Notion, Microsoft, NVIDIA 로고와 함께 상호운용 가능 컨텍스트라는 제목이 적힌 이미지](https://interoperable-context.org/opengraph-image-ko.png "Interoperable Context 서한 한국어판의 대표 이미지. 출처: interoperable-context.org")

페이팔(PayPal)은 10월 8일 글에서 **MCP 게이트웨이** 하나에 서버 200개 가까이를 연결해 직전 한 달간 도구 호출 360만 건 이상을 처리했다고 밝혔습니다. 에이블리도 9월에 IBM의 오픈소스 `mcp-context-forge`를 사용한 게이트웨이 도입기를 공개했는데, 양쪽 모두 권한에 따라 보이는 도구를 제한하고 호출 기록을 남기도록 했습니다. 사내 MCP 서버가 여러 개라면 이 구성을 참고하실 수 있습니다.

![에이전트들이 MCP 게이트웨이 1개를 거쳐 공식 MCP 서버와 사내 MCP 서버로 연결되고 게이트웨이에서 인증, 권한, 감사 로그를 처리하는 구조도](https://img1.kakaocdn.net/thumb/R1280x0.fwebp/?fname=http://t1.kakaocdn.net/brunch/service/user/fqtR/image/7_VMXwCpp61ZC08h3v1adRQ40jY "에이블리가 공개한 사내 MCP 게이트웨이 구조. 출처: 에이블리 팀 블로그")

**MCP for Beginners**는 마이크로소프트(Microsoft)의 MCP 입문 과정인데, 한국어판에는 아직 2025-11-25 스펙이 최신 안정 버전으로 적혀 있지만 영어판은 12월 4일부터 현재 스펙인 2026-07-28 기준으로 바뀌었습니다. 그래서 변경 내용은 영어판 1.1강에서 확인하시면 됩니다. 2026-07-28 스펙은 다음 스펙의 목표일인 2027년 3월 30일까지 현재 버전입니다.

## 8월 회원사 소개부터 12월 정부 발표까지 이어진 한국 소식

공개된 자료로 확인한 한국 소식 4가지를 다음 표에 날짜 순서로 적었습니다.

| 날짜(2026년) | 내용 |
|---|---|
| 8월 13일 | AAIF가 서울에서 낸 보도자료에서 신규 회원으로 갤럭시아머니트리와 한국전자통신연구원을 소개 |
| 9월 9일 | AAIF 서울 모임이 서울 서초의 오픈업(OpenUP)에서 첫 행사를 진행 |
| 11월 30일 | 한국지능정보사회진흥원이 MCP 서버 3종을 추가한 전자정부 표준프레임워크 5.1을 공개했다고 발표 |
| 12월 4일 | 과학기술정보통신부가 'AI 에이전트 마켓플레이스'를 선보인다고 발표 |

이 가운데 한국의 개발자분들께 영향이 가장 클 것으로 보이는 내용은 전자정부 표준프레임워크입니다. 바이라인네트워크 기사에 따르면 한국지능정보사회진흥원 집계로 조달청 발주 정보화 사업의 66.3%에서 이 프레임워크를 활용하고 있다고 합니다. 그래서 공공 사업을 하시는 개발자분들도 MCP를 접하실 일이 많아질 것으로 예상합니다.

추가로 박정환 님과 저는 AAIF 앰버서더 목록에 국가가 한국으로 표시된 2명이고 올해 AAIF 프로젝트를 다룬 한국어 자료를 이어서 공개했습니다. 박정환 님은 10월 23일 PyTorchKR에 새 프로젝트 4개를 설명하는 글을 올렸고 저는 요즘IT에 게이트웨이(10월 21일)와 A2A(11월 4일)를 다룬 글을 기고했습니다. 12월 9일에는 오픈소스 서밋 재팬(Open Source Summit Japan)에서 여러 에이전트의 지시 파일을 AGENTS.md 하나로 합칠 때 얻는 것과 드는 비용을 발표했는데, 같은 지시에서 절차를 스킬로 나누면 토큰이 58% 줄었습니다. 발표 자료, 데모 스크립트 그리고 한국어 녹화 영상도 공개해 두었습니다.

## 서울 모임, 부산 모임 그리고 앰버서더로 참여하는 방법

한국에서 참여하는 방법은 모임 사이트에 있는 내용으로 소개하겠습니다. 서울 모임에는 AAIF 앰버서더인 박정환 님과 제가 오거나이저로 참여하고 있습니다. 사이트는 한국어와 영어로 볼 수 있고 첫 행사의 녹화 영상과 슬라이드도 올려 두었습니다. 이 글을 작성하는 시점에는 다음 행사를 준비하고 있는데, 행사는 무료로 참가할 수 있고 25분 발표나 5분 데모를 제안하는 방법도 있습니다. 그 밖에 장소 제공, 후원 그리고 블로그 기고로도 참여하실 수 있으며 평소에는 AAIF Community Slack의 `#seoul`과 `#korea` 채널에서 이야기를 나누시면 됩니다.

![강의실을 가득 채운 참석자들이 발표 화면을 보고 있는 모습](https://aaif-community.github.io/seoul/events/2026-09-09-agentic-ai-night-seoul/audience.jpg "2026년 9월 9일 AAIF 서울 모임의 첫 행사. 출처: AAIF 서울 모임 사이트")

부산 모임도 사이트가 있고 아직 행사 기록은 없지만 다음 행사를 준비하고 있다고 적혀 있습니다.

모임과 별개로 앰버서더는 신청을 수시로 받고 6월과 1월에 기수를 선정하는데, 다음 선정은 2027년 1월입니다. 앰버서더가 되면 AAIF 프로젝트를 다루는 공개 기여를 매달 1건씩 해야 합니다. 그래서 이미 AAIF 프로젝트로 글을 작성하거나 발표를 하시는 분이라면 신청해 보시기 바랍니다.

## 한국 도시가 없는 2027년 행사 8곳과 1월에 챙길 일정

사무총장은 1주년 글에서 커뮤니티를 키우는 것, 에이전틱 AI 스택을 세계적으로 발전시키는 것 그리고 본보기가 되는 재단이 되는 것을 2027년의 목표로 제시했습니다. 그중 커뮤니티를 키우는 방법으로는 AGNTCon + MCPCon, 지역별 AGNTSummit 그리고 모임 행사를 들었습니다.

2027년 행사는 8곳에서 열리는데, 날짜 순서로 나열하면 샌프란시스코(4월 28~29일), 상하이(5월 12~13일), 시드니(6월 16~17일), 벵갈루루(9월 9~10일), 런던(9월 15~16일), 뉴욕(11월 1~2일), 나이로비(11월 17~18일) 그리고 도쿄(12월 9~10일)입니다. 이 8곳에 한국 도시는 없어서 한국에서는 모임 행사가 AAIF를 직접 접할 수 있는 방법이 될 것으로 보입니다.

![AGNTCon + MCPCon 2027년 4월 28~29일 샌프란시스코 행사 안내 이미지](https://events.linuxfoundation.org/wp-content/uploads/2026/12/AGNTCon-MCPCon-North-America-2027-Social-General-Event2.jpg "2027년 4월 샌프란시스코에서 열리는 AGNTCon + MCPCon North America. 출처: 리눅스 재단 행사 페이지")

가장 먼저 챙기실 일정은 1월에 있는데, 앞에서 말씀드린 앰버서더 선정 그리고 샌프란시스코 행사인 AGNTCon + MCPCon North America의 발표 제안입니다. 발표 제안은 한국 시간으로 1월 19일(화) 오후 4시 59분에 마감됩니다. 해외 행사에 참가하려는 분이라면 8곳 가운데 한국에서 가까운 5월의 상하이 행사와 12월의 도쿄 행사를 일정에 넣어 두시는 것도 좋을 것 같습니다.

2027년에는 더 많은 분들이 모임 행사, 발표 그리고 앰버서더 활동에 참여하여 함께하면 좋겠습니다.

## 출처

- [AAIF 1주년 글(2026년 12월 9일)](https://aaif.io/blog/aaif-turns-one-the-people-building-the-internet-of-agents)
- [AAIF 블로그의 agentgateway 6개월 정리 글](https://aaif.io/blog/six-months-in-the-aaif-agentgateway-s-community-takes-off)
- [AAIF 발족 보도자료(2025년 12월 9일)](https://aaif.io/news/linux-foundation-announces-formation-of-aaif)
- [agentgateway가 AAIF 프로젝트가 된 것을 알리는 글](https://aaif.io/blog/agentgateway-joins-aaif-as-an-open-gateway-for-agentic-ai-infrastructure)
- [A2A가 AAIF 프로젝트가 된 것을 알리는 글](https://aaif.io/blog/a2a-joins-aaif)
- [Agent Router가 AAIF 프로젝트가 된 것을 알리는 글](https://aaif.io/blog/agent-router-joins-aaif)
- [새 프로젝트 4개 발표 보도자료](https://aaif.io/news/agentic-ai-foundation-announces-four-new-projects)
- [MCP 참조 서버 v2.7.0 릴리스 노트](https://github.com/modelcontextprotocol/servers/releases/tag/v2.7.0)
- [MCP 참조 서버 v2.8.0 릴리스 노트](https://github.com/modelcontextprotocol/servers/releases/tag/v2.8.0)
- [MCP Inspector 2.19.0 릴리스 노트](https://github.com/modelcontextprotocol/inspector/releases/tag/2.19.0)
- [MCP Go SDK 보안 권고](https://github.com/modelcontextprotocol/go-sdk/security/advisories/GHSA-gmc3-mcxv-gqgv)
- [zotero-mcp-server 악성 버전을 분석한 Endor Labs 글](https://www.endorlabs.com/learn/zotero-mcp-server-0-18-1-a-hijacked-maintainer-account-turned-a-popular-mcp-server-into-a-macos-and-windows-dropper)
- [가짜 MCP 서버 저장소를 다룬 StepSecurity 글](https://www.stepsecurity.io/blog/miou-malicious-mcp-servers-after-disclosure)
- [스킬의 트로이 목마 사본을 다룬 CSO Online 기사](https://www.csoonline.com/article/4254936/trojanized-ai-coding-skills-steal-credentials-and-propagate-malware.html)
- [Interoperable Context 공개 서한](https://interoperable-context.org)
- [Interoperable Context 공개 서한 한국어판](https://interoperable-context.org/ko/letter)
- [페이팔의 MCP 게이트웨이 운영 글](https://developer.paypal.com/community/blog/PayPal_MCP_Gateway)
- [에이블리의 MCP 게이트웨이 도입기](https://brunch.co.kr/@ably-team/62)
- [MCP for Beginners 영어판 안내](https://github.com/microsoft/mcp-for-beginners/blob/main/README.md)
- [MCP for Beginners 한국어판 안내](https://github.com/microsoft/mcp-for-beginners/blob/main/translations/ko/README.md)
- [현재 MCP 스펙 버전 안내](https://modelcontextprotocol.io/specification/versioning)
- [다음 MCP 스펙 일정을 알리는 MCP 블로그 글](https://blog.modelcontextprotocol.io/posts/mcp-release-cycle/)
- [신규 회원 57곳을 알리는 AAIF 보도자료](https://aaif.io/news/agentic-ai-foundation-welcomes-57-new-members)
- [서울 모임 첫 행사 페이지](https://aaif-community.github.io/seoul/events/2026-09-09-agentic-ai-night-seoul/)
- [AAIF 앰버서더 목록](https://aaif.io/ambassadors)
- [전자정부 표준프레임워크 5.1을 다룬 바이라인네트워크 기사](https://byline.network/2026/11/30-630/)
- [AI 에이전트 마켓플레이스를 알리는 과학기술정보통신부 보도자료(KDI 경제정책정보 게재)](https://eiec.kdi.re.kr/policy/materialView.do?num=290799)
- [AAIF 서울 모임 사이트](https://aaif-community.github.io/seoul/)
- [AAIF 서울 모임 참여 안내](https://aaif-community.github.io/seoul/join/)
- [AAIF 부산 모임 사이트](https://aaif-community.github.io/busan/)
- [새 프로젝트 4개를 설명한 박정환 님의 PyTorchKR 글](https://discuss.pytorch.kr/t/aaif-agent-skills-open-responses-openenv-opensandbox-10/12275)
- [AAIF 앰버서더 프로그램 안내](https://aaif.io/learn-more-about-the-program)
- [AAIF 행사 페이지](https://aaif.io/events)
- [AGNTCon + MCPCon North America 발표 제안 안내](https://events.linuxfoundation.org/agntcon-mcpcon-north-america/program/cfp/)
- [요즘IT 기고: 에이전틱 AI 세계에서 게이트웨이는 어떤 의미를 가질까요?](https://yozm.wishket.com/magazine/detail/3999/)
- [요즘IT 기고: A2A 도입 전에 확인할 것 7가지](https://yozm.wishket.com/magazine/detail/4024/)
- [Open Source Summit Japan 2026 발표 일정 페이지](https://ossjapan2026.sched.com/event/2YNTQ)
- [발표 자료와 데모 스크립트](https://github.com/sysnet4admin/talks/tree/main/OSSummit/2026-Japan)
- [같은 발표의 한국어 녹화 영상](https://youtu.be/H19LoKqxoSw)
