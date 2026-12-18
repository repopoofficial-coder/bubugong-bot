# 부부공 주간 제작 플레이북 (매주 월요일 10:00 예약 실행용)

매주 월요일 오전 10시(KST)에 **다음 주 월~토 6개** 게시물을 만들어 `bubugong-bot/posts/날짜/`에 올린다.
예: 12/14(월) 실행 → 12/21(월)~12/26(토) 제작. 일요일은 쉬는 날(보충이 필요할 때만).
봇이 각 날짜 06:30에 텔레그램 검수를 보내고, 11:00까지 답이 없으면 자동 업로드한다.

## 0. 준비
```
cd <저장소> && bash studio/setup.sh      # /home/claude/busan, /home/claude/repo-bot 연결 + 데이터 압축 해제
cd /home/claude/busan/insta
```
- 글꼴: `insta/fonts/BlackHanSans-Regular.ttf` + 시스템 Noto Sans/Serif CJK. 렌더는 headless chrome, 릴스는 ffmpeg.
- 데이터: `data/sale.pkl`, `rent.pkl`(국토부 실거래, 2026-11까지), `cx_features.pkl`(단지 특성: 준공·세대수·역 거리 등).
  매주 일요일 22:00 GitHub Actions `data` 워크플로가 국토부 API(Secret DATA_GO_KR_KEY)로 sale/rent.pkl.xz 를 갱신한다.
  최근 달은 신고가 덜 들어와 있으니 "N월 신고분 기준"이라고 밝힌다. 진행 중인 달은 순위에 쓰지 않는다.
- 이미 `posts/`에 있는 날짜는 건드리지 않는다. 이미 게시된(state.json published) 날짜는 절대 수정 금지.

## 1. 요일별 시리즈
| 요일 | 시리즈 | 표지 칩 |
|---|---|---|
| 월 | 실거래 TOP5 (지난달 거래 많은 단지, 세대수 100 미만·당해 준공 제외) | 부부공 실거래 TOP5 |
| 화 | 재개발·재건축 (구역 하나 또는 구 하나, 단계·분담금·실거래) | 부부공 재개발·재건축 |
| 수 | 교통 (노선 일정 + 역 800m 단지 실거래 + 경남 쪽 영향) | 부부공 교통 |
| 목 | 조건으로 찾기 / 점수로 읽기 (조건 필터, busan-score.store 안내) | 부부공 조건으로 찾기 |
| 금 | 분양 캘린더. 그 주 부산 청약·발표·계약이 없으면 "분양 그 후" | 부부공 분양 그 후 |
| 토 | A vs B (같은 가격대 두 단지 또는 두 지역) | 부부공 A vs B |

12월 남은 주제(참고): 12/22 원도심 재개발, 12/23 도시철도망 2차 계획, 12/24 신축 vs 구축, 12/25 분양 그 후, 12/26 A vs B,
12/28 TOP5, 12/29 2026 정비 결산, 12/30 양산선 D-1 + 2027 교통, 12/31 2026 결산.

### 저녁 슬롯 (2026-12-14 추가)
- 하루 두 번째 게시물은 `posts/날짜-pm/`(형식은 아침과 같음, 릴스 포함). 봇이 15:00 검수 → 18:00 자동 업로드(수정 시 20:30, 마감 22:00).
- 저녁 게시물 표지는 항상 흰 표지(아침 노랑과 이어지지 않게). 분석표 파일은 `docs/r/날짜-pm-slug.html`.
- 2026-12-16~12-31: 구별 2026 결산 16편. `insta/make_gu_2026.py` + `insta/gu_cfg_2026.py`(구별 이슈·출처).

## 2. 만드는 법
- 템플릿: `make_week_1214.py`를 복사해 `make_week_MMDD.py`로 만든다. 날짜마다 함수 하나가 slides·caption·tags·report를 돌려준다.
- 실행: `python3 make_week_MMDD.py` → `out_posts/날짜/`(01~06.png, caption.txt, comment.txt, report.txt, reel.mp4)와
  `/home/claude/repo-bot/docs/r/날짜-slug.html`(분석표) 생성.
