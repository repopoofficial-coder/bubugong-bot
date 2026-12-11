"""고정 게시물 공부법 3종: ① 부부공 소개·활용법 ② 부산 내집마련 공부 5단계 ③ 아파트 고를 때 체크리스트 10."""
from common import *

X = f'''<style>
.tt {{ margin-top: 40px; display: grid; grid-template-columns: 1fr; gap: 14px; }}
.tr {{ display: flex; align-items: center; gap: 26px; background: {BG}; border-radius: 22px; padding: 22px 30px; }}
.tr .d {{ width: 76px; height: 76px; border-radius: 50%; background: {NAVY}; color: #fff; font-size: 34px; font-weight: 800; display: flex; align-items: center; justify-content: center; flex: none; }}
.tr .t {{ font-size: 36px; font-weight: 700; color: {NAVY}; }} .tr .s {{ font-size: 26px; color: #4B5563; margin-top: 4px; }}
.step {{ display: inline-block; background: {ORANGE}; color: #fff; font-size: 30px; font-weight: 800; border-radius: 999px; padding: 10px 26px; }}
.pts {{ margin-top: 44px; display: flex; flex-direction: column; gap: 30px; }}
.pt {{ display: flex; gap: 22px; font-size: 34px; line-height: 1.5; color: #1F2937; }}
.pt::before {{ content: ''; flex: none; width: 14px; height: 14px; border-radius: 50%; background: {ORANGE}; margin-top: 18px; }}
.pt b {{ color: {NAVY}; }}
.link {{ margin-top: auto; border: 3px solid {NAVY}; border-radius: 24px; padding: 26px 32px; font-size: 30px; color: {NAVY}; line-height: 1.45; }}
.link b {{ color: {ORANGE}; }}
.ck {{ margin-top: 40px; display: flex; flex-direction: column; gap: 26px; }}
.ci {{ display: flex; gap: 28px; align-items: flex-start; background: {BG}; border-radius: 26px; padding: 30px 34px; }}
.box {{ flex: none; width: 58px; height: 58px; border: 5px solid {NAVY}; border-radius: 14px; display: flex; align-items: center; justify-content: center; font-size: 28px; font-weight: 800; color: {NAVY}; }}
.ci .t {{ font-size: 38px; font-weight: 800; color: {NAVY}; }} .ci .s {{ font-size: 28px; color: #4B5563; margin-top: 8px; line-height: 1.45; }}
.ci .s b {{ color: {ORANGE}; }}
.grid2 {{ margin-top: 40px; display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
.cell {{ background: {BG}; border-radius: 24px; padding: 26px 28px; }}
.cell .t {{ font-size: 34px; font-weight: 800; color: {NAVY}; }} .cell .s {{ font-size: 25px; color: #4B5563; margin-top: 8px; line-height: 1.45; }}
.dark .link {{ border-color: #fff; color: #fff; }}
</style>'''

