from common import *
import csv
# ---------------------------------------------------------------- ① 계정 소개
b = gu['부산 전체']
intro = [
    (f'''<div class="tag">부부공 · 부산부동산공부방</div>
<div class="h1" style="margin-top:120px">부산 내집마련,<br>공부하고<br><span style="color:{ORANGE}">사자.</span></div>
<div class="sub" style="margin-top:56px">실거래와 데이터로 같이 공부하는<br>부산 부동산 공부방</div>''', 'dark'),
    ('''<div class="tag">부부공에서 같이 공부할 것</div><div class="h2">내 집 고르기 전에<br>알아야 할 네 가지</div>
<div class="list">
<div class="item"><div class="num">01</div><div><div class="it">지금 시세</div><div class="id">매일 실거래 · 신고가와 주목 거래를 쉽게 풀어서</div></div></div>
<div class="item"><div class="num">02</div><div><div class="it">동네 이슈</div><div class="id">재개발·재건축, 교통·개발, 청약·분양 일정</div></div></div>
<div class="item"><div class="num">03</div><div><div class="it">이번 주 시장</div><div class="id">매주 월요일 실거래 TOP5 · 댓글이면 분석표 DM</div></div></div>
<div class="item"><div class="num">04</div><div><div class="it">단지 보는 법</div><div class="id">입지·가격·수급을 숫자로 따지는 100점 점수</div></div></div>
</div>''', ''),
    (f'''<div class="tag">첫 번째 공부: 부산 지금</div><div class="h2">같은 단지·같은 면적끼리<br>비교하면</div>
<div class="stats">
<div class="stat"><div class="l">10년 전(2016)보다</div><div class="v up">{pct(b['g10'])}</div></div>
<div class="stat"><div class="l">5년 전(2021~22)보다</div><div class="v dn">{pct(b['g5'])}</div></div>
<div class="stat"><div class="l">고점보다</div><div class="v dn">{pct(b['from_peak'])}</div></div>
</div>
<div class="note">국토교통부 실거래가로 만든 부산 아파트 가격 지수 · {ASOF}</div>''', ''),
    ('''<div class="tag">우리 아파트는 몇 점?</div><div class="h2">관심 단지 이름만 검색하면<br>100점 만점 점수</div>
<div style="margin-top:44px">
<span class="chip">가격 적정성</span><span class="chip">입지·교통</span><span class="chip">학군</span><span class="chip">상품성</span><span class="chip">수급</span><span class="chip">시장 흐름</span>
</div>
<div class="sub" style="margin-top:30px">감이 아니라 같은 기준으로 따져보는 <b>절대평가</b>.<br>보고 있는 매물 가격을 넣으면 그 가격 기준으로 다시 계산합니다.</div>
<div class="cta">프로필 링크에서 검색<small>부산 16개 구·군 아파트 · 매달 실거래로 갱신</small></div>''', ''),
    ('''<div class="tag">매주 월요일 숙제</div><div class="h1" style="font-size:80px">댓글에<br><span style="color:#FFB27A">"분석표"</span><br>남기면</div>
<div class="sub" style="font-size:38px">주간 실거래 분석표 PDF를<br>DM으로 보내드려요</div>
<div class="sub">구·군별 거래량과 중위가, 신고가, 최고가 TOP5,<br>직전 시세보다 낮은 거래까지 A4 두 장</div>
<div class="cta" style="background:#fff;color:#1E3A6E">팔로우하고 같이 공부해요</div>''', 'dark'),
]
render('01_intro', intro)

