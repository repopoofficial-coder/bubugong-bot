"""12/13(일) 재개발·재건축: 해운대 그린시티 선도지구(해운대2구역) 1년 — 카드뉴스 + 분석표."""
import os
import sys

import numpy as np
import pandas as pd

import cards as c
from make_pinned_v2 import cover

sys.path.insert(0, '/home/claude/busan/reports')
import report_base as rb  # noqa: E402

DAY = '2026-12-13'
OUT = os.path.join(c.m.HERE, 'out_posts', DAY)
REPORT = f'/home/claude/repo-bot/docs/r/{DAY}-greencity.html'
URL = f'https://repopoofficial-coder.github.io/bubugong-bot/r/{DAY}-greencity.html'
N = 6
K = {'해운대구|좌동|1398|엘지': 'LG', '해운대구|좌동|1396|대림': '대림1차', '해운대구|좌동|1394|두산1차아파트': '두산1차'}

f = pd.read_pickle('/home/claude/busan/data/cx_features.pkl')
s = pd.read_pickle('/home/claude/busan/data/sale.pkl')
s = s[~s.is_cancel.astype(bool)].copy()
s['ym'] = s.ym.astype(int)
s['grp'] = np.where(s.key.isin(K), '해운대2구역', np.where(s.emd == '좌동', '좌동 나머지', np.where(s.gu == '해운대구', '해운대구 그 외', '부산 그 외')))
win = lambda a, b: s[s.ym.between(a, b)]

# 선정(2025.12) 전 6개월 vs 뒤 1년, 같은 단지 ㎡당 중위값 변화
pre = win(202506, 202511).groupby(['key', 'grp']).ppsm.agg(['median', 'size'])
post = win(202512, 202611).groupby(['key', 'grp']).ppsm.agg(['median', 'size'])
j = pre.join(post, lsuffix='_a', rsuffix='_b', how='inner')
j = j[(j.size_a >= 3) & (j.size_b >= 3)].reset_index()
j['chg'] = (j.median_b / j.median_a - 1) * 100
j['w'] = np.minimum(j.size_a, j.size_b)
EV = j.groupby('grp').apply(lambda x: pd.Series({'chg': np.average(x.chg, weights=x.w), 'n': len(x)}))

vol = s[s.key.isin(K)].groupby('ym').size()
V_PEAK = vol.loc[[202509, 202510]].mean()
V_H1 = vol.loc[202601:202606].mean()
V_NOW = vol.loc[202609:202611].mean()