# ---------------------------------------------------------------- ① 소개 + 활용법
p1 = [
    (X + f'''<div class="tag">부부공 · 부산부동산공부방</div>
<div class="h1" style="margin-top:120px">부산 내집마련,<br>공부하고<br><span style="color:{ORANGE}">사자.</span></div>
<div class="sub" style="margin-top:56px">실거래와 데이터로 같이 공부하는<br>부산 부동산 공부방</div>
<div class="sub" style="margin-top:auto;margin-bottom:40px">처음 오셨다면 넘겨서 활용법부터 →</div>''', 'dark'),
    (X + '''<div class="tag">이런 분을 위한 공부방</div><div class="h2">부산에서 내 집,<br>이런 고민 있으신가요?</div>
<div class="ck">
<div class="ci"><div class="box">✓</div><div><div class="t">첫 집을 준비하는 중</div><div class="s">어느 동네부터 봐야 할지, 내 예산으로 어디까지 되는지</div></div></div>
<div class="ci"><div class="box">✓</div><div><div class="t">갈아타기를 고민하는 중</div><div class="s">지금 집을 팔고 어디로 옮겨야 할지, 언제가 좋을지</div></div></div>
<div class="ci"><div class="box">✓</div><div><div class="t">부산으로 이사 오는 중</div><div class="s">동네 분위기, 출퇴근, 학군을 잘 몰라 막막할 때</div></div></div>
</div>''', ''),
    (X + '''<div class="tag">부부공 시간표</div><div class="h2">요일마다 하나씩,<br>꾸준히 공부해요</div>
<div class="tt">
<div class="tr"><div class="d">월</div><div><div class="t">주간 실거래 TOP5</div><div class="s">지난주 부산에서 거래된 주목 단지 + 분석표 DM</div></div></div>
<div class="tr"><div class="d">화</div><div><div class="t">재개발·재건축 브리핑</div><div class="s">어디가 어디까지 진행됐는지</div></div></div>
<div class="tr"><div class="d">수</div><div><div class="t">교통·개발 브리핑</div><div class="s">철도·도로·대형 개발과 주변 단지</div></div></div>
<div class="tr"><div class="d">목</div><div><div class="t">실거래, 점수로 읽기</div><div class="s">이번 주 거래가 비싼지 싼지 숫자로</div></div></div>
<div class="tr"><div class="d">금</div><div><div class="t">청약·분양·입주 일정</div><div class="s">다음 주 일정을 미리 저장</div></div></div>
<div class="tr"><div class="d">토</div><div><div class="t">퀴즈 · A vs B</div><div class="s">가격 맞히기, 점수 대결로 감 잡기</div></div></div>
</div>''', ''),
    (X + '''<div class="tag">부부공 200% 활용법</div><div class="h2">이렇게 쓰면<br>공부가 쌓입니다</div>
<div class="list">
<div class="item"><div class="num">01</div><div><div class="it">저장해서 복습</div><div class="id">체크리스트·일정은 저장해 두고 임장·청약 때 꺼내 보세요</div></div></div>
<div class="item"><div class="num">02</div><div><div class="it">월요일 댓글 "분석표"</div><div class="id">주간 실거래 분석표 PDF를 DM으로 받아요</div></div></div>
<div class="item"><div class="num">03</div><div><div class="it">관심 단지 점수 검색</div><div class="id">프로필 링크에서 단지 이름만 넣으면 100점 만점 점수</div></div></div>
</div>''', ''),
    (X + '''<div class="tag">오늘부터 같이 공부해요</div><div class="h1" style="font-size:78px">공부 순서는<br>고정 게시물<br><span style="color:#FFB27A">② → ③</span></div>
<div class="sub" style="font-size:36px">② 부산 내집마련 공부 5단계<br>③ 아파트 고를 때 체크리스트 10</div>
<div class="cta" style="background:#fff;color:#1E3A6E">팔로우하고 매일 한 걸음씩<small style="color:#4B5563">부부공 · 부산부동산공부방</small></div>''', 'dark'),
]
import sys
ONLY_CAPS = '--caps' in sys.argv
if not ONLY_CAPS and '--p3' not in sys.argv: render('P1_intro', p1)

# ---------------------------------------------------------------- ② 공부 5단계
def step(n, title, sub, points, link):
    return (X + f'''<span class="step" style="align-self:flex-start">STEP {n}</span>
<div class="h2" style="margin-top:26px">{title}</div><div class="sub" style="margin-top:14px">{sub}</div>
<div class="pts">{''.join(f'<div class="pt"><div>{p}</div></div>' for p in points)}</div>
<div class="link">{link}</div>''', '')

