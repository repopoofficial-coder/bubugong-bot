"""12/14(월)~12/19(토) 한 주 분량: 카드뉴스(요약 표지) + 캡션 + 해시태그 + 분석표.
실행: python3 make_week_1214.py [날짜 ...]   (없으면 전부)
"""
import os
import sys

import numpy as np
import pandas as pd

import cards as c

sys.path.insert(0, '/home/claude/busan/reports')
import report_base as rb  # noqa: E402

BASE = 'https://repopoofficial-coder.github.io/bubugong-bot/r/'
DOCS = '/home/claude/repo-bot/docs/r/'
N = 6
CUR_DAY = ['']


SPEC = {}


def SC(*a, **k):
    """요약 표지. 짝수일 흰 표지, 홀수일 노랑 표지(노랑은 번갈아 배급). 같은 내용으로 요약 릴스도 만든다."""
    paper = int(CUR_DAY[0][-2:]) % 2 == 0
    chip, kicker, title, nums, line = a[:5]
    SPEC.clear()
    SPEC.update(chip=chip, kicker=kicker, title=title, nums=[list(n) for n in nums], line=line.replace('<br>', ' '), paper=paper)
    return c.summary_cover(*a, paper=paper, **k)
NOTE = '투자 권유가 아닌 공부 자료예요   '
CTA = '<p class="bd" style="margin-top:56px">댓글에 <b>분석표</b>라고 남기면 {} DM으로 보내 드려요.</p>'
SRC_MOLIT = '· 국토교통부 아파트 매매 실거래(해제 거래 제외, 2015.12~2026.11 신고분). 84타입은 전용 80~86㎡.'

f = pd.read_pickle('/home/claude/busan/data/cx_features.pkl').set_index('key')
s = pd.read_pickle('/home/claude/busan/data/sale.pkl')
r = pd.read_pickle('/home/claude/busan/data/rent.pkl')
s = s[~s.is_cancel.astype(bool)].copy()
s['ym'] = s.ym.astype(int)
CUR = s[s.ym.between(202512, 202611)]
PRV = s[s.ym.between(202412, 202511)]
C84 = CUR[CUR.area.between(80, 86)]
BUSAN84 = C84.price.median()
E = lambda v: rb.eok(v)
pct = lambda a, b: (a / b - 1) * 100


def nm(k):
    return f.loc[k, 'name'] if k in f.index else k.split('|')[-1]


def jeonse(keys):
    j = r[r.key.isin(keys) & (r.monthly == 0) & r.area.between(80, 86) & r.ym.astype(int).between(202512, 202611)].deposit.median()
    return j


# ───────────────────────── 12/14 월: 11월 거래 TOP5
def d1214():
    nov_all = s[s.ym == 202611]
    nov = nov_all
    oct_ = s[s.ym == 202610]
    nov = nov[nov.key.map(lambda k: k in f.index and f.loc[k, 'n_all'] >= 100 and f.loc[k, 'built'] <= 2025)]
    g = nov.groupby('key').agg(n=('price', 'size'), med=('price', 'median'), area=('area', lambda a: a.round().mode().iloc[0]))
    g = g.sort_values(['n', 'med'], ascending=[False, False])
    top = g.head(5)
    nxt = g.iloc[5:9]
    rows = [(f'{i + 1}. {nm(k)}', f'{int(t.n)}건 · {E(t.med)}') for i, (k, t) in enumerate(top.iterrows())]
    first = top.iloc[0]
    gu_n = nov.groupby('gu').size().sort_values(ascending=False)
    cheap = (nov_all.price <= 30000).mean() * 100
    n3 = int((top.med <= 30000).sum())
    nov = nov_all
    slides = [
        SC('부부공 실거래 TOP5', '2026년 11월 부산 아파트 매매', '11월에 가장 많이<br><span class="hl">팔린 단지</span>',
                        [('11월 매매', f'{len(nov):,}', '건, 신고분 기준'), ('1위 거래', f'{int(first.n)}', f'건, {nm(top.index[0])}'),
                         ('3억 이하 비중', f'{cheap:.0f}%', '11월 거래 중')],
                        f'거래 많은 단지 다섯 곳 중<br>{n3}곳이 3억 이하예요.'),
        c.page(c.h('11월 거래 많았던<br><span class="hl">다섯 단지</span>') + c.rows(rows) +
               '<p class="bd" style="margin-top:44px">한 달 동안 매매 신고가 가장 많았던 단지예요. 오른쪽은 거래 건수와 중위값이에요.</p>', 2, N),
        c.page(c.h('거래가 몰리는 단지는<br><span class="hl">대부분 대단지</span>') +
               c.rows([(nm(k), f"{int(f.loc[k, 'n_all']):,}세대 · {int(f.loc[k, 'built'])}년") for k in top.index]) +
               '<p class="bd" style="margin-top:44px">세대수가 많으면 매물도 많고 거래도 자주 나와요. 그래서 시세 확인이 쉬운 단지예요.</p>', 3, N),
        c.page(c.h('구별로 보면<br><span class="hl">' + gu_n.index[0] + '</span>가 1등') +
               c.bars([(g_, v) for g_, v in gu_n.head(5).items()], unit='건', scale=480, on=0) +
               f'<p class="bd">11월 매매 {len(nov):,}건을 구별로 나눴어요. 10월은 {len(oct_):,}건이었어요.</p>', 4, N),
        c.page(c.h('11월 숫자는<br><span class="hl">더 늘어나요</span>') +
               c.rows([('신고 기한', '계약 후 30일'), ('11월 말 계약', '12월에 신고돼요'), ('그래서', '다음 주에 다시 보면 늘어요')]) +
               '<p class="bd" style="margin-top:44px">실거래는 계약하고 30일 안에 신고해요. 그래서 최근 달 건수는 나중에 조금씩 늘어나요.</p>', 5, N),
        c.page(c.h('거래 순위를 볼 때<br><span class="hl">이것만</span> 기억해요') +
               c.rows([('거래가 많다', '인기보다 매물이 많은 것'), ('중위값', '면적이 달라 단지끼리 비교 X'), ('내 동네', '같은 면적끼리 비교')]) +
               CTA.format('TOP10 단지별 면적별 시세를'), N, N, note=NOTE),
    ]
    cap = f'''11월 부산에서 가장 많이 팔린 아파트는 어디일까요?

''' + '\n'.join(f'{i + 1}. {nm(k)} {int(t.n)}건, 중위값 {E(t.med)}' for i, (k, t) in enumerate(top.iterrows())) + f'''

11월 부산 아파트 매매는 {len(nov):,}건(신고분 기준)이에요. 거래가 몰린 단지는 대부분 세대수가 큰 단지라 매물이 자주 나와요. 거래가 많다는 건 인기보다 '시세 확인이 쉬운 단지'라는 뜻에 가까워요.

실거래는 계약 후 30일 안에 신고해서 11월 건수는 앞으로 조금 더 늘어요.

댓글에 "분석표"라고 남기면 TOP10 단지별 면적별 시세를 DM으로 보내 드려요.

출처: 국토교통부 실거래가(2026.11 신고분)
투자 권유가 아닌 공부 자료예요.'''
    tags = '#부부공 #부산부동산공부방 #부산실거래 #부산아파트 #부산아파트시세 #11월실거래 #부산부동산 #아파트실거래가 #부산임장 #내집마련공부'
    top10 = g.head(10)
    t10 = []
    for i, (k, t) in enumerate(top10.iterrows()):
        a = nov[nov.key == k]
        t10.append([str(i + 1), f'<b>{nm(k)}</b>', f"{f.loc[k, 'gu']} {f.loc[k, 'emd']}", f"{int(f.loc[k, 'built'])}", f"{int(f.loc[k, 'n_all']):,}",
                    f'{int(t.n)}건', ', '.join(f'{int(ar)}㎡ {E(p)}' for ar, p in a.groupby(a.area.round()).price.median().items())])
    gu_t = nov.groupby('gu').agg(n=('price', 'size'), med=('price', 'median')).join(oct_.groupby('gu').size().rename('o')).sort_values('n', ascending=False)
    band = pd.cut(nov.price, [0, 20000, 30000, 50000, 70000, 1e9], labels=['2억 이하', '2~3억', '3~5억', '5~7억', '7억 초과']).value_counts().sort_index()
    sections = [
        ('11월 거래 TOP10 (면적별 중위값)', rb.table(['순위', '단지', '위치', '준공', '세대수', '11월 매매', '면적별 중위값'], t10) +
         '<p class="sm">거래 건수가 같으면 중위값이 높은 단지를 위에 뒀어요. 면적은 전용면적 반올림 값이에요.</p>'),
        ('구별 11월 거래', rb.table(['구·군', '11월', '10월', '중위값(전 면적)'], [[g_, f'{int(t.n)}건', f'{int(t.o)}건', E(t.med)] for g_, t in gu_t.iterrows()])),
        ('가격대별 11월 거래', rb.table(['가격대', '건수', '비중'], [[b, f'{v}건', f'{v / len(nov) * 100:.0f}%'] for b, v in band.items()]) +
         f'<div class="so">11월 거래의 {cheap:.0f}%가 3억 이하였어요. 부산 84타입 최근 1년 중위값은 {E(BUSAN84)}예요.</div>'),
        ('읽을 때 주의할 점', rb.table(['주의', '이유'], [['최근 달 건수', '계약 후 30일 안에 신고하므로 11월 건수는 더 늘어요'],
                                                     ['단지 간 중위값 비교', '면적 구성이 달라서 단지끼리 값 비교에는 맞지 않아요'],
                                                     ['거래가 많은 단지', '세대수가 커서 매물이 많은 경우가 대부분이에요']])),
    ]
    rep = rb.page('11월 부산 실거래 TOP5', '실거래 TOP5', '2026년 12월 14일', '11월에 가장 많이<br><span class="hl">팔린 단지</span>',
                  '2026년 11월 신고된 부산 아파트 매매를 단지별로 셌어요.',
                  f'11월 {len(nov):,}건, 1위는 {nm(top.index[0])} {int(first.n)}건이에요.',
                  '거래가 많은 단지는 대부분 세대수가 커서 매물이 자주 나오는 곳이에요. 내 동네 시세를 볼 때는 같은 면적끼리 비교하세요.',
                  [('11월 매매', f'{len(nov):,}건', f'10월 {len(oct_):,}건'), ('3억 이하 비중', f'{cheap:.0f}%', '11월 거래 중'),
                   ('부산 84타입 중위값', E(BUSAN84), '최근 1년')], sections,
                  '· 국토교통부 아파트 매매 실거래(해제 거래 제외, 2026.11 신고분). 11월 계약분은 12월에도 신고되므로 건수가 늘어날 수 있어요.')
    return dict(day='2026-12-14', slug='top5-nov', slides=slides, caption=cap, tags=tags, report=rep, reel='11월 부산 거래 TOP5')