s['q'] = (s.ym // 100).astype(str) + 'Q' + (((s.ym % 100) - 1) // 3 + 1).astype(str)
s['rel'] = s.ppsm / s.groupby('key').ppsm.transform('median')
IDX = s.groupby(['grp', 'q']).rel.median().unstack(0)
IDX = (IDX / IDX.loc['2019Q1'] * 100).loc[lambda d: d.index >= '2018Q1']

cur = win(202512, 202611)
by_area = {nm: cur[cur.key == k].groupby(cur.area.round()).price.agg(['median', 'size']) for k, nm in K.items()}
P84 = {nm: t.loc[85.0, 'median'] for nm, t in by_area.items() if 85.0 in t.index}

E2, EZ, EH, EB = (EV.loc[g, 'chg'] for g in ['해운대2구역', '좌동 나머지', '해운대구 그 외', '부산 그 외'])

SLIDES = [
    c.summary_cover('부부공 재개발·재건축', '해운대 그린시티 · 좌동 해운대2구역', '선도지구 1년,<br><span class="hl">어디까지</span> 왔나',
                    [('세 단지 면적당 값', f'+{E2:.0f}%', '선정 뒤 1년'), ('다시 지으면', '5,800', '세대, 지금 4,694'),
                     ('월 매매', f'{V_PEAK:.0f}→{V_NOW:.0f}', '건, 선정 직전→지금')],
                    '값은 올랐고 거래는 식는 중,<br>분담금은 아직 안 나왔어요.'),
    c.page(c.h('4,694세대를<br><span class="hl">5,800세대</span>로') +
           c.rows([('묶이는 단지', 'LG · 대림1차 · 두산1차'), ('용적률', '258.9% → 기준 360%'), ('사업 방식', '신탁 (우리자산신탁)')]) +
           '<p class="bd" style="margin-top:50px">세 단지를 하나로 묶어 다시 짓고, 1,100세대쯤 늘어나요. 공원과 도로도 같이 넓혀요.</p>', 2, N),
    c.page(c.h('1년 동안<br><span class="hl">여기까지</span> 왔어요') +
           c.rows([('2025년 12월', '선도지구 선정'), ('2026년 4월', '기본계획 고시'), ('2026년 9월', '주민대표단 승인'),
                   ('2026년 11월', '예비사업시행자 신청'), ('다음', '내년 초 계획안 제안')]), 3, N),
    c.page(c.h('선정 뒤 1년,<br>세 단지 <span class="hl">면적당 값</span>') + c.big(f'+{E2:.0f}', '%') +
           f'<p class="bd">같은 단지끼리 선정 전 6개월과 비교했어요. 좌동 다른 단지는 {EZ:+.1f}%, 해운대구는 {EH:+.1f}%, 부산은 {EB:+.1f}%였어요.</p>', 4, N),
    c.page(c.h('기대는 선정 전에<br><span class="hl">먼저 왔어요</span>') +
           c.rows([('2025년 9~10월', f'월 {V_PEAK:.0f}건'), ('2026년 상반기', f'월 {V_H1:.0f}건'), ('2026년 9~11월', f'월 {V_NOW:.0f}건')]) +
           '<p class="bd" style="margin-top:50px">세 단지 매매 건수예요. 선정 발표 직전에 가장 많이 거래됐고, 지금은 많이 조용해졌어요.</p>', 5, N),
    c.page(c.h('재건축 공부할 때<br><span class="hl">이것만</span> 기억해요') +
           c.rows([('선정은 출발선', '착공까지 단계가 남았어요'), ('진짜 숫자', '분담금, 아직 안 나왔어요'), ('지금 신호', '거래량이 식는 중')]) +
           '<p class="bd" style="margin-top:56px">댓글에 <b>분석표</b>라고 남기면 단지별 면적별 시세와 남은 절차를 DM으로 보내 드려요.</p>', N, N,
           note='투자 권유가 아닌 공부 자료예요   '),
]

CAPTION = f'''해운대 그린시티 선도지구, 선정 1년 동안 집값은 얼마나 움직였을까요?

좌동 LG·대림1차·두산1차 4,694세대를 묶어 5,800세대로 다시 짓는 해운대2구역이에요. 2025년 12월 비수도권 첫 노후계획도시 선도지구로 뽑혔고, 신탁 방식(우리자산신탁)으로 내년 초 특별정비계획 제안을 준비하고 있어요.

같은 단지끼리 선정 전 6개월과 선정 뒤 1년을 비교하면 세 단지 ㎡당 실거래가는 {E2:+.0f}%였어요. 좌동 다른 단지는 {EZ:+.1f}%, 해운대구는 {EH:+.1f}%였고요.

다만 거래는 선정 직전인 2025년 9~10월에 월 {V_PEAK:.0f}건으로 가장 많았고, 요즘은 월 {V_NOW:.0f}건 수준이에요. 선정은 출발선이고, 가장 중요한 분담금은 아직 나오지 않았어요.

댓글에 "분석표"라고 남기면 단지별 면적별 시세와 남은 절차를 DM으로 보내 드려요.

출처: 부산시 발표, 언론 보도(세계일보·데일리하우징·일간투데이), 국토교통부 실거래가(2025.6~2026.11)
투자 권유가 아닌 공부 자료예요.'''
TAGS = '#부부공 #부산부동산공부방 #해운대그린시티 #좌동재건축 #노후계획도시 #선도지구 #해운대아파트 #부산재건축 #부산아파트 #내집마련공부'


def report():
    so = lambda t: f'<div class="so">{t}</div>'
    area_rows = []
    for nm, t in by_area.items():
        for a, r in t.iterrows():
            if r['size'] >= 3:
                area_rows.append([f'<b>{nm}</b>', f'{int(a)}㎡ 안팎', f"{int(r['size'])}건", f"<b>{rb.eok(r['median'])}</b>"])
    sections = [
        ('사업 한눈에', rb.table(['항목', '내용'], [
            ['구역', '해운대구 좌동 해운대2구역 (LG·대림1차·두산1차)'], ['규모', '4,694세대 → 약 5,800세대 (약 1,100세대 증가)'],
            ['구역 면적', '23만4,358㎡'], ['용적률', '현재 258.9% → 기본계획 기준 360%'],
            ['사업 방식', '신탁 방식 (주민 의견수렴 참여 2,661세대 중 77% 선택), 우리자산신탁'],
            ['특징', '비수도권 첫 노후계획도시 정비 선도지구, 공원·도로 등 기반시설 함께 확충']])),
        ('지금까지 온 길과 남은 길', rb.table(['시점', '단계', '상태'], [
            ['2025년 12월', '선도지구 선정 (공모 때 주민 동의 88.7%)', '완료'], ['2026년 4월', '해운대지구 노후계획도시정비기본계획 고시', '완료'],
            ['2026년 9월', '법정 주민대표단 승인 (부산 첫 사례)', '완료'], ['2026년 10월', '특별정비계획 초안 전문가 사전자문', '완료'],
            ['2026년 11월', '예비사업시행자 지정 신청 (동의 65%)', '진행 중'], ['2027년 초(목표)', '특별정비계획 입안 제안', '예정'],
            ['그다음', '주민공람 → 시의회 의견청취 → 위원회 심의 → 특별정비구역 지정', '예정'],
            ['그다음', '사업시행계획 → 분담금 확정 → 이주·철거 → 착공', '예정']]) +
         so('선도지구는 <b>순서를 먼저 받은 것</b>이지 착공이 정해진 건 아니에요. 집값에 가장 큰 영향을 줄 <b>분담금</b>은 사업시행계획 단계에서야 윤곽이 나와요.')),
        ('선정 전후 가격: 같은 단지끼리 비교', rb.table(['구분', '단지 수', '㎡당 변화'], [
            [f'<b>{g}</b>', int(EV.loc[g, 'n']), f"<b>{EV.loc[g, 'chg']:+.1f}%</b>"] for g in ['해운대2구역', '좌동 나머지', '해운대구 그 외', '부산 그 외']]) +
         '<p class="sm">선정 전 6개월(2025.6~11)과 선정 뒤 1년(2025.12~2026.11)의 같은 단지 ㎡당 실거래 중위값을 비교하고, 거래량으로 가중했어요.</p>' +
         rb.lines(IDX, {'해운대2구역': '#111111', '좌동 나머지': '#D4A800', '해운대구 그 외': '#7A7A72', '부산 그 외': '#B8B8B0'}) +
         '<p class="sm">같은 단지끼리 비교한 가격지수, 2019년 1분기 = 100.</p>' +
         so(f'선정 뒤 세 단지는 {E2:+.0f}%로 좌동 다른 단지({EZ:+.1f}%)보다 크게 움직였어요. 좌동 전체가 같이 오른 건 "다음 차례" 기대가 섞인 것으로 보여요.')),
        ('단지별·면적별 실거래 (최근 1년)', rb.table(['단지', '면적', '거래', '중위값'], area_rows) +
         '<p class="sm">면적은 전용면적 반올림 값이에요. 3건 이상 거래된 면적만 적었어요.</p>'),
        ('거래량: 기대는 먼저 왔다', rb.table(['기간', '세 단지 월평균 매매'], [
            ['2025년 1~8월', f'{vol.loc[202501:202508].mean():.0f}건'], ['2025년 9~10월 (선정 직전)', f'<b>{V_PEAK:.0f}건</b>'],
            ['2026년 1~6월', f'{V_H1:.0f}건'], ['2026년 9~11월', f'{V_NOW:.0f}건']]) +
         so('거래가 가장 많았던 때는 선정 발표 <b>직전</b>이었어요. 발표 뒤에는 가격은 높아지고 거래는 줄었어요. 사려는 사람과 팔려는 사람의 눈높이가 벌어지는 흔한 모습이에요.')),
        ('재건축 단지를 볼 때 확인할 것', rb.table(['확인할 것', '왜'], [
            ['분담금 추정치', '새 아파트를 받기 위해 더 내야 하는 돈. 사업시행계획 단계에서 나와요'],
            ['이주 시기와 이주비', '이주 기간 동안 살 곳과 대출을 따로 준비해야 해요'],
            ['신탁 수수료', '신탁 방식은 빠른 대신 수수료가 들어요'],
            ['내 면적이 받을 새 면적', '통합 재건축은 단지마다 권리 계산이 달라요'],
            ['세금', '조합원 입주권·분양권은 세금 계산이 일반 주택과 달라요']])),
    ]
    html = rb.page('해운대 그린시티 선도지구 1년', '재개발·재건축', '2026년 12월 13일', '해운대 그린시티 선도지구,<br><span class="hl">1년 동안 생긴 일</span>',
                   '좌동 해운대2구역(LG·대림1차·두산1차) 통합재건축의 진행 단계와 실거래를 같이 봤어요.',
                   f'선정 뒤 세 단지 값은 {E2:+.0f}%, 거래는 식는 중이에요.',
                   '선도지구는 출발선이에요. 분담금이 나오기 전까지는 기대가 가격을 끌고 가는 구간이라, 거래량이 더 중요한 신호예요.',
                   [('㎡당 변화(같은 단지)', f'{E2:+.0f}%', f'좌동 나머지 {EZ:+.1f}%'), ('세대수', '4,694 → 5,800', '약 1,100세대 증가'),
                    ('월 매매(최근)', f'{V_NOW:.0f}건', f'선정 직전 {V_PEAK:.0f}건')],
                   sections,
                   '· 사업 정보: 부산시 보도자료(2026.10), 세계일보·부산일보(2026.10.1), 일간투데이·국제뉴스(2026.10), 데일리하우징(2026.12.3).<br>'
                   '· 실거래: 국토교통부 아파트 매매 실거래(해제 거래 제외, 2015.12~2026.11 신고분). 세 단지는 우리 데이터의 LG(엘지)·대림·두산1차 단지예요.<br>'
                   '· 같은 단지 비교도 층·면적 구성이 바뀌면 출렁여요. 세 단지만 묶은 값이라 단지 수가 적다는 점도 감안하세요.')
    open(REPORT, 'w', encoding='utf-8').write(html)


if __name__ == '__main__':
    c.render(SLIDES, OUT)
    open(os.path.join(OUT, 'caption.txt'), 'w', encoding='utf-8').write(CAPTION + '\n')
    open(os.path.join(OUT, 'comment.txt'), 'w', encoding='utf-8').write(TAGS + '\n')
    open(os.path.join(OUT, 'report.txt'), 'w', encoding='utf-8').write(URL + '\n')
    report()
    print(EV.round(1), V_PEAK, V_H1, V_NOW, P84)