# ---------------------------------------------------------------- ② 부산 10년 지도
g10 = sorted([(g, gu[g]['g10']) for g in GUS], key=lambda t: -t[1])
top3, bot = g10[:3], [t for t in g10 if t[1] < 0]
chart10 = hbars(g10, 'g10', pct, row=58, color_fn=lambda l, v: NAVY if v >= 0 else BLUE)
g5 = sorted([(g, gu[g]['g5']) for g in GUS], key=lambda t: -t[1])
ten = [
    (f'''<div class="tag">부산 10년 지도</div>
<div class="h1">부산 아파트 10년,<br>어디가 올랐을까</div>
<div style="margin-top:90px"><div class="sub" style="color:#C9D3E3">부산 전체 (2016 → 2026)</div><div class="big" style="margin-top:10px">{pct(b['g10'])}</div></div>
<div class="sub" style="margin-top:auto;margin-bottom:40px">그런데 구·군마다 결과는 정반대였습니다 →</div>''', 'dark'),
    (f'''<div class="tag">16개 구·군 10년 가격 변화</div><div class="h2" style="font-size:52px">같은 단지·같은 면적 기준</div>
<div style="margin-top:36px">{chart10}</div>''', ''),
    ('<div class="tag">10년 상승 TOP 3</div><div class="h2">부산에서 10년간<br>가장 많이 오른 곳</div><div class="rank">' +
     ''.join(f'<div class="row"><div class="n">{g}<small>84㎡ 중위 {gu[g]["p84"]:.2f}억</small></div><div class="p up">{pct(v)}</div></div>' for g, v in top3) +
     '</div><div class="note">84㎡ 중위가: 최근 12개월 전용 80~86㎡ 실거래 중위값</div>', ''),
    ('<div class="tag">10년 전보다 낮은 곳</div><div class="h2">원도심·서부산은<br>10년째 제자리</div><div class="rank">' +
     ''.join(f'<div class="row"><div class="n">{g}<small>84㎡ 중위 {gu[g]["p84"]:.2f}억</small></div><div class="p dn">{pct(v)}</div></div>' for g, v in bot) +
     '</div><div class="note">같은 단지·같은 면적의 가격을 2015.12~2016.11 평균과 최근 12개월 평균으로 비교</div>', ''),
    (f'''<div class="tag">5년으로 보면</div><div class="h2">2021~22년 고점 이후<br>16개 구·군 모두 하락</div>
<div class="stats" style="margin-top:44px">
<div class="stat"><div class="l">부산 전체 고점 대비</div><div class="v dn">{pct(b['from_peak'])}</div></div>
<div class="stat"><div class="l">덜 빠진 곳</div><div class="v" style="font-size:56px">{g5[0][0]} {pct(g5[0][1])} · {g5[1][0]} {pct(g5[1][1])}</div></div>
<div class="stat"><div class="l">많이 빠진 곳</div><div class="v" style="font-size:56px">{g5[-1][0]} {pct(g5[-1][1])} · {g5[-2][0]} {pct(g5[-2][1])}</div></div>
</div>''', ''),
    ('''<div class="tag">우리 구는 어땠을까</div><div class="h2" style="color:#fff">구·군 안에서도<br>단지마다 다릅니다</div>
<div class="sub">같은 해운대구라도 단지별 10년 성적은 제각각.<br>단지 점수와 5·10년 가격 변화는 프로필 링크에서.</div>
<div class="cta">우리 아파트 검색하기 → 프로필 링크<small>다음 주 월요일: 주간 실거래 TOP5</small></div>
<div class="note" style="color:#A9B7D0;margin-top:30px">출처: 국토교통부 실거래가 공개시스템(2015.12~2026.11 매매, 해제·직거래 제외). 투자 권유가 아닌 참고 자료입니다.</div>''', 'dark'),
]
render('02_busan_10y', ten)

# ---------------------------------------------------------------- ③ 입주물량
import csv
sup = {r['gu']: r for r in csv.DictReader(open(D + 'data/supply_aptgin_2026.csv', encoding='utf-8'))}
tot = sup['부산']
r26 = sorted([(g, gu[g]['sup_ratio_26']) for g in GUS], key=lambda t: -t[1])
r27 = sorted([(g, gu[g]['sup_ratio_27']) for g in GUS], key=lambda t: -t[1])
col = lambda l, v: ORANGE if v > 100 else NAVY
fmt_r = lambda v: f'{v:.0f}%'
zero2 = [g for g in GUS if gu[g]['sup_ratio_26'] == 0 and gu[g]['sup_ratio_27'] == 0]
supply = [
    (f'''<div class="tag">2026~2027 입주물량</div>
<div class="h1">부산 새 아파트,<br>어디에 몰리나</div>
<div class="stats" style="margin-top:80px">
<div class="stat" style="border-color:#FFB27A"><div class="l" style="color:#C9D3E3">2026년 부산 입주</div><div class="v" style="color:#fff;font-size:96px">{int(tot['sup_cur']):,}세대</div></div>
<div class="stat" style="border-color:#FFB27A"><div class="l" style="color:#C9D3E3">적정 수요 대비</div><div class="v" style="color:#FFB27A;font-size:96px">{int(tot['sup_cur']) / int(tot['dem_cur']) * 100:.0f}%</div></div>
</div>''', 'dark'),
    (f'''<div class="tag">2026년 · 적정 수요 대비 입주물량</div><div class="h2" style="font-size:50px">100% 넘으면 공급 과잉,<br>0%는 새 아파트 입주 없음</div>
<div style="margin-top:30px">{hbars(r26, 'r', fmt_r, row=54, ref=100, color_fn=col, val_w=130)}</div>''', ''),
    (f'''<div class="tag">2027년 · 적정 수요 대비 입주물량</div><div class="h2" style="font-size:50px">부산 전체 {int(tot['sup_next']) / int(tot['dem_next']) * 100:.0f}% ·<br>입주가 몰리는 곳이 바뀝니다</div>
<div style="margin-top:30px">{hbars(r27, 'r', fmt_r, row=54, ref=100, color_fn=col, val_w=130)}</div>''', ''),
    (f'''<div class="tag">한눈에 정리</div><div class="h2">입주 몰리는 곳 vs<br>2년 연속 공백</div>
<div class="list" style="gap:22px">
<div class="item"><div class="num" style="font-size:34px">과잉</div><div><div class="it">남구</div><div class="id">2026년 {gu['남구']['sup_ratio_26']:.0f}% → 2027년 {gu['남구']['sup_ratio_27']:.0f}%, 2년 연속 적정 수요의 3배 이상</div></div></div>
<div class="item"><div class="num" style="font-size:34px">과잉</div><div><div class="it">강서구 · 기장군</div><div class="id">강서 {gu['강서구']['sup_ratio_26']:.0f}% → {gu['강서구']['sup_ratio_27']:.0f}%, 기장은 2027년 {gu['기장군']['sup_ratio_27']:.0f}%</div></div></div>
<div class="item"><div class="num" style="font-size:34px">공백</div><div><div class="it">{' · '.join(zero2)}</div><div class="id">2026·2027년 새 아파트 입주 0세대</div></div></div>
</div>
<div class="note">입주가 몰리면 전세·매매 가격에 단기 부담, 공백이면 새 아파트 희소성이 커지는 경향이 있습니다.</div>''', ''),
    ('''<div class="tag">우리 단지에는?</div><div class="h2" style="color:#fff">입주물량은 단지 점수의<br>'수급' 항목에 들어갑니다</div>
<div class="sub">구·군 입주물량, 전세가율까지 반영한<br>우리 아파트 점수는 프로필 링크에서.</div>
<div class="cta">우리 아파트 검색하기 → 프로필 링크<small>매주 금요일: 청약·분양·입주 일정</small></div>
<div class="note" style="color:#A9B7D0;margin-top:30px">출처: 부동산지인 구·군별 적정 수요·입주 예정 물량(2026.12 조회). 입주 예정 물량은 사업 일정에 따라 바뀔 수 있습니다. 투자 권유가 아닌 참고 자료입니다.</div>''', 'dark'),
]
render('03_supply', supply)