p2 = [
    (X + f'''<div class="tag">부부공 공부 로드맵</div>
<div class="h1">부산 내집마련<br>공부 <span style="color:{ORANGE}">5단계</span></div>
<div class="tt" style="margin-top:70px">
''' + ''.join(f'<div class="tr" style="background:rgba(255,255,255,.08)"><div class="d" style="background:{ORANGE}">{i}</div><div><div class="t" style="color:#fff">{t}</div></div></div>'
              for i, t in enumerate(['내 예산 정하기', '부산 생활권 지도 익히기', '시세 보는 법', '단지 비교하기', '사는 시점 신호 읽기'], 1)) +
     '</div><div class="sub" style="margin-top:auto;margin-bottom:30px">저장해 두고 한 단계씩 →</div>', 'dark'),
    step(1, '내 예산 정하기', '집부터 보면 안 됩니다. 숫자부터.',
         ['<b>내 돈</b> + <b>대출 가능액</b> = 살 수 있는 집값의 상한',
          '대출 한도는 소득과 기존 대출로 정해져요. <b>은행 상담</b>으로 미리 확인',
          '첫 집이라면 <b>정책대출</b> 조건(소득·주택가격)을 먼저 확인',
          '<b>취득세·중개보수·이사비</b> 같은 부대비용도 예산에 포함'],
         '대출 제도와 한도는 자주 바뀌어요. 최신 조건은 은행·주택도시기금에서 확인하세요.'),
    step(2, '부산 생활권 지도 익히기', '부산은 구보다 생활권으로 봐야 보여요.',
         ['<b>동부산</b> 해운대·수영·기장: 바다, 센텀, 신도시',
          '<b>중부산</b> 부산진·동래·연제·남구·금정: 서면, 학군, 교통',
          '<b>서부산</b> 강서·사상·사하·북구: 신도시·산단, 개발 진행',
          '<b>원도심</b> 중구·서구·동구·영도: 정비사업, 북항',
          '내 <b>직장</b>(서면·센텀·문현·강서 산단)에서 출퇴근 가능한 범위부터'],
         '부부공 <b>화·수요일</b> 브리핑에서 생활권별 이슈를 계속 다뤄요.'),
    step(3, '시세 보는 법', '호가가 아니라 실거래로.',
         ['<b>실거래가</b>(국토부 공개)와 <b>호가</b>(매물 가격)는 다릅니다',
          '<b>같은 단지·같은 면적·비슷한 층</b>의 최근 3~6개월 거래로 비교',
          '신고가 한 건에 흔들리지 말고 <b>여러 건의 흐름</b>을 보기',
          '실거래는 계약 후 <b>30일 안에</b> 신고돼요. 최근 한 달은 덜 잡힙니다',
          '<b>해제된 거래</b>는 빼고 보기'],
         '부부공 <b>월요일</b> TOP5와 분석표로 매주 연습할 수 있어요.'),
    step(4, '단지 비교하기', '같은 예산 안에서 후보 3곳을 놓고.',
         ['<b>입지</b>: 역까지 걷는 시간, 출퇴근, 학군 배정',
          '<b>상품</b>: 연식, 세대수, 주차, 향·층',
          '<b>가격</b>: 비슷한 단지들보다 비싼지 싼지',
          '<b>수급</b>: 주변 입주물량, 전세가율',
          '현장에서는 고정 게시물 ③ <b>체크리스트 10</b>으로 확인'],
         '후보 단지 점수를 프로필 링크에서 <b>한 번에 비교</b>해 보세요.'),
    step(5, '사는 시점 신호 읽기', '바닥을 맞히기보다 신호를 확인하기.',
         ['<b>금리</b>: 기준금리 변화는 약 6개월 뒤 부산 가격과 반대로 움직였어요 (상관 −0.63)',
          '<b>거래량</b>: 거래가 늘면 약 1년 뒤 가격이 따라오는 경향 (상관 +0.79)',
          '<b>입주물량</b>: 내 생활권에 2년 안에 입주가 몰리는지',
          '<b>미분양</b>: 주변 새 아파트가 분양가 아래로 거래되는지'],
         '숫자는 2016~2026 부산 데이터의 과거 관계이고, 미래를 보장하지 않아요.'),
    (X + '''<div class="tag">정리</div><div class="h2" style="color:#fff">5단계를 한 장으로</div>
<div class="tt" style="margin-top:36px">
<div class="tr" style="background:rgba(255,255,255,.08)"><div class="d" style="background:#F26B1D">1</div><div><div class="t" style="color:#fff">예산</div><div class="s" style="color:#C9D3E3">내 돈 + 대출 + 부대비용</div></div></div>
<div class="tr" style="background:rgba(255,255,255,.08)"><div class="d" style="background:#F26B1D">2</div><div><div class="t" style="color:#fff">생활권</div><div class="s" style="color:#C9D3E3">직장에서 출퇴근 되는 범위</div></div></div>
<div class="tr" style="background:rgba(255,255,255,.08)"><div class="d" style="background:#F26B1D">3</div><div><div class="t" style="color:#fff">시세</div><div class="s" style="color:#C9D3E3">같은 면적·층의 실거래 여러 건</div></div></div>
<div class="tr" style="background:rgba(255,255,255,.08)"><div class="d" style="background:#F26B1D">4</div><div><div class="t" style="color:#fff">비교</div><div class="s" style="color:#C9D3E3">후보 3곳 · 입지·상품·가격·수급</div></div></div>
<div class="tr" style="background:rgba(255,255,255,.08)"><div class="d" style="background:#F26B1D">5</div><div><div class="t" style="color:#fff">시점</div><div class="s" style="color:#C9D3E3">금리·거래량·입주물량·미분양</div></div></div>
</div>
<div class="cta" style="margin-top:40px">저장하고 같이 공부해요<small>다음은 고정 ③ 체크리스트 10</small></div>''', 'dark'),
]
if not ONLY_CAPS and '--p3' not in sys.argv: render('P2_roadmap', p2)

# ---------------------------------------------------------------- ③ 체크리스트 10
def cks(items, start):
    return ''.join(f'<div class="ci"><div class="box">{start + i}</div><div><div class="t">{t}</div><div class="s">{s}</div></div></div>' for i, (t, s) in enumerate(items))

