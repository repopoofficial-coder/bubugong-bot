"""고정 게시물 3종 — 새 디자인(A1, 블랙·옐로우, 검정 배경 금지).
python make_pinned_v2.py [--chars]   →  out_v2/<post>/NN.png + caption.txt
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out_v2')
FONT = os.path.join(HERE, 'fonts', 'BlackHanSans-Regular.ttf')
Y, INK, PAPER, GREY = '#FFE14D', '#111111', '#FAFAF6', '#555555'
HL = 'M8 74 C60 62 140 60 220 58 C250 57 278 56 294 54 L292 92 C250 94 190 96 120 98 C70 99 30 101 10 104 Z'

CSS = f'''
@font-face {{ font-family: 'BHS'; src: url('file://{FONT}') format('truetype'); }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1080px; height: 1350px; }}
body {{ font-family: 'Noto Sans CJK KR', sans-serif; color: {INK}; position: relative; overflow: hidden; letter-spacing: -0.02em; }}
.bhs {{ font-family: 'BHS', 'Noto Sans CJK KR', sans-serif; font-weight: 400; }}
.cover {{ background: {Y}; }} .paper {{ background: {PAPER}; }}
.topbar {{ position: absolute; left: 0; top: 0; width: 1080px; height: 14px; background: {INK}; }}
.pad {{ position: absolute; left: 80px; right: 80px; top: 92px; bottom: 170px; display: flex; flex-direction: column; }}
.kick {{ font-size: 26px; font-weight: 700; color: {GREY}; }}
.h2 {{ margin-top: 16px; font-size: 80px; line-height: 1.2; letter-spacing: -0.02em; }}
.hl {{ background: linear-gradient(transparent 56%, {Y} 56%, {Y} 92%, transparent 92%); }}
.lead {{ margin-top: 18px; font-size: 32px; line-height: 1.5; color: #333; font-weight: 500; }}
.rows {{ margin-top: 44px; display: flex; flex-direction: column; }}
.r {{ display: flex; gap: 30px; padding: 28px 0; border-top: 1.5px solid #BDBDB5; align-items: flex-start; }}
.r:first-child {{ border-top: 3px solid {INK}; }} .r:last-child {{ border-bottom: 1.5px solid #BDBDB5; }}
.dot {{ flex: none; width: 72px; height: 72px; border-radius: 50%; background: {INK}; color: {Y}; display: flex; align-items: center; justify-content: center; font-size: 38px; }}
.rt {{ font-size: 42px; font-weight: 900; letter-spacing: -0.03em; }}
.rs {{ margin-top: 8px; font-size: 29px; line-height: 1.5; color: #444; }}
.rs b, .pt b {{ color: {INK}; font-weight: 900; }}
.tight .r {{ padding: 15px 0; }} .tight .rt {{ font-size: 36px; }} .tight .rs {{ font-size: 26px; margin-top: 4px; }} .tight .dot {{ width: 64px; height: 64px; font-size: 32px; }}
.chip {{ align-self: flex-start; background: {INK}; color: {Y}; font-size: 28px; font-weight: 700; padding: 10px 22px; }}
.pts {{ margin-top: 40px; display: flex; flex-direction: column; gap: 26px; border-top: 3px solid {INK}; padding-top: 34px; }}
.pt {{ display: flex; gap: 22px; font-size: 33px; line-height: 1.5; color: #333; }}
.pt::before {{ content: ''; flex: none; width: 16px; height: 16px; background: {Y}; border: 3px solid {INK}; margin-top: 15px; }}
.box {{ margin-top: auto; background: #fff; border: 3px solid {INK}; padding: 26px 30px; font-size: 29px; line-height: 1.5; font-weight: 500; }}
.box b {{ background: linear-gradient(transparent 55%, {Y} 55%); font-weight: 900; }}
.foot {{ position: absolute; left: 80px; right: 80px; bottom: 64px; display: flex; justify-content: space-between; align-items: center; }}
.m2 {{ width: 56px; height: 56px; border-radius: 50%; background: {INK}; position: relative; display: flex; align-items: center; justify-content: center; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
.cell {{ background: #fff; border: 3px solid {INK}; padding: 20px 24px; font-size: 31px; font-weight: 900; display: flex; gap: 14px; align-items: center; }}
.cell span {{ flex: none; width: 46px; height: 46px; border-radius: 50%; background: {INK}; color: {Y}; display: flex; align-items: center; justify-content: center; font-size: 24px; }}
'''


def mark1(size=92):
    s = size / 92
    return (f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:#fff;position:relative;display:flex;align-items:center;justify-content:center;flex:none">'
            f'<svg width="{68*s:.0f}" height="{36*s:.0f}" viewBox="0 0 300 110" style="position:absolute;top:{31*s:.0f}px"><path d="{HL}" fill="{Y}"/></svg>'
            f'<div class="bhs" style="position:relative;font-size:{48*s:.0f}px;color:{INK}">공</div></div>')


MARK2 = (f'<div class="m2"><svg width="42" height="22" viewBox="0 0 300 110" style="position:absolute;top:19px"><path d="{HL}" fill="{Y}"/></svg>'
         '<div class="bhs" style="position:relative;font-size:29px;color:#fff">공</div></div>')

LOCKUP = f'''<div style="display:flex;flex-direction:column;align-items:center;gap:6px">
  <div style="position:relative;width:150px;height:54px">
    <svg width="150" height="54" viewBox="0 0 300 110" preserveAspectRatio="none" style="position:absolute;left:0;top:0"><path d="{HL}" fill="#FFFFFF"/></svg>
    <div class="bhs" style="position:absolute;left:0;right:0;top:0;text-align:center;font-size:48px;line-height:1.1">부부공</div>
    <svg width="18" height="28" viewBox="0 0 62 96" style="position:absolute;right:-16px;top:2px"><g transform="rotate(32 31 48)">
      <rect x="20" y="4" width="22" height="50" rx="4" fill="#111111"/><rect x="20" y="40" width="22" height="9" fill="#FFFFFF"/>
      <path d="M22 54 H40 L36 70 H26 Z" fill="#3A3A36"/><path d="M26 70 H36 L34 80 H28 Z" fill="#FFFFFF"/></g></svg>
  </div>
  <div style="font-size:17px;font-weight:700;letter-spacing:0.04em">부산부동산공부방</div>
</div>'''

SWASH = f'<svg width="560" height="40" viewBox="0 0 560 40" style="display:block;margin-top:18px"><path d="M6 24 C120 12 260 10 400 14 C470 16 520 18 552 16" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/></svg>'


def mark_dark(size=92):
    s = size / 92
    return (f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{INK};position:relative;display:flex;align-items:center;justify-content:center;flex:none">'
            f'<svg width="{68*s:.0f}" height="{36*s:.0f}" viewBox="0 0 300 110" style="position:absolute;top:{31*s:.0f}px"><path d="{HL}" fill="{Y}"/></svg>'
            f'<div class="bhs" style="position:relative;font-size:{48*s:.0f}px;color:#fff">공</div></div>')


def cover(chip, kicker, title, sub, hint, extra='', paper=False):
    """paper=True: 흰 표지(B안) — 상단 검정 띠, 검정 원 마크, 로고 형광펜 노랑."""
    h = _cover(chip, kicker, title, sub, hint, extra)
    if paper:
        h = h.replace('<body class="cover">', '<body class="paper"><div class="topbar"></div>', 1)
        h = h.replace(mark1(), mark_dark(), 1)
        h = h.replace(f'<path d="{HL}" fill="#FFFFFF"/></svg>\n    <div class="bhs"', f'<path d="{HL}" fill="{Y}"/></svg>\n    <div class="bhs"', 1)
    return h


def _cover(chip, kicker, title, sub, hint, extra=''):
    return f'''<body class="cover">
<div style="position:absolute;left:80px;right:80px;top:84px;display:flex;justify-content:space-between;align-items:center">
  <div style="background:{INK};color:{Y};font-size:26px;font-weight:700;padding:10px 20px">{chip}</div>{mark1()}</div>
<div style="position:absolute;left:80px;right:80px;top:290px">
  <div style="font-size:34px;font-weight:700">{kicker}</div>
  <h1 class="bhs" style="margin-top:24px;font-size:128px;line-height:1.12;letter-spacing:-0.02em">{title}</h1>{SWASH}
  <p style="margin-top:40px;font-size:36px;line-height:1.6;font-weight:500">{sub}</p>{extra}
</div>
<div style="position:absolute;left:80px;right:80px;bottom:64px;display:flex;justify-content:space-between;align-items:center;border-top:3px solid {INK};padding-top:24px">
  {LOCKUP}<div style="font-size:26px;font-weight:700">{hint}</div></div>
</body>'''


def content(body, n, total):
    return f'''<body class="paper"><div class="topbar"></div><div class="pad">{body}</div>
<div class="foot"><div style="display:flex;align-items:center;gap:14px">{MARK2}<div style="font-size:22px;font-weight:700;color:{GREY}">부산부동산공부방</div></div>
<div style="font-size:24px;font-weight:700;color:{GREY}">{n} / {total}</div></div></body>'''


def end(title, body, n, total, note='공개 데이터로 만든 공부 자료이며 투자 권유가 아닙니다.'):
    bot = 150 if len(note) < 50 else 190
    return f'''<body class="cover">
<div style="position:absolute;left:80px;right:80px;top:84px;display:flex;justify-content:space-between;align-items:center">
  {mark1(84)}<div style="font-size:24px;font-weight:700">{n} / {total}</div></div>
<div style="position:absolute;left:80px;right:80px;top:200px;bottom:{bot}px;display:flex;flex-direction:column">
  <h2 class="bhs" style="font-size:80px;line-height:1.2">{title}</h2>
  <svg width="420" height="34" viewBox="0 0 560 40" style="display:block;margin-top:8px"><path d="M6 24 C120 12 260 10 400 14 C470 16 520 18 552 16" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/></svg>
  {body}
</div>
<div style="position:absolute;left:80px;right:80px;bottom:64px;font-size:20px;color:#4A4A42;line-height:1.6;border-top:2px solid {INK};padding-top:18px">{note}</div>
</body>'''


def rows(items, start=1, labels=None, cls=''):
    out = []
    for i, (t, s) in enumerate(items):
        lab = labels[i] if labels else start + i
        out.append(f'<div class="r"><div class="dot bhs">{lab}</div><div><div class="rt">{t}</div>{f"<div class=rs>{s}</div>" if s else ""}</div></div>')
    return f'<div class="rows {cls}">' + ''.join(out) + '</div>'


def head(kick, h2, lead=''):
    return f'<div class="kick">{kick}</div><h2 class="h2 bhs">{h2}</h2>' + (f'<div class="lead">{lead}</div>' if lead else '')


def cta(big, small):
    return (f'<div style="margin-top:auto;background:#fff;border:3px solid {INK};padding:30px 34px">'
            f'<div class="bhs" style="font-size:48px">{big}</div><div style="margin-top:8px;font-size:27px;font-weight:500;color:#333">{small}</div></div>')


# ---------------------------------------------------------------- ① 소개·활용법
P1 = [
    cover('부부공 고정 ①', '처음 오셨나요?', '부산 내집마련,<br>공부하고 사자', '실거래와 공공 데이터로<br>부산 부동산을 같이 공부하는 공부방', '넘겨서 활용법부터 →'),
    content(head('이런 분을 위한 공부방', '부산에서 내 집,<br><span class="hl">이런 고민</span> 있으세요?') + rows([
        ('첫 집을 준비하는 중', '어느 동네부터 봐야 할지, 내 예산으로 어디까지 되는지'),
        ('갈아타기를 고민하는 중', '지금 집을 팔고 어디로 옮길지, 언제가 좋을지'),
        ('부산으로 이사 오는 중', '동네 분위기·출퇴근·학군을 몰라 막막할 때'),
    ], labels=['✓'] * 3) + '<div class="box">운영자도 <b>부린이</b>예요. 부산 집 한 채로 공부하며 배운 걸 같이 나눠요.</div>', 2, 5),
    content(head('부부공 시간표', '요일마다 하나씩, <span class="hl">꾸준히</span>') + rows([
        ('주간 실거래 TOP5', '지난주 부산에서 주목할 거래 5건'),
        ('재개발·재건축 브리핑', '어디가 어디까지 진행됐는지'),
        ('교통·개발 브리핑', '철도·도로·대형 개발과 주변 단지'),
        ('실거래, 점수로 읽기', '이번 주 거래가 비싼지 싼지 숫자로'),
        ('청약·분양·입주 캘린더', '다음 주 일정 · 일정 없는 주엔 "분양 그 후"'),
        ('A vs B 점수 대결', '비슷한 두 단지, 숫자로 비교해 보기'),
    ], labels=list('월화수목금토'), cls='tight') + '<div class="box">게시물마다 댓글로 <b>"분석표"</b>를 남기면 그 주제의 <b>상세 분석표</b>를 DM으로 보내드려요.</div>', 3, 5),
    content(head('부부공 200% 활용법', '이렇게 쓰면<br><span class="hl">공부가 쌓여요</span>') + rows([
        ('저장해서 복습', '체크리스트·일정은 저장해 두고 임장·청약 때 꺼내 보기'),
        ('댓글 "분석표"', '게시물마다 그 주제의 상세 분석표를 DM으로 받기'),
        ('관심 단지 점수 검색', '프로필 링크에서 단지 이름만 넣으면 100점 만점 점수'),
    ]), 4, 5),
    end('공부 순서는<br>고정 ② → ③', rows([
        ('부산 내집마련 공부 5단계', '무엇부터 공부할지 순서대로'),
        ('아파트 고를 때 체크리스트 10', '임장 가기 전에 저장'),
    ], labels=['②', '③']) + cta('팔로우하고 매일 한 걸음씩', '세상에 안 좋은 집은 없어요. 내가 좋아하면 좋은 집.'), 5, 5),
]

# ---------------------------------------------------------------- ② 공부 5단계
STEPS = ['내 예산 정하기', '부산 생활권 지도 익히기', '시세 보는 법', '단지 비교하기', '사는 시점 신호 읽기']


def step(n, title, lead, pts, box):
    return content(f'<div class="chip bhs">STEP {n}</div><h2 class="h2 bhs" style="margin-top:22px"><span class="hl">{title}</span></h2>'
                   f'<div class="lead">{lead}</div><div class="pts">' + ''.join(f'<div class="pt"><div>{p}</div></div>' for p in pts) +
                   f'</div><div class="box">{box}</div>', n + 1, 7)


P2 = [
    cover('부부공 고정 ②', '무엇부터 공부해야 할까?', '부산 내집마련<br><span class="hl">공부 5단계</span>', '예산 → 생활권 → 시세 → 비교 → 시점.<br>한 단계씩 따라오세요.', '넘겨서 STEP 1부터 →', paper=True),
    step(1, '내 예산 정하기', '집부터 보면 안 돼요. 숫자부터.',
         ['<b>내 돈 + 대출 가능액</b> = 살 수 있는 집값의 상한',
          '<b>예상 한도</b>는 집 정하기 전에도 은행 상담·앱으로 확인<br><span style="font-size:28px;color:#666">\'26.12 부산 기준, 은행 주담대는 <b style="color:#111">연봉의 약 6배</b>로 생각하면 편해요</span>',
          '첫 집이라면 <b>정책대출·생애최초</b> 조건 확인부터',
          '<b>취득세·중개보수·이사비</b>도 예산에 포함'],
         '계약 전 한도는 <b>예상치</b>예요. 최종 한도는 계약 후 심사로 정해지니 <b>여유 자금</b>을 두세요.'),
    step(2, '부산 생활권 지도', '부산은 구보다 생활권으로 봐야 보여요.',
         ['<b>동부산</b> 해운대·수영·기장: 바다, 센텀, 신도시',
          '<b>중부산</b> 부산진·동래·연제·남구·금정: 서면, 학군, 교통',
          '<b>서부산</b> 강서·사상·사하·북구: 신도시·산단, 개발',
          '<b>원도심</b> 중구·서구·동구·영도: 정비사업, 북항'],
         '내 <b>직장</b>에서 출퇴근 되는 범위부터 그려 보세요.'),
    step(3, '시세 보는 법', '호가가 아니라 실거래로.',
         ['<b>실거래가</b>(국토부 공개)와 <b>호가</b>(매물 가격)는 달라요',
          '<b>같은 단지·같은 면적·비슷한 층</b>의 최근 3~6개월 거래로 비교',
          '신고가 한 건보다 <b>여러 건의 흐름</b>',
          '실거래는 계약 후 <b>30일 안에</b> 신고돼요. 최근 한 달은 덜 잡혀요'],
         '부부공 <b>월요일 TOP5</b>와 분석표로 매주 연습할 수 있어요.'),
    step(4, '단지 비교하기', '같은 예산 안에서 후보 3곳을 놓고.',
         ['<b>입지</b>: 역까지 걷는 시간, 출퇴근, 학군 배정',
          '<b>상품</b>: 연식, 세대수, 주차, 향·층',
          '<b>가격</b>: 비슷한 단지보다 비싼지 싼지',
          '<b>수급</b>: 주변 입주물량, 전세가율'],
         '헷갈릴 땐 고전 공식 <b>브대역신평초</b>로 봐도 좋아요.<br>브랜드·대단지·역세권·신축·평지·초등학교'),
    step(5, '사는 시점 신호 읽기', '바닥을 맞히기보다 신호를 확인하기.',
         ['<b>금리</b>: 기준금리 변화는 약 6개월 뒤 부산 가격과 반대로 움직였어요',
          '<b>거래량</b>: 거래가 늘면 약 1년 뒤 가격이 따라오는 경향',
          '<b>입주물량</b>: 내 생활권에 2년 안에 입주가 몰리는지',
          '<b>미분양</b>: 주변 새 아파트가 분양가 아래로 거래되는지'],
         '2016~2026 부산 데이터의 <b>과거 관계</b>예요. 미래를 보장하지 않아요.'),
    end('5단계를 한 장으로', rows([
        ('예산', '내 돈 + 대출 + 부대비용'), ('생활권', '직장에서 출퇴근 되는 범위'),
        ('시세', '같은 면적·층의 실거래 여러 건'), ('비교', '후보 3곳 · 입지·상품·가격·수급'),
        ('시점', '금리·거래량·입주물량·미분양'),
    ], cls='tight') + cta('저장하고 같이 공부해요', '다음은 고정 ③ 아파트 고를 때 체크리스트 10'), 7, 7,
        note='공개 데이터로 만든 공부 자료이며 투자 권유가 아닙니다. 대출·청약 조건은 은행·청약홈에서 최신 내용을 확인하세요.'),
]

# ---------------------------------------------------------------- ③ 체크리스트 10
P3 = [
    cover('부부공 고정 ③', '임장 가기 전에', '아파트 고를 때<br><span class="hl">체크리스트 10</span>', '지도로 보는 것 5개, 현장에서 보는 것 5개.<br>부산이라 더 챙겨야 할 경사와 침수까지.', '넘겨서 하나씩 체크 →', paper=True),
    content(head('지도로 먼저 · 1~3', '<span class="hl">집 밖에서</span> 확인할 것') + rows([
        ('역까지 실제로 걸어서 몇 분', '지도 직선거리 말고 <b>도보 경로</b>로. 언덕·큰길 때문에 훨씬 멀 수 있어요.'),
        ('배정 학교', '<b>배정 초등학교</b>와 <b>중학교</b>를 확인. 가깝다고 배정되는 건 아니에요.'),
        ('출퇴근 시간', '직장까지 <b>출근 시간대</b> 대중교통·자동차 소요시간.'),
    ]), 2, 6),
    content(head('지도로 먼저 · 4~5', '<span class="hl">숫자로</span> 확인할 것') + rows([
        ('최근 실거래 3건 이상', '같은 면적·비슷한 층의 <b>최근 거래</b>. 매물 가격은 그다음에.'),
        ('주변 입주물량과 전세가율', '2년 안에 <b>입주 몰림</b>이 있는지, 전세가율이 너무 낮거나 높지 않은지.'),
    ], 4) + '<div class="box">4~5번은 프로필 링크의 부부공 점수 사이트에서 <b>단지 이름 검색</b>으로 한 번에 볼 수 있어요.</div>', 3, 6),
    content(head('현장에서 · 6~8', '<span class="hl">걸어 보고</span> 확인할 것') + rows([
        ('경사', '부산은 언덕이 많아요. <b>역·마트에서 걸어서</b> 올라가 보기.'),
        ('소음·냄새·침수', '큰 도로·철도, 산단 주변. <b>해안 저지대</b>는 태풍 때 월파·침수 이력까지.'),
        ('밤 분위기', '퇴근 시간 이후 <b>가로등·유동인구</b>, 상가 분위기.'),
    ], 6), 4, 6),
    content(head('현장에서 · 9~10', '<span class="hl">단지 안에서</span> 확인할 것') + rows([
        ('주차와 관리 상태', '<b>세대당 주차대수</b>, 지하주차장 연결, 외벽·엘리베이터 상태.'),
        ('관리비와 향·층', '<b>관리비</b>(공동주택관리정보시스템)와 해 드는 방향. 조망은 세대마다 달라요.'),
    ], 9) + '<div class="box">같은 단지라도 <b>층·향·조망</b>에 따라 값이 크게 달라요. 오션뷰는 특히 세대별로 확인!</div>', 5, 6),
    end('저장해 두고<br>임장 때 꺼내 보세요', '<div class="grid" style="margin-top:40px">' + ''.join(
        f'<div class="cell"><span class="bhs">{i}</span>{t}</div>' for i, t in enumerate(
            ['역 도보 시간', '배정 학교', '출퇴근 시간', '최근 실거래', '입주물량·전세가율', '경사', '소음·침수', '밤 분위기', '주차·관리', '관리비·향·층'], 1)) +
        '</div>' + cta('후보 단지 점수는 프로필 링크에서', '단지 이름만 넣으면 100점 만점으로 비교'), 6, 6),
]

TAGS = '#부부공 #부산부동산공부방 #부산아파트 #부산부동산 #부산실거래 #부산아파트시세 #부산내집마련 #부산청약 #내집마련공부 #부동산공부'
CAPS = {
    '고정1_부부공소개': f'''부산 내집마련, 공부하고 사자 📚

부부공(부산부동산공부방)은
국토교통부 실거래와 공공 데이터로 부산 부동산을 같이 공부하는 계정이에요.
운영자도 부산에 집 한 채로 공부 중인 부린이입니다.
세상에 안 좋은 집은 없어요. 내가 좋아하면 좋은 집.

📅 부부공 시간표
월 주간 실거래 TOP5
화 재개발·재건축 브리핑
수 교통·개발 브리핑
목 실거래, 점수로 읽기
금 청약·분양·입주 캘린더 (일정 없는 주엔 "분양 그 후")
토 A vs B 점수 대결

💬 게시물마다 댓글로 "분석표"를 남기면 그 주제의 상세 분석표를 DM으로 보내드려요.

공부 순서는 고정 게시물 ② → ③
관심 단지 점수는 프로필 링크에서 검색하세요.

내집마련 판단을 돕는 공부 자료이며, 투자 권유가 아닙니다.

{TAGS}''',
    '고정2_공부5단계': f'''부산 내집마련, 무엇부터 공부해야 할까? 📚

STEP 1 내 예산 정하기: 내 돈 + 대출 + 부대비용
STEP 2 부산 생활권 지도: 동부산·중부산·서부산·원도심
STEP 3 시세 보는 법: 호가 말고 같은 면적·층의 실거래
STEP 4 단지 비교: 후보 3곳을 입지·상품·가격·수급으로
STEP 5 사는 시점 신호: 금리·거래량·입주물량·미분양

부산 데이터로 보면 기준금리 변화는 약 6개월 뒤 가격과 반대로,
거래량은 약 1년 앞서 가격과 같은 방향으로 움직였어요.
(2016~2026 과거 관계이며 미래를 보장하지 않습니다)

다음 공부: 고정 ③ 아파트 고를 때 체크리스트 10

대출 제도·한도는 수시로 바뀌니 은행·주택도시기금에서 최신 조건을 확인하세요.
투자 권유가 아닌 공부 자료입니다.

{TAGS}''',
    '고정3_체크리스트10': f'''임장 가기 전에 저장! 아파트 고를 때 체크리스트 10 ✅

🗺 지도로 먼저
1 역까지 실제 도보 시간
2 배정 학교 (초등학교·중학교)
3 출퇴근 시간
4 최근 실거래 3건 이상
5 주변 입주물량·전세가율

🚶 현장에서
6 경사: 부산은 언덕 필수 체크
7 소음·냄새·침수 (해안 저지대)
8 밤 분위기
9 주차·관리 상태
10 관리비·향·층

4~5번은 프로필 링크의 부부공 점수 사이트에서 단지 이름으로 한 번에 볼 수 있어요.

투자 권유가 아닌 공부 자료입니다.

{TAGS} #임장 #임장체크리스트''',
}
POSTS = {'고정1_부부공소개': P1, '고정2_공부5단계': P2, '고정3_체크리스트10': P3}

if __name__ == '__main__':
    if '--chars' in sys.argv:
        import re
        txt = re.sub(r'<[^>]+>', '', ''.join(''.join(v) for v in POSTS.values()))
        print(''.join(sorted(set(c for c in txt if not c.isspace()))))
        sys.exit()
    for post, slides in POSTS.items():
        d = os.path.join(OUT, post)
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))
        for i, body in enumerate(slides, 1):
            hp = os.path.join(d, f'{i:02d}.html')
            open(hp, 'w', encoding='utf-8').write(f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head>{body}</html>')
            subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                            '--force-device-scale-factor=1', '--window-size=1080,1350', '--virtual-time-budget=3000',
                            f'--screenshot={d}/{i:02d}.png', 'file://' + hp], check=True, capture_output=True)
            os.remove(hp)
        open(os.path.join(d, 'caption.txt'), 'w', encoding='utf-8').write(CAPS[post])
    print('ok')