# ---------------------------------------------------------------- captions
TAGS = '#부부공 #부산부동산공부방 #부산아파트 #부산부동산 #부산실거래 #부산아파트시세 #부산내집마련 #부산청약 #내집마련공부 #부동산공부'
caps = {
    '01_intro': f'''부산 내집마련, 공부하고 사자.

부부공(부산부동산공부방)은 국토교통부 실거래와 공공 데이터로
부산 부동산을 같이 공부하는 계정입니다.
내 집 고를 때 무엇을 봐야 하는지, 숫자로 쉽게 풀어드릴게요.

📌 매일 실거래: 신고가·주목 거래 + 단지 점수
📌 이슈 브리핑: 재개발·교통·청약 일정
📌 매주 월요일 실거래 TOP5: 댓글 "분석표" → 분석표 PDF를 DM으로
📌 단지 보는 법: 프로필 링크에서 관심 단지 점수 검색

내집마련 판단을 돕는 공부 자료이며, 투자 권유가 아닙니다.

{TAGS}''',
    '02_busan_10y': f'''부산 아파트 10년, 어디가 올랐을까?

같은 단지·같은 면적끼리 비교하면
부산 전체는 10년 전보다 {pct(b['g10'])}.

하지만 수영구 {pct(gu['수영구']['g10'])}, 해운대구 {pct(gu['해운대구']['g10'])}, 동래구 {pct(gu['동래구']['g10'])}가 오르는 동안
중구·영도구·사상구·서구는 10년 전보다 낮습니다.

5년으로 보면 2021~22년 고점 이후 16개 구·군 모두 하락했고,
부산 전체는 고점보다 {pct(b['from_peak'])}입니다.

우리 아파트의 5·10년 변화는 프로필 링크에서 확인하세요.

출처: 국토교통부 실거래가 공개시스템(2015.12~2026.11)
투자 권유가 아닌 참고 정보입니다.

{TAGS} #부산구별시세''',
    '03_supply': f'''2026~2027 부산 입주물량, 어디에 몰리나?

2026년 부산 입주 예정은 {int(tot['sup_cur']):,}세대로
적정 수요의 {int(tot['sup_cur']) / int(tot['dem_cur']) * 100:.0f}% 수준입니다.

✔️ 남구: 2년 연속 적정 수요의 3배 이상
✔️ 강서구·기장군: 2027년에도 100% 이상
✔️ {'·'.join(zero2)}: 2년간 새 아파트 입주 없음

입주물량은 단지 점수의 '수급' 항목에 반영됩니다.
저장해 두고 이사·매수 계획 때 꺼내 보세요.

출처: 부동산지인 구·군별 적정 수요·입주 예정 물량
입주 일정은 사업 사정에 따라 바뀔 수 있습니다. 투자 권유 아님.

{TAGS} #부산입주물량 #부산신축아파트''',
}
for k, v in caps.items():
    open(os.path.join(OUT, k, 'caption.txt'), 'w', encoding='utf-8').write(v)
print('done')