p3 = [
    (X + f'''<div class="tag">임장 가기 전에 저장</div>
<div class="h1">아파트 고를 때<br>체크리스트 <span style="color:{ORANGE}">10</span></div>
<div class="sub" style="margin-top:50px">지도로 보는 것 5개, 현장에서 보는 것 5개.<br>부산이라 더 중요한 것까지.</div>
<div class="sub" style="margin-top:auto;margin-bottom:40px">넘겨서 하나씩 체크 →</div>''', 'dark'),
    (X + '<div class="tag">지도로 먼저 · 1~3</div><div class="h2">집 밖에서 확인할 것</div><div class="ck">' + cks([
        ('역까지 실제로 걸어서 몇 분', '지도 직선거리 말고 <b>도보 경로</b>로. 언덕·큰길 때문에 훨씬 멀 수 있어요'),
        ('학군: 배정 학교', '<b>배정 초등학교</b>와 <b>중학구</b>를 확인. 가깝다고 배정되는 건 아니에요'),
        ('출퇴근 시간', '직장까지 <b>출근 시간대</b> 대중교통·자동차 소요시간'),
    ], 1) + '</div>', ''),
    (X + '<div class="tag">지도로 먼저 · 4~5</div><div class="h2">숫자로 확인할 것</div><div class="ck">' + cks([
        ('최근 실거래 3건 이상', '같은 면적·비슷한 층의 <b>최근 거래</b>. 매물 가격은 그다음에'),
        ('주변 입주물량과 전세가율', '2년 안에 <b>입주 몰림</b>이 있는지, 전세가율이 너무 낮거나 너무 높지 않은지'),
    ], 4) + '</div><div class="link">4~5번은 부부공 점수 사이트에서 <b>단지 이름 검색</b>으로 한 번에 볼 수 있어요.</div>', ''),
    (X + '<div class="tag">현장에서 · 6~8</div><div class="h2">걸어보고 확인할 것</div><div class="ck">' + cks([
        ('경사', '부산은 언덕이 많아요. <b>역·마트에서 걸어</b> 올라가 보기'),
        ('소음·냄새·침수', '큰 도로·철도, 산단, <b>해안 저지대</b>는 태풍 때 월파·침수 이력 확인'),
        ('밤 분위기', '퇴근 시간 이후 <b>가로등·유동인구</b>, 상가 분위기'),
    ], 6) + '</div>', ''),
    (X + '<div class="tag">현장에서 · 9~10</div><div class="h2">단지 안에서 확인할 것</div><div class="ck">' + cks([
        ('주차와 관리 상태', '<b>세대당 주차대수</b>, 지하주차장 연결, 외벽·엘리베이터 상태'),
        ('관리비와 향·층', '<b>관리비</b>(공동주택관리정보시스템)와 해 드는 방향, 조망은 세대마다 달라요'),
    ], 9) + '</div><div class="link">같은 단지라도 <b>층·향·조망</b>에 따라 값이 크게 달라요. 오션뷰는 특히 세대별로 확인!</div>', ''),
    (X + '''<div class="tag">체크리스트 요약</div><div class="h2" style="color:#fff">저장해 두고<br>임장 때 꺼내 보세요</div>
<div class="grid2">
''' + ''.join(f'<div class="cell" style="background:rgba(255,255,255,.08)"><div class="t" style="color:#fff">{i}. {t}</div></div>'
              for i, t in enumerate(['역 도보 시간', '배정 학교', '출퇴근 시간', '최근 실거래', '입주물량·전세가율', '경사', '소음·침수', '밤 분위기', '주차·관리', '관리비·향·층'], 1)) +
     '''</div><div class="cta" style="margin-top:36px">후보 단지 점수는 프로필 링크에서<small>부부공 · 부산부동산공부방</small></div>''', 'dark'),
]
if not ONLY_CAPS: render('P3_checklist', p3)

TAGS = '#부부공 #부산부동산공부방 #부산아파트 #부산부동산 #부산실거래 #부산아파트시세 #부산내집마련 #부산청약 #내집마련공부 #부동산공부'
caps = {
    'P1_intro': '''부산 내집마련, 공부하고 사자 📚

부부공(부산부동산공부방)은
국토교통부 실거래와 공공 데이터로 부산 부동산을 같이 공부하는 계정입니다.

📅 부부공 시간표
월 주간 실거래 TOP5 (+ 댓글 "분석표" → 분석표 DM)
화 재개발·재건축 브리핑
수 교통·개발 브리핑
목 실거래, 점수로 읽기
금 청약·분양·입주 일정
토 퀴즈 · A vs B 점수 대결

공부 순서는 고정 게시물 ② → ③
관심 단지 점수는 프로필 링크에서 검색하세요.

내집마련 판단을 돕는 공부 자료이며, 투자 권유가 아닙니다.

''' + TAGS,
    'P2_roadmap': '''부산 내집마련, 무엇부터 공부해야 할까? 📚 저장 필수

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

''' + TAGS,
    'P3_checklist': '''임장 가기 전에 저장! 아파트 고를 때 체크리스트 10 ✅

🗺 지도로 먼저
1 역까지 실제 도보 시간
2 배정 학교 (초등학교·중학구)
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

''' + TAGS + ' #임장 #임장체크리스트',
}
for k, v in caps.items():
    open(os.path.join(OUT, k, 'caption.txt'), 'w', encoding='utf-8').write(v)
print('ok')