- 릴스(2026-12-17 결정): 카드 넘김 영상이 아니라 **요약 표지 한 장을 8~9초로 움직인 영상**(`make_summary_reel.build(spec)`, 템플릿이 summary.json과 reel.mp4를 자동 생성). 제목 → 숫자 3칸 차례로 → 한 줄 결론 → '게시물 · 분석표 DM' 안내. 다른 스크립트로 만든 게시물도 summary.json(chip·kicker·title·nums·line·paper)을 만들어 같은 방식으로.
- **후킹 첫 장(2026-12-18 사용자 확정)**: 1장 = `c.hook_plain(문장)` 흰 바탕·로고/칩/근거 없음, 문장만 Black Han Sans 150px, 핵심 말만 노랑 형광(`<span class="hl">`). 3~4줄, 숫자로 증명되는 말, 결론은 다 말하지 않기(궁금증·통념 뒤집기·손해 틀). 투자 권유·정치·과장 금지. 그 뒤가 요약 표지와 본문.
  summary.json 에 `hook`(같은 문장), `hook_plain: true` → 릴스 첫 1.3초도 같은 흰 화면. 캡션 첫 줄 = 같은 문장(태그 없이).
- 스토리(2026-12-18): make_summary_reel.build 가 reel.mp4 옆에 story_01.png(후킹)·story_02.png(요약+DM 안내)를 자동 생성 → 봇이 카드뉴스 게시 직후 스토리 2장 자동 게시(STORY_MODE=off 로 끔).
- 장 구성(6장 + 후킹 1장 = 7장): ① `c.summary_cover`(요약 표지: 큰 제목 + 숫자 3칸 + 한 줄 결론) ②~⑤ `c.page` 본문 ⑥ 정리 + 분석표 안내(note=투자 권유 아님).
- 표지 색: 짝수일 흰 표지, 홀수일 노랑 표지(번갈아). 노랑만 연속으로 쓰지 않는다(사용자 지시: 전부 노랑이면 눈 아픔). make_week 템플릿의 SC()가 자동 처리.
- 숫자 3칸·한 줄 결론은 표지만 봐도 결론이 보이게. 표지 제목 글꼴(Black Han Sans)에 ㎡ 금지(84타입으로), "TOP5"처럼 숫자 5를 영문 뒤에 붙이지 않는다.
- 막대(`c.bars`)는 최대 5개, 표(`c.rows`) 오른쪽 값은 짧게(한 줄).
- 분석표: `report_base.page(...)` — 한 줄 결론 필수, 섹션 4~6개, 출처·한계 명시. 등급·점수 금지("중위값", "지역 평균" 표현).
  부산 밖에 영향을 주는 주제는 그 지역 섹션 하나(언론·공식 통계 인용, 출처 표기).
- 캡션: 질문으로 시작 → 숫자 2~3개 → 해석 한 단락 → `댓글에 "분석표"라고 남기면 ~ DM으로 보내 드려요.` → 출처 → `투자 권유가 아닌 공부 자료예요.`
- comment.txt = 해시태그 10개(#부부공 #부산부동산공부방 + 주제 8개).

## 3. 사실 확인 (가장 중요)
- 웹 검색으로 일정·인허가·분양 정보를 확인한다. 기억으로 쓰지 않는다. 출처를 캡션·분석표에 적는다.
- 데이터로 쓴 문장은 숫자와 방향이 맞는지 확인한다(예: -11%를 "조용"이라고 쓰지 않는다). 표본이 적으면 "경향으로만"이라고 쓴다.
- 낮은 평가를 받을 만한 단지를 이름 붙여 깎아내리지 않는다. 투자 권유 표현 금지.
- 모든 PNG를 눈으로 확인한다(글자 넘침, 줄바꿈, 숫자 형식 2.00건 같은 오류).

## 4. 올리기
먼저 posts 폴더에 복사한 뒤 아래 두 개를 꼭 돌린다(캡션 DM 안내 문구 + DM 본문 dm.txt).
```
python3 /home/claude/repo-bot/studio/caption_cta.py
python3 /home/claude/repo-bot/studio/make_dm.py
```
- dm.txt = 분석표의 한 줄 결론·핵심 숫자·짚어 볼 점·목차 + 링크. 댓글을 단 사람 누구에게나(2026-12-17 결정, 키워드 없이) 이 글이 DM으로 간다(950자 안쪽).
```
cp out_posts/날짜/* /home/claude/repo-bot/bubugong-bot/posts/날짜/     (날짜마다)
cd /home/claude/repo-bot && git add bubugong-bot/posts docs/r studio && git commit && git push origin main
```
커밋 메시지 끝에 저장소 규칙의 Co-Authored-By 줄을 붙인다. state.json은 봇이 관리하므로 손대지 않는다.

## 5. 끝나면
사용자에게 한국어로: 만든 날짜·주제 6줄 요약, 사실 확인이 약한 부분, 사용자에게 필요한 것(예: MOLIT_KEY)만 짧게 알린다.