# ───────────────────────── 12/15 화: 수영구 정비
def d1215():
    k = '수영구|남천동|148-4|삼익비치'
    d = s[s.key == k]
    c_ = d[d.ym.between(202512, 202611)]
    ar = c_.groupby(c_.area.round()).price.agg(['median', 'size'])
    yr = d.groupby(d.ym // 100).ppsm.median()
    sy = CUR[CUR.gu == '수영구']
    sy84 = sy[sy.area.between(80, 86)].price.median()
    sy_chg = pct(sy.ppsm.median(), PRV[PRV.gu == '수영구'].ppsm.median())
    sb_chg = pct(c_.ppsm.median(), d[d.ym.between(202412, 202511)].ppsm.median())
    p85 = ar.loc[85.0, 'median']
    emd = sy.groupby('emd').agg(n=('price', 'size'), ppsm=('ppsm', 'median')).join(PRV[PRV.gu == '수영구'].groupby('emd').ppsm.median().rename('p'))
    slides = [
        SC('부부공 재개발·재건축', '수영구 정비사업 한 번에 보기', '삼익비치부터<br><span class="hl">광안·민락</span>까지',
                        [('삼익비치', '3,060', '세대, 1대1 재건축'), ('최고 층수', '59층', '사업시행 변경 인가'), ('84타입 실거래', E(p85).replace('억', ''), '억, 최근 1년 중위')],
                        '분담금이 가장 큰 숙제예요.<br>광안·수영은 구역 지정 단계예요.'),
        c.page(c.h('삼익비치는<br><span class="hl">1대1 재건축</span>') +
               c.rows([('세대수', '3,060 → 3,060'), ('층수', '최고 12층 → 59층'), ('시공', 'GS건설'), ('다음 단계', '관리처분 인가')]) +
               '<p class="bd" style="margin-top:44px">세대수를 늘리지 않아 일반분양이 없어요. 대신 조합원이 내야 할 분담금이 커져요.</p>', 2, N),
        c.page(c.h('분담금은<br><span class="hl">59타입 최소 6억</span>') + c.big('6', '억+') +
               '<p class="bd">언론 보도 기준 전용 59㎡ 조합원의 예상 분담금이에요. 일반분양 수익이 없어서 공사비를 조합원이 나눠 내요.</p>', 3, N),
        c.page(c.h('광안·수영·민락도<br><span class="hl">움직이는 중</span>') +
               c.rows([('광안2', '2026년 7월 준공'), ('광안4', '시공사 HDC, 966세대'), ('광안6 · 수영2', '2026년 7월 구역 지정'), ('민락2', '2026년 6월 계획 변경')]), 4, N),
        c.page(c.h('수영구 값은<br><span class="hl">동마다 달라요</span>') +
               c.bars([(e, v) for e, v in emd.ppsm.sort_values(ascending=False).items()], unit='만', scale=460, on=0) +
               '<p class="bd">최근 1년 ㎡당 실거래 중위값이에요. 남천동이 광안동의 두 배가 넘어요.</p>', 5, N),
        c.page(c.h('정비구역 공부할 때<br><span class="hl">이것만</span> 기억해요') +
               c.rows([('구역 지정', '이제 시작'), ('사업시행 인가', '설계가 정해짐'), ('관리처분 인가', '분담금이 정해짐')]) +
               CTA.format('수영구 구역별 단계와 삼익비치 면적별 시세를'), N, N, note=NOTE),
    ]
    cap = f'''수영구 정비사업, 지금 어디까지 왔을까요?

삼익비치(남천2구역)는 3,060세대를 그대로 59층으로 다시 짓는 1대1 재건축이에요. 2026년 6~7월 사업시행계획 변경 인가를 받았고 관리처분 인가를 준비하고 있어요. 일반분양이 없어서 59타입 조합원 분담금이 최소 6억대로 예상된다는 보도가 나왔어요.

최근 1년 삼익비치 84타입 실거래 중위값은 {E(p85)}, 수영구 84타입은 {E(sy84)}예요.

광안2구역은 7월 준공했고, 광안6·수영2구역은 7월 정비구역으로 지정됐어요. 광안4구역은 HDC현대산업개발이 시공사예요.

구역 지정은 시작이고, 돈이 정해지는 건 관리처분 인가 때예요.

댓글에 "분석표"라고 남기면 수영구 구역별 단계와 삼익비치 면적별 시세를 DM으로 보내 드려요.

출처: 부산시·수영구 고시, 한국경제(2026.7), 이코노미스트(2026.4), 국토교통부 실거래가(2025.12~2026.11)
투자 권유가 아닌 공부 자료예요.'''
    tags = '#부부공 #부산부동산공부방 #수영구아파트 #삼익비치 #남천동 #광안동 #부산재건축 #부산재개발 #정비사업 #내집마련공부'
    sections = [
        ('삼익비치(남천2구역) 한눈에', rb.table(['항목', '내용'], [
            ['준공', '1979년, 최고 12층 33개 동'], ['계획', '지하 3층~지상 59층, 8개 동, 3,060세대 (1대1 재건축)'],
            ['시공사·단지명', 'GS건설, 그랑자이 더 비치(예정)'], ['최근 인허가', '2026년 5월 정비계획 변경 고시, 6~7월 사업시행계획 변경 인가'],
            ['다음 단계', '관리처분계획 인가 (연내 목표로 보도됨)'], ['쟁점', '일반분양이 없어 조합원 분담금 부담이 큼 (59㎡ 최소 6억 예상 보도)']]) +
         '<div class="so">1대1 재건축은 늘어나는 세대를 팔아 공사비를 메우는 구조가 아니에요. 그래서 <b>분담금이 정해지는 관리처분 인가</b>가 가장 중요한 이정표예요.</div>'),
        ('삼익비치 면적별 실거래 (최근 1년)', rb.table(['면적', '거래', '중위값'], [[f'{int(a)}㎡ 안팎', f"{int(t['size'])}건", f"<b>{E(t['median'])}</b>"] for a, t in ar.iterrows() if t['size'] >= 3]) +
         rb.table(['연도', '㎡당 중위값(만원)'], [[str(y), f'{v:,.0f}'] for y, v in yr.items() if y >= 2018]) +
         f'<div class="so">2021년 ㎡당 {yr.loc[2021]:,.0f}만원이 고점이었고, 최근 1년은 {c_.ppsm.median():,.0f}만원으로 전년보다 {sb_chg:+.1f}% 움직였어요.</div>'),
        ('수영구 다른 구역', rb.table(['구역', '단계', '시점'], [
            ['광안2구역(재개발)', '준공인가', '2026년 7월'], ['광안4구역(재개발)', '시공사 HDC현대산업개발 선정, 최고 37층 966세대', '2025년 3월'],
            ['광안6(재개발)', '정비계획 결정·정비구역 지정', '2026년 7월'], ['수영2(재개발)', '정비계획 결정·정비구역 지정', '2026년 7월'],
            ['민락2(재개발)', '정비계획·정비구역 변경 지정', '2026년 6월']])),
        ('수영구 동별 시세 (최근 1년)', rb.table(['동', '매매', '㎡당 중위값', '전년 대비'], [[e, f'{int(t.n)}건', f'{t.ppsm:,.0f}만원', f'{pct(t.ppsm, t.p):+.1f}%'] for e, t in emd.sort_values('ppsm', ascending=False).iterrows()]) +
         f'<div class="so">수영구 84타입 중위값은 {E(sy84)}로 부산 전체({E(BUSAN84)})보다 높고, ㎡당 값은 전년보다 {sy_chg:+.1f}%였어요.</div>'),
        ('정비사업 단계별로 확인할 것', rb.table(['단계', '무엇이 정해지나', '확인할 것'], [
            ['정비구역 지정', '구역 경계, 용적률 큰 틀', '주민 동의율, 반대 상가'], ['조합 설립', '사업 주체', '조합 운영, 소송 여부'],
            ['사업시행 인가', '설계, 세대수, 층수', '공사비 수준'], ['관리처분 인가', '분담금, 권리가액', '내 면적의 분담금'], ['이주·철거', '실제 공사 시작', '이주비 대출']])),
    ]
    rep = rb.page('수영구 정비사업 한 번에 보기', '재개발·재건축', '2026년 12월 15일', '삼익비치부터<br><span class="hl">광안·민락</span>까지',
                  '수영구에서 진행 중인 재건축·재개발을 단계별로 정리하고 실거래를 같이 봤어요.',
                  '삼익비치는 분담금이 정해지는 관리처분 인가가 다음 관문이에요.',
                  '광안6·수영2는 이제 구역 지정 단계라 갈 길이 멀어요. 단계마다 정해지는 게 다르니 어디까지 왔는지 먼저 보세요.',
                  [('삼익비치 84타입', E(p85), '최근 1년 중위'), ('수영구 84타입', E(sy84), f'부산 {E(BUSAN84)}'), ('수영구 ㎡당 변화', f'{sy_chg:+.1f}%', '전년 대비')],
                  sections,
                  '· 부산시 고시 제2026-181호(남천2 정비계획 변경), 수영구 고시 제2026-71호(남천2 사업시행 변경인가), 수영구 고시 제2026-77호(광안2 준공인가), 부산시 고시 제2026-271·272·222호(광안6·수영2·민락2).<br>'
                  '· 한국경제(2026.7.7), 이코노미스트(2026.4.13), 한국경제(2025.3.24, 광안4 시공사).<br>' + SRC_MOLIT)
    return dict(day='2026-12-15', slug='suyeong', slides=slides, caption=cap, tags=tags, report=rep, reel='수영구 정비사업 한눈에')


# ───────────────────────── 12/16 수: 부전~마산
def d1216():
    fx = f.reset_index()
    res = {}
    for st in ['부전', '사상']:
        m = fx[(fx.stn_name == st) & (fx.stn_m < 800)].key
        cc = C84[C84.key.isin(m)]
        res[st] = dict(n=len(m), n84=len(cc), med=cc.price.median(), ppsm=CUR[CUR.key.isin(m)].ppsm.median(),
                       chg=pct(CUR[CUR.key.isin(m)].ppsm.median(), PRV[PRV.key.isin(m)].ppsm.median()), j=jeonse(m),
                       top=CUR[CUR.key.isin(m)].groupby('key').size().sort_values(ascending=False).head(5))
    B, S = res['부전'], res['사상']
    slides = [
        SC('부부공 교통', '부전~마산 복선전철', '2027년 4월,<br><span class="hl">반쪽 개통</span>',
                        [('개통일', '27.4.1', '부분 개통'), ('먼저 여는 구간', '2곳', '부전~사상, 강서금호~마산'), ('전체 개통', '28년 말', '목표')],
                        '사상~강서금호 3.35km는<br>셔틀버스로 갈아타요.'),
        c.page(c.h('6년 멈췄던<br><span class="hl">이유</span>') +
               c.rows([('원래 개통', '2020년 6월'), ('2020년 3월', '낙동1터널 지반침하'), ('2026년 8월', '부분 개통 결정'), ('2027년 4월 1일', '부분 개통')]) +
               '<p class="bd" style="margin-top:44px">공정률 99%에서 터널 사고로 멈췄어요. 끝난 구간부터 먼저 열기로 했어요.</p>', 2, N),
        c.page(c.h('열차는 두 토막,<br>가운데는 <span class="hl">버스</span>') +
               c.rows([('부전 ~ 사상', '6.85km 열차'), ('사상 ~ 강서금호', '3.35km 셔틀버스'), ('강서금호 ~ 마산', '40km 열차')]) +
               '<p class="bd" style="margin-top:44px">전체가 열리면 부전~마산이 30분대예요. 부분 개통 땐 버스 환승 시간이 더해져요.</p>', 3, N),
        c.page(c.h('부산 쪽 역 주변<br><span class="hl">84타입 값</span>') +
               c.bars([('부전역', B['med'] / 10000), ('사상역', S['med'] / 10000), ('부산 전체', BUSAN84 / 10000)], scale=480, on=None) +
               '<p class="bd">역에서 800m 안 단지의 최근 1년 84타입 실거래 중위값이에요. 부전역 주변은 서면 생활권이라 원래 비싸요.</p>', 4, N),
        c.page(c.h('개통 소식에도<br>값은 <span class="hl">내려왔어요</span>') +
               c.rows([('부전역 800m ㎡당', f"{B['chg']:+.1f}%"), ('사상역 800m ㎡당', f"{S['chg']:+.1f}%"), ('부산 전체 ㎡당', f"{pct(CUR.ppsm.median(), PRV.ppsm.median()):+.1f}%")]) +
               '<p class="bd" style="margin-top:44px">전년과 비교한 ㎡당 중위값 변화예요. 부산 전체보다 더 내려왔어요. 개통 결정이 아직 값을 끌어올리진 못했어요.</p>', 5, N),
        c.page(c.h('이 노선의 진짜 수혜는<br><span class="hl">경남 쪽</span>') +
               c.rows([('김해·창원 사람', '부산 출퇴근 30분대'), ('부산 사람', '창원·마산 가기 편해짐'), ('지켜볼 것', '28년 말 전체 개통')]) +
               CTA.format('부전역·사상역 주변 단지 시세와 개통 일정을'), N, N, note=NOTE),
    ]
    cap = f'''부전~마산 복선전철, 2027년 4월 1일에 반쪽만 열려요.

2020년 낙동1터널 지반침하 사고로 공정률 99%에서 멈춘 노선이에요. 2026년 8월 정부가 끝난 구간부터 먼저 열기로 했어요.

· 부전~사상 6.85km 열차
· 사상~강서금호 3.35km 무료 셔틀버스
· 강서금호~마산 40km 열차
전체 개통 목표는 2028년 말이고, 그때 부전~마산이 30분대가 돼요.

부산 쪽 역 주변 84타입 최근 1년 중위값은 부전역 800m 안 {E(B['med'])}, 사상역 800m 안 {E(S['med'])}예요. ㎡당 값은 1년 전보다 두 곳 모두 11%쯤 내려 부산 전체(-0.8%)보다 약했어요. 개통 결정이 아직 값을 끌어올리진 못했어요.

댓글에 "분석표"라고 남기면 부전역·사상역 주변 단지 시세와 개통 일정을 DM으로 보내 드려요.

출처: 부산시 보도자료(2026.8.25), 서울신문(2026.8.25), 국토교통부 실거래가(2025.12~2026.11)
투자 권유가 아닌 공부 자료예요.'''
    tags = '#부부공 #부산부동산공부방 #부전마산선 #부전마산복선전철 #부전역 #사상역 #부산교통 #김해 #창원 #내집마련공부'

    def tops(st):
        return rb.table(['단지', '준공', '세대수', '역 거리', '1년 매매'], [[f'<b>{nm(k)}</b>', int(f.loc[k, 'built']), f"{int(f.loc[k, 'n_all']):,}", f"{f.loc[k, 'stn_m']:.0f}m", f'{v}건'] for k, v in res[st]['top'].items()])
    sections = [
        ('노선과 일정', rb.table(['항목', '내용'], [
            ['노선', '부산 부전역 ~ 김해 진례신호소 32.7km 신설 (마산까지는 기존 경전선 연결)'], ['원래 개통', '2020년 6월 예정'],
            ['지연 이유', '2020년 3월 낙동1터널 피난통로 공사 중 지반침하 사고'], ['부분 개통', '2027년 4월 1일: 부전~사상, 강서금호~마산 (ITX-마음)'],
            ['미개통 구간', '사상~강서금호 3.35km, 무료 셔틀버스 투입 예정'], ['전체 개통', '안전 검증 뒤 2028년 말 목표'],
            ['전체 개통 효과', '부전~마산 1시간 30분대 → 30분대']]) +
         '<div class="so">부분 개통 때는 셔틀버스 환승 시간이 더해져요. 배차 간격 같은 세부 운영 계획은 개통 2개월 전에 확정돼요.</div>'),
        ('부산 쪽 역 주변 시세 (최근 1년)', rb.table(['구분', '단지 수', '84타입 중위값', '㎡당 중위값', '㎡당 변화', '84타입 전세 중위'], [
            ['부전역 800m', B['n'], f"<b>{E(B['med'])}</b>", f"{B['ppsm']:,.0f}만원", f"{B['chg']:+.1f}%", E(B['j'])],
            ['사상역 800m', S['n'], f"<b>{E(S['med'])}</b>", f"{S['ppsm']:,.0f}만원", f"{S['chg']:+.1f}%", E(S['j'])],
            ['부산 전체', '-', E(BUSAN84), f'{CUR.ppsm.median():,.0f}만원', f'{pct(CUR.ppsm.median(), PRV.ppsm.median()):+.1f}%', '-']]) +
         '<p class="sm">역 거리는 도시철도 역 기준 직선거리예요. 부전역은 1호선 부전역, 사상역은 2호선 사상역 주변이에요.</p>'),
        ('부전역 주변 거래 많은 단지', tops('부전')),
        ('사상역 주변 거래 많은 단지', tops('사상')),
        ('경남 쪽은 어떤가', rb.table(['지역', '이 노선이 바꾸는 것'], [
            ['김해 장유·진례', '강서금호~마산 구간이 먼저 열려 창원 방면 열차가 생겨요. 부산 도심은 셔틀 환승이 필요해요'],
            ['창원(마산)', '2028년 말 전체 개통 뒤 부전까지 30분대. 지금은 삼랑진을 돌아 1시간 30분대'],
            ['부산 사상·부전', '경남에서 오는 출퇴근·쇼핑 수요가 늘 수 있는 쪽이에요']]) +
         '<div class="so">광역철도의 효과는 대개 <b>멀리 있던 쪽</b>(김해·창원)에서 더 크게 나타나요. 부산 쪽 역 주변은 이미 도시철도가 있어 변화 폭이 작을 수 있어요.</div>'),
        ('지켜볼 것', rb.table(['시점', '내용'], [['2027년 2월', '배차 간격 등 세부 운영 계획 확정 (개통 2개월 전)'], ['2027년 4월 1일', '부분 개통'],
                                                ['2028년 말', '낙동1터널 안전 검증 뒤 전체 개통 목표']])),
    ]
    rep = rb.page('부전~마산 복선전철 부분 개통', '교통', '2026년 12월 16일', '2027년 4월,<br><span class="hl">반쪽 개통</span>',
                  '부전~마산 복선전철의 개통 일정과 부산 쪽 역 주변 실거래를 같이 봤어요.',
                  '2027년 4월 1일 두 토막으로 먼저 열리고, 가운데는 셔틀버스예요.',
                  '30분대 연결은 2028년 말 전체 개통 뒤 이야기예요. 부산 쪽 역 주변 값은 최근 1년 부산 전체보다 더 내려왔어요.',
                  [('부분 개통', '2027.4.1', '부전~사상, 강서금호~마산'), ('부전역 800m 84타입', E(B['med']), '최근 1년 중위'),
                   ('사상역 800m 84타입', E(S['med']), '최근 1년 중위')], sections,
                  '· 부산시 보도자료(2026.8.25), 서울신문(2026.8.25), 딜사이트(2026.8.25), KNN(2026.3.20).<br>' + SRC_MOLIT + '<br>· 전세는 국토교통부 전월세 실거래 중 순수 전세만.')
    return dict(day='2026-12-16', slug='bujeon-masan', slides=slides, caption=cap, tags=tags, report=rep, reel='부전~마산선 반쪽 개통')


# ───────────────────────── 12/17 목: 5억 이하 조건 단지
def d1217():
    g = C84.groupby('key').price.agg(['median', 'size']).join(f[['name', 'gu', 'emd', 'built', 'n_all', 'stn_name', 'stn_m', 'school_m']])
    cond = (g['median'] <= 50000) & (g['size'] >= 4) & (g.built >= 2010) & (g.stn_m <= 500) & (g.n_all >= 300)
    t = g[cond].sort_values('median')
    step = [('84타입 4건 이상 거래', (g['size'] >= 4)), ('5억 이하', (g['size'] >= 4) & (g['median'] <= 50000)),
            ('2010년 이후 준공', (g['size'] >= 4) & (g['median'] <= 50000) & (g.built >= 2010)),
            ('역 500m 안', (g['size'] >= 4) & (g['median'] <= 50000) & (g.built >= 2010) & (g.stn_m <= 500)), ('300세대 이상', cond)]
    funnel = [(a, int(m.sum())) for a, m in step]
    rows = [(f"{t_['name']}", f"{E(t_['median'])} · {t_.stn_name}역 {t_.stn_m:.0f}m") for _, t_ in t.iterrows()]
    slides = [
        SC('부부공 조건으로 찾기', '부산 84타입, 조건 4개를 다 맞추면', '5억 이하 역세권<br><span class="hl">준신축</span>은 몇 곳?',
                        [('조건 통과', f'{len(t)}', '곳'), ('가장 낮은 값', E(t['median'].min()).replace('억', ''), '억, 84타입 중위'),
                         ('출발 단지', f"{funnel[0][1]:,}", '곳, 84타입 거래')],
                        f"84타입 거래가 있는 {funnel[0][1]:,}곳 중<br>네 조건을 다 맞춘 곳은 {len(t)}곳이에요."),
        c.page(c.h('조건 네 개로<br><span class="hl">걸러 봤어요</span>') + c.rows([(a, f'{v:,}곳') for a, v in funnel]) +
               '<p class="bd" style="margin-top:40px">최근 1년 84타입 실거래 중위값 기준이에요. 조건을 하나 더할 때마다 확 줄어요.</p>', 2, N),
        c.page(c.h('남은 단지<br><span class="hl">' + str(len(t)) + '곳</span>') + c.rows(rows[:6]), 3, N),
        c.page(c.h('대부분<br><span class="hl">북구·사하구</span>') +
               c.rows([(g_, f'{v}곳') for g_, v in t.gu.value_counts().items()]) +
               '<p class="bd" style="margin-top:40px">5억 이하에 역과 가깝고 새 아파트를 원하면 도심에서 조금 떨어진 쪽으로 가게 돼요.</p>', 4, N),
        c.page(c.h('조건을 하나 풀면<br><span class="hl">선택지가 늘어요</span>') +
               c.rows([('역 800m로 넓히면', f"{int(((g['size'] >= 4) & (g['median'] <= 50000) & (g.built >= 2010) & (g.stn_m <= 800) & (g.n_all >= 300)).sum())}곳"),
                       ('2005년 이후로 넓히면', f"{int(((g['size'] >= 4) & (g['median'] <= 50000) & (g.built >= 2005) & (g.stn_m <= 500) & (g.n_all >= 300)).sum())}곳"),
                       ('세대수 조건 빼면', f"{int(((g['size'] >= 4) & (g['median'] <= 50000) & (g.built >= 2010) & (g.stn_m <= 500)).sum())}곳")]) +
               '<p class="bd" style="margin-top:40px">내게 덜 중요한 조건 하나를 풀어 보세요. 모든 걸 다 갖춘 집은 드물어요.</p>', 5, N),
        c.page(c.h('조건 찾기는<br><span class="hl">이 순서로</span>') +
               c.rows([('1. 예산', '대출 포함 최대 금액'), ('2. 포기 못 할 것', '역·학교·연식 중 하나'), ('3. 나머지', '한 단계씩 풀기')]) +
               '<p class="bd" style="margin-top:40px">단지별 입지 점수는 busan-score.store 에서 볼 수 있어요.</p>' +
               CTA.format('조건별 단지 목록 전체를').replace('margin-top:56px', 'margin-top:20px'), N, N, note=NOTE),
    ]
    cap = f'''5억 이하, 역 500m, 2010년 이후, 300세대 이상. 이 네 조건을 다 맞추는 부산 84타입 아파트는 몇 곳일까요?

최근 1년 84타입 거래가 4건 이상인 {funnel[0][1]:,}곳에서 시작했어요. 다 걸러 보니 {len(t)}곳이 남았어요.

''' + '\n'.join(f"· {t_['name']}({t_.gu}) {E(t_['median'])}" for _, t_ in t.iterrows()) + '''

대부분 북구·사하구예요. 조건 하나만 풀어도 선택지가 꽤 늘어나니, 내게 덜 중요한 조건부터 풀어 보세요.

단지별 입지 점수는 프로필 링크(busan-score.store)에서 볼 수 있어요.
댓글에 "분석표"라고 남기면 조건별 단지 목록 전체를 DM으로 보내 드려요.

출처: 국토교통부 실거래가(2025.12~2026.11), 역 거리는 직선거리
투자 권유가 아닌 공부 자료예요.'''
    tags = '#부부공 #부산부동산공부방 #부산아파트 #5억이하아파트 #역세권아파트 #부산내집마련 #북구아파트 #사하구아파트 #부산실거래 #내집마련공부'

    def lst(mask, k=40):
        x = g[mask].sort_values('median').head(k)
        return rb.table(['단지', '위치', '준공', '세대수', '가까운 역', '84타입 거래', '84타입 중위'],
                        [[f'<b>{t_["name"]}</b>', f'{t_.gu} {t_.emd}', int(t_.built), f'{int(t_.n_all):,}', f'{t_.stn_name} {t_.stn_m:.0f}m', f"{int(t_['size'])}건", f"<b>{E(t_['median'])}</b>"] for _, t_ in x.iterrows()])
    base = (g['size'] >= 4) & (g['median'] <= 50000)
    sections = [
        ('걸러 낸 순서', rb.table(['조건', '남은 단지'], [[a, f'{v:,}곳'] for a, v in funnel])),
        ('네 조건을 다 맞춘 단지', lst(cond)),
        ('역 거리를 800m로 넓히면', lst(base & (g.built >= 2010) & (g.stn_m <= 800) & (g.n_all >= 300) & ~cond)),
        ('준공을 2005년 이후로 넓히면', lst(base & (g.built.between(2005, 2009)) & (g.stn_m <= 500) & (g.n_all >= 300))),
        ('세대수 조건을 빼면 (300세대 미만)', lst(base & (g.built >= 2010) & (g.stn_m <= 500) & (g.n_all < 300))),
    ]
    rep = rb.page('5억 이하 역세권 준신축 찾기', '조건으로 찾기', '2026년 12월 17일', '5억 이하 역세권<br><span class="hl">준신축</span>은 몇 곳?',
                  '부산 84타입 실거래를 예산·연식·역 거리·세대수 조건으로 차례로 걸렀어요.',
                  f'네 조건을 다 맞춘 단지는 {len(t)}곳이에요.',
                  '조건 하나를 풀면 선택지가 크게 늘어요. 나에게 가장 덜 중요한 조건부터 풀어 보세요.',
                  [('조건 통과', f'{len(t)}곳', f'출발 {funnel[0][1]:,}곳'), ('가장 낮은 84타입', E(t['median'].min()), '최근 1년 중위'),
                   ('부산 84타입 중위', E(BUSAN84), '최근 1년')], sections,
                  SRC_MOLIT + '<br>· 역 거리는 도시철도·광역철도 역까지 직선거리예요. 실제 걷는 거리는 더 길어요.<br>· 84타입 거래 4건 이상인 단지만 넣었어요.')
    return dict(day='2026-12-17', slug='under5', slides=slides, caption=cap, tags=tags, report=rep, reel='5억 이하 역세권 준신축')


# ───────────────────────── 12/18 금: 분양 그 후
def d1218():
    rows_ = []
    for k, row in f[(f.built >= 2019) & (f.built <= 2024) & (f.n_all >= 400)].iterrows():
        d = s[(s.key == k) & s.area.between(80, 86)].sort_values('ym')
        if len(d) < 20:
            continue
        first, last = d.head(10), d[d.ym >= 202606]
        if len(last) < 5:
            continue
        rows_.append(dict(key=k, name=row['name'], gu=row.gu, built=int(row.built), n=int(row.n_all), fym=int(first.ym.min()),
                          first=first.price.median(), last=last.price.median(), nl=len(last)))
    t = pd.DataFrame(rows_)
    t['chg'] = pct(t['last'], t['first'])
    t = t.sort_values('fym')
    up, dn = (t.chg > 0).sum(), (t.chg <= 0).sum()
    hi, lo = t[t['first'] >= 60000], t[t['first'] < 60000]
    hdn = int((hi.chg <= 0).sum())
    slides = [
        SC('부부공 분양 그 후', '2019~2024년 입주한 부산 84타입', '입주 첫 거래보다<br>지금 <span class="hl">비쌀까</span>',
                        [('비교 단지', f'{len(t)}', '곳, 400세대 이상'), ('지금 더 비싼 곳', f'{up}', '곳'), ('지금 더 싼 곳', f'{dn}', '곳')],
                        f'처음 값이 6억을 넘던 {len(hi)}곳 중<br>{hdn}곳은 지금이 더 낮아요.'),
        c.page(c.h('어떻게<br><span class="hl">비교했나</span>') +
               c.rows([('처음 값', '84타입 첫 거래 10건 중위'), ('지금 값', '2026년 6~11월 중위'), ('대상', '2019~24년 준공, 400세대+')]) +
               '<p class="bd" style="margin-top:44px">분양가 대신 입주 무렵 실제로 거래된 값과 비교했어요.</p>', 2, N),
        c.page(c.h('처음 6억 아래였던 곳은<br><span class="hl">모두 올랐어요</span>') +
               c.rows([(x['name'][:12], f"{E(x['first'])} → {E(x['last'])}") for _, x in lo.sort_values('chg', ascending=False).head(5).iterrows()]), 3, N),
        c.page(c.h('처음부터 비쌌던 곳은<br><span class="hl">내려온 곳이 많아요</span>') +
               c.rows([(x['name'][:12], f"{E(x['first'])} → {E(x['last'])}") for _, x in hi.sort_values('chg').iterrows()][:5]) +
               '<p class="bd" style="margin-top:40px">입주 때 이미 높은 값에 거래된 단지는 오를 여지가 적었어요.</p>', 4, N),
        c.page(c.h('분양 받을 때<br><span class="hl">기억할 것</span>') +
               c.rows([('새 아파트 프리미엄', '처음 값에 이미 들어 있어요'), ('분양가', '주변 신축 실거래와 비교'), ('입주 시점', '3년 뒤 시장도 생각')]), 5, N),
        c.page(c.h('이번 주<br><span class="hl">부산 분양</span>') +
               c.rows([('일광 THE S', '15일 발표, 28~30일 계약'), ('연산역 수자인', '21~23일 계약')]) +
               CTA.format(f'{len(t)}개 단지 첫 거래와 지금 값을'), N, N, note=NOTE),
    ]
    cap = f'''2019~2024년에 입주한 부산 새 아파트, 입주 첫 거래보다 지금 더 비쌀까요?

400세대 이상 {len(t)}개 단지의 84타입 첫 거래 10건 중위값과 최근 6개월 중위값을 비교했어요.
지금 더 비싼 곳 {up}곳, 더 싼 곳 {dn}곳이에요.

갈린 건 '처음 값'이었어요. 첫 거래가 6억 아래였던 {len(lo)}곳은 모두 올랐고, 6억을 넘던 {len(hi)}곳 중 {hdn}곳은 지금이 더 낮아요. 새 아파트 프리미엄은 처음 값에 이미 들어 있을 수 있어요.

분양을 볼 때는 분양가를 주변 신축 실거래와 비교하고, 입주할 3년 뒤 시장까지 같이 생각해 보세요.

이번 주 부산 분양: 일광 THE S 15일 당첨 발표·28~30일 계약, 연산역 수자인 센트리오 21~23일 계약.

댓글에 "분석표"라고 남기면 {len(t)}개 단지 첫 거래와 지금 값을 DM으로 보내 드려요.

출처: 국토교통부 실거래가(2019~2026.11), 청약홈·언론 보도
투자 권유가 아닌 공부 자료예요.'''
    tags = '#부부공 #부산부동산공부방 #부산분양 #부산청약 #부산신축아파트 #분양그후 #부산아파트 #일광더에스 #부산실거래 #내집마련공부'
    sections = [
        ('단지별 첫 거래와 지금', rb.table(['단지', '구', '준공', '세대수', '첫 거래 시기', '첫 거래 10건 중위', '2026.6~11 중위(건수)', '변화'],
                                     [[f"<b>{x['name']}</b>", x.gu, x.built, f"{x.n:,}", f"{x.fym // 100}.{x.fym % 100:02d}", E(x['first']), f"{E(x['last'])} ({x.nl}건)", f"<b>{x.chg:+.0f}%</b>"] for _, x in t.iterrows()]) +
         f'<div class="so">{len(t)}곳 중 {up}곳이 올랐고 {dn}곳은 첫 거래보다 낮아요. 첫 거래 6억 미만 {len(lo)}곳의 변화 중위값은 {lo.chg.median():+.0f}%, 6억 이상 {len(hi)}곳은 {hi.chg.median():+.0f}%예요. 단지 수가 적어서 경향으로만 보세요.</div>'),
        ('처음 값으로 나눠 보면', rb.table(['첫 거래 중위', '단지 수', '지금 더 비싼 곳', '변화 중위'], [['6억 미만', len(lo), int((lo.chg > 0).sum()), f'{lo.chg.median():+.0f}%'], ['6억 이상', len(hi), int((hi.chg > 0).sum()), f'{hi.chg.median():+.0f}%']]) +
         '<div class="so">입주 때 이미 비싸게 거래된 단지는 이후 오를 여지가 적었어요. 2020년 이전 저렴하게 시작한 단지들은 2021년 상승장을 그대로 탔어요.</div>'),
        ('이번 주 부산 분양 일정', rb.table(['단지', '일정'], [['일광 THE S (기장군, 1,968세대)', '12월 15일 당첨자 발표, 28~30일 계약'], ['연산역 수자인 센트리오 (연제구)', '12월 21~23일 계약']]) +
         '<p class="sm">일정은 청약홈 공고와 언론 보도 기준이에요. 바뀔 수 있으니 공고문을 확인하세요.</p>'),
        ('분양 볼 때 확인할 것', rb.table(['확인할 것', '이유'], [['주변 신축 84타입 실거래', '분양가가 이미 입주한 신축보다 비싸면 입주 때 그만큼 올라야 해요'],
                                                         ['입주 시점', '3년 뒤 시장이 어떨지 몰라요. 잔금 대출 계획을 보수적으로'], ['계약 조건', '중도금 무이자·계약금 정액제는 초기 부담을 줄일 뿐 총액은 같아요']])),
    ]
    rep = rb.page('분양 그 후: 입주 첫 거래 vs 지금', '분양 그 후', '2026년 12월 18일', '입주 첫 거래보다<br>지금 <span class="hl">비쌀까</span>',
                  f'2019~2024년 준공한 부산 400세대 이상 {len(t)}개 단지의 84타입 실거래를 입주 무렵과 지금으로 비교했어요.',
                  f'{len(t)}곳 중 {up}곳은 올랐고 {dn}곳은 첫 거래보다 낮아요.',
                  '갈린 건 처음 값이에요. 새 아파트라는 이유만으로 오르지는 않아요.',
                  [('지금 더 비싼 곳', f'{up}곳', f'{len(t)}곳 중'), ('첫 거래 6억 미만', f'{lo.chg.median():+.0f}%', f'{len(lo)}곳 변화 중위'),
                   ('첫 거래 6억 이상', f'{hi.chg.median():+.0f}%', f'{len(hi)}곳 변화 중위')], sections,
                  SRC_MOLIT + '<br>· 첫 거래 10건에는 입주 직후 매매가 섞여 있어요. 분양가와는 달라요.<br>· 84타입 거래 20건 이상, 2026년 6~11월 거래 5건 이상인 단지만 넣었어요.')
    return dict(day='2026-12-18', slug='after-presale', slides=slides, caption=cap, tags=tags, report=rep, reel='분양 그 후, 지금 값은')


# ───────────────────────── 12/19 토: A vs B 명지 vs 정관
def d1219():
    def area(mask_fn):
        cu, pv, al = CUR[mask_fn(CUR)], PRV[mask_fn(PRV)], s[mask_fn(s)]
        c84 = cu[cu.area.between(80, 86)]
        keys = cu.key.unique()
        fx = f.loc[f.index.intersection(keys)]
        yr = al.groupby(al.ym // 100).ppsm.median()
        return dict(n=len(cu), med=c84.price.median(), ppsm=cu.ppsm.median(), chg=pct(cu.ppsm.median(), pv.ppsm.median()),
                    built=int(fx.built.median()), units=int(fx.n_all.sum()), cx=len(fx), stn=fx.stn_m.median(), seo=fx['d_서면'].median() / 1000,
                    j=jeonse(keys), peak=yr.loc[2021:2022].max(), yr=yr, n84=len(c84),
                    top=cu.groupby('key').size().sort_values(ascending=False).head(5))
    A = area(lambda d: (d.gu == '강서구') & (d.emd == '명지동'))
    B = area(lambda d: (d.gu == '기장군') & d.emd.str.contains('정관'))
    ddA, ddB = pct(A['ppsm'], A['peak']), pct(B['ppsm'], B['peak'])
    slides = [
        SC('부부공 A vs B', '부산의 두 신도시', '명지 vs <span class="hl">정관</span>',
                        [('84타입 중위값', f"{A['med'] / 10000:.2f} · {B['med'] / 10000:.2f}", '억, 명지 · 정관'),
                         ('1년 ㎡당 변화', f"{A['chg']:+.0f} · {B['chg']:+.0f}", '%, 명지 · 정관'), ('서면까지', f"{A['seo']:.0f} · {B['seo']:.0f}", 'km, 직선')],
                        '명지는 비싸고 내려오는 중,<br>정관은 싸고 버티는 중이에요.'),
        c.page(c.h('A 명지국제신도시<br>B 정관신도시') +
               c.rows([('84타입 중위값', f"{E(A['med'])} · {E(B['med'])}"), ('평균 연식', f"{A['built']} · {B['built']}년"),
                       ('1년 거래', f"{A['n']:,} · {B['n']:,}건"), ('서면까지(직선)', f"{A['seo']:.0f} · {B['seo']:.0f}km")]), 2, N),
        c.page(c.h('같은 84타입,<br><span class="hl">1.5억 차이</span>') +
               c.bars([('A 명지', A['med'] / 10000), ('B 정관', B['med'] / 10000), ('부산 전체', BUSAN84 / 10000)], scale=480, on=None) +
               '<p class="bd">최근 1년 84타입 실거래 중위값이에요. 명지는 부산 평균 수준, 정관은 한참 아래예요.</p>', 3, N),
        c.page(c.h('고점 대비로는<br><span class="hl">명지가 더</span> 빠졌어요') +
               c.rows([('2021~22년 고점 대비 ㎡당', f'{ddA:.0f}% · {ddB:.0f}%'), ('최근 1년 ㎡당 변화', f"{A['chg']:+.1f}% · {B['chg']:+.1f}%"),
                       ('84타입 전세가율', f"{A['j'] / A['med'] * 100:.0f}% · {B['j'] / B['med'] * 100:.0f}%")]) +
               '<p class="bd" style="margin-top:44px">명지는 많이 올랐다 많이 내려온 곳, 정관은 덜 올랐다 덜 내려온 곳이에요.</p>', 4, N),
        c.page(c.h('출퇴근이<br><span class="hl">답을 정해요</span>') +
               c.rows([('명지', '강서·사하·김해 쪽 직장'), ('정관', '기장·해운대·울산 쪽 직장'), ('공통', '도시철도가 멀어요')]) +
               '<p class="bd" style="margin-top:44px">두 곳 모두 단지 중간값 기준 역까지 직선 4km가 넘어요. 차나 버스로 다니는 생활이에요.</p>', 5, N),
        c.page(c.h('나라면<br><span class="hl">어디를</span> 볼까') +
               c.rows([('예산 3억대', 'B 정관'), ('직장이 서부산', 'A 명지'), ('전세 끼고 비교', '전세가율 확인')]) +
               CTA.format('두 신도시 10년 흐름과 거래 많은 단지를'), N, N, note=NOTE),
    ]
    cap = f'''부산의 두 신도시, 명지와 정관을 나란히 놓아 봤어요.

84타입 최근 1년 실거래 중위값: 명지 {E(A['med'])}, 정관 {E(B['med'])}
㎡당 값 1년 변화: 명지 {A['chg']:+.1f}%, 정관 {B['chg']:+.1f}%
2021~22년 고점 대비: 명지 {ddA:.0f}%, 정관 {ddB:.0f}%

명지는 많이 올랐다가 아직 내려오는 중이고, 정관은 덜 올랐다가 버티고 있어요. 두 곳 모두 도시철도역이 멀어서 직장이 어느 쪽이냐가 사실상 답을 정해요.

댓글에 "분석표"라고 남기면 두 신도시 10년 흐름과 거래 많은 단지를 DM으로 보내 드려요.

출처: 국토교통부 실거래가(2015.12~2026.11), 거리는 직선거리
투자 권유가 아닌 공부 자료예요.'''
    tags = '#부부공 #부산부동산공부방 #명지국제신도시 #정관신도시 #명지아파트 #정관아파트 #강서구아파트 #기장군아파트 #부산신도시 #내집마련공부'
    idx = pd.DataFrame({'명지': A['yr'], '정관': B['yr']}).loc[2015:]
    idx.index = [f'{y}Q1' for y in idx.index]

    def tops(X):
        return rb.table(['단지', '준공', '세대수', '1년 매매', '84타입 중위'], [[f'<b>{nm(k)}</b>', int(f.loc[k, 'built']), f"{int(f.loc[k, 'n_all']):,}", f'{v}건',
                                                                        E(C84[C84.key == k].price.median()) if (C84.key == k).sum() >= 3 else '-'] for k, v in X['top'].items()])
    sections = [
        ('두 신도시 기본 비교 (최근 1년)', rb.table(['항목', 'A 명지(명지동)', 'B 정관(정관읍)'], [
            ['84타입 중위값', f"<b>{E(A['med'])}</b>", f"<b>{E(B['med'])}</b>"], ['㎡당 중위값', f"{A['ppsm']:,.0f}만원", f"{B['ppsm']:,.0f}만원"],
            ['1년 ㎡당 변화', f"{A['chg']:+.1f}%", f"{B['chg']:+.1f}%"], ['2021~22년 고점 대비', f'{ddA:.0f}%', f'{ddB:.0f}%'],
            ['84타입 전세 중위 / 전세가율', f"{E(A['j'])} / {A['j'] / A['med'] * 100:.0f}%", f"{E(B['j'])} / {B['j'] / B['med'] * 100:.0f}%"],
            ['1년 매매 (84타입)', f"{A['n']:,}건 ({A['n84']}건)", f"{B['n']:,}건 ({B['n84']}건)"],
            ['거래 단지 수 / 세대 합', f"{A['cx']}곳 / {A['units']:,}세대", f"{B['cx']}곳 / {B['units']:,}세대"],
            ['준공 중간값', f"{A['built']}년", f"{B['built']}년"], ['서면까지(직선, 중간값)', f"{A['seo']:.1f}km", f"{B['seo']:.1f}km"],
            ['가까운 도시철도역(직선, 중간값)', f"{A['stn'] / 1000:.1f}km", f"{B['stn'] / 1000:.1f}km"]])),
        ('10년 흐름 (연도별 ㎡당 중위값, 만원)', rb.lines(idx, {'명지': '#111111', '정관': '#D4A800'}) +
         '<div class="so">명지는 2021년에 크게 뛰었다가 내려오는 중이고, 정관은 오르내림이 작았어요.</div>'),
        ('명지 거래 많은 단지 (최근 1년)', tops(A)),
        ('정관 거래 많은 단지 (최근 1년)', tops(B)),
        ('생활권으로 고르기', rb.table(['기준', '명지', '정관'], [['가까운 일자리', '강서·사하 산단, 김해·녹산', '기장 산단, 해운대, 울산 방면'],
                                                         ['교통', '자동차 중심, 도시철도는 버스로 이어 타기', '자동차 중심, 동해선 역까지 차나 버스로'],
                                                         ['확인할 것', '에코델타시티 입주 물량', '정관 내 단지 노후화 속도']])),
    ]
    rep = rb.page('명지 vs 정관', 'A vs B', '2026년 12월 19일', '명지 vs <span class="hl">정관</span>',
                  '부산의 두 신도시 명지(강서구 명지동)와 정관(기장군 정관읍)을 같은 기준으로 비교했어요.',
                  f"84타입은 명지 {E(A['med'])}, 정관 {E(B['med'])}이에요.",
                  '명지는 고점에서 더 많이 내려왔고 정관은 오르내림이 작아요. 두 곳 모두 역이 멀어서 직장 위치가 먼저예요.',
                  [('84타입 중위값', f"{E(A['med'])} · {E(B['med'])}", '명지 · 정관'), ('1년 ㎡당 변화', f"{A['chg']:+.1f} · {B['chg']:+.1f}%", '명지 · 정관'),
                   ('고점 대비', f'{ddA:.0f} · {ddB:.0f}%', '명지 · 정관')], sections,
                  SRC_MOLIT + '<br>· 명지는 강서구 명지동 전체, 정관은 기장군 정관읍 전체 거래예요. 신도시 밖 단지가 일부 섞일 수 있어요.<br>· 거리는 직선거리예요.')
    return dict(day='2026-12-19', slug='myeongji-jeonggwan', slides=slides, caption=cap, tags=tags, report=rep, reel='명지 vs 정관')


DAYS = {'2026-12-14': d1214, '2026-12-15': d1215, '2026-12-16': d1216, '2026-12-17': d1217, '2026-12-18': d1218, '2026-12-19': d1219}

if __name__ == '__main__':
    for day in (sys.argv[1:] or DAYS):
        CUR_DAY[0] = day
        p = DAYS[day]()
        out = os.path.join(c.m.HERE, 'out_posts', day)
        c.render(p['slides'], out)
        url = f"{BASE}{day}-{p['slug']}.html"
        open(os.path.join(out, 'caption.txt'), 'w', encoding='utf-8').write(p['caption'] + '\n')
        open(os.path.join(out, 'comment.txt'), 'w', encoding='utf-8').write(p['tags'] + '\n')
        open(os.path.join(out, 'report.txt'), 'w', encoding='utf-8').write(url + '\n')
        open(f"{DOCS}{day}-{p['slug']}.html", 'w', encoding='utf-8').write(p['report'])
        # 릴스 = 요약 표지 한 장을 8~9초로 움직인 영상(2026-12-17 사용자 결정)
        import json
        import make_summary_reel
        json.dump(SPEC, open(os.path.join(out, 'summary.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        make_summary_reel.build(SPEC, os.path.join(out, 'reel.mp4'))
        print('ok', day)
