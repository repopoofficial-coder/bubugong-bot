"""12/11(금) 분양 캘린더: 일광 THE S · 연산역 수자인 센트리오 — 카드뉴스 + 분석표."""
import os
import sys

import pandas as pd

import cards as c
from make_pinned_v2 import cover

sys.path.insert(0, '/home/claude/busan/reports')
import report_base as rb  # noqa: E402

DAY = '2026-12-11'
OUT = os.path.join(c.m.HERE, 'out_posts', DAY)
REPORT = f'/home/claude/repo-bot/docs/r/{DAY}-presale.html'
URL = f'https://repopoofficial-coder.github.io/bubugong-bot/r/{DAY}-presale.html'
N = 6

# ---------------------------------------------------------------- 데이터
f = pd.read_pickle('/home/claude/busan/data/cx_features.pkl')
s = pd.read_pickle('/home/claude/busan/data/sale.pkl')
s = s[~s.is_cancel.astype(bool)].copy()
s['ym'] = s.ym.astype(int)
cur = s[s.ym.between(202512, 202611)]
c84 = cur[cur.area.between(80, 86)].drop(columns=[x for x in ('built', 'n_all') if x in cur.columns]).merge(f[['key', 'built', 'n_all']], on='key', how='left')
il = c84[c84.emd.astype(str).str.contains('일광')]
ys = c84[c84.emd.astype(str).str.contains('연산')]
IL_MED, IL_N = il.price.median(), len(il)
YS_MED, YS_N = ys.price.median(), len(ys)
YS_NEW = ys[ys.built >= 2018].price.median()
BS_MED = c84.price.median()


def top_cx(d, k=6):
    g = d.groupby('name').agg(built=('built', 'first'), units=('n_all', 'first'), n=('price', 'size'), med=('price', 'median'))
    g = g[(g.n >= 5) & (g.built >= 2015)].sort_values('med', ascending=False).head(k)
    return [[f'<b>{nm}</b>', int(r.built), f'{int(r.units):,}', r.n, f'<b>{rb.eok(r.med)}</b>'] for nm, r in g.iterrows()]


IL_PRE, YS_PRE = 97000, 91600  # 84㎡ 분양가(일광 THE S 최저 공급가 9.7억, 연산 84B 9.16억)

# ---------------------------------------------------------------- 카드뉴스
SLIDES = [
    cover('부부공 분양 캘린더', '12월 부산 분양', '새 아파트,<br>동네 시세의<br><span class="hl">두 배</span>?',
          '일광 THE S와 연산역 수자인 센트리오.<br>분양가를 동네 실거래와 나란히 놓아 봤어요.', '넘겨서 확인 →'),
    c.page(c.h('남은 12월 일정은<br><span class="hl">세 날짜</span>') +
           c.rows([('일광 THE S 당첨자 발표', '12월 15일'), ('연산역 수자인 계약', '12월 21~23일'), ('일광 THE S 계약', '12월 28~30일')]) +
           '<p class="bd" style="margin-top:50px">12월 15일엔 전국 여섯 단지가 같은 날 발표해요. 두 곳 이상 당첨되면 모두 무효가 될 수 있어요.</p>', 2, N),
    c.page(c.h('일광 THE S 84타입은<br>일광 실거래의 <span class="hl">약 1.9배</span>') +
           c.bars([('THE S', IL_PRE / 10000), ('일광읍', IL_MED / 10000)], scale=560) +
           f'<p class="bd">일광읍 84㎡는 최근 1년 {IL_N}건, 중위값 {rb.eok(IL_MED)}에 거래됐어요. THE S는 바다 앞 48층, 3.3㎡당 2,408만원부터예요.</p>', 3, N),
    c.page(c.h('연산역 수자인 84타입은<br>동네 신축보다 <span class="hl">2.8억 위</span>') +
           c.bars([('수자인', YS_PRE / 10000), ('연산 신축', YS_NEW / 10000), ('연산동', YS_MED / 10000)], scale=560) +
           f'<p class="bd">연산동 2018년 이후 지은 단지 84㎡ 중위값은 {rb.eok(YS_NEW)}예요. 일반분양의 85%인 59·74㎡는 6.5억~8.6억대예요.</p>', 4, N),
    c.page(c.h('청약 성적은<br><span class="hl">조용했어요</span>') +
           c.rows([('연산역 수자인', '84B타입만 2순위 마감'), ('일광 THE S 특별공급', '525세대에 16건')]) +
           '<p class="bd" style="margin-top:50px">남은 물량은 보통 무순위나 선착순으로 다시 나와요. 서두르기보다 조건을 비교할 시간이 있다는 뜻이기도 해요.</p>', 5, N),
    c.page(c.h('청약 전에<br><span class="hl">이것만</span> 확인해요') +
           c.rows([('같은 동네 신축 84㎡', '실거래 중위값'), ('계약금·중도금 조건', '총비용으로 계산'), ('입주 때 내 자금', '잔금 35~80%')]) +
           '<p class="bd" style="margin-top:56px">댓글에 <b>분석표</b>라고 남기면 단지별 주변 신축 시세표를 DM으로 보내 드려요.</p>', N, N,
           note='투자 권유가 아닌 공부 자료예요   '),
]

CAPTION = f'''12월 부산 분양, 새 아파트 값이 동네 시세의 두 배일까요?

일광 THE S 84㎡는 9억원대부터예요. 일광읍 84㎡는 최근 1년 중위값 {rb.eok(IL_MED)}에 거래됐어요.
연산역 수자인 센트리오 84㎡B는 9.16억, 연산동 2018년 이후 신축 84㎡ 중위값은 {rb.eok(YS_NEW)}예요.

청약 성적은 조용했어요. 연산역 수자인은 84㎡B만 2순위에서 마감했고, 일광 THE S 특별공급은 525세대에 16건이 들어왔어요.

남은 일정은 12월 15일 일광 THE S 발표, 21~23일 연산역 수자인 계약, 28~30일 일광 THE S 계약이에요. 15일엔 전국 여섯 단지가 같은 날 발표하니 중복 청약은 피하세요.

댓글에 "분석표"라고 남기면 단지별 주변 신축 시세표를 DM으로 보내 드려요.

출처: 청약홈·모집공고(언론 보도 인용), 국토교통부 실거래가(2025.12~2026.11)
투자 권유가 아닌 공부 자료예요.'''
TAGS = '#부부공 #부산부동산공부방 #부산분양 #부산청약 #일광더에스 #연산역수자인센트리오 #기장군아파트 #연제구아파트 #부산아파트 #내집마련공부'

# ---------------------------------------------------------------- 분석표
def report():
    so = lambda t: f'<div class="so">{t}</div>'
    sections = [
        ('12월 남은 일정', rb.table(['날짜', '단지', '내용'], [
            ['12월 15일', '일광 THE S', '당첨자 발표 (전국 6개 단지 같은 날, 중복 당첨 주의)'],
            ['12월 19~23일', '일광 THE S', '서류 접수'],
            ['12월 21~23일', '연산역 수자인 센트리오', '정당 계약'],
            ['12월 28~30일', '일광 THE S', '정당 계약']]) +
         so('발표일이 같은 단지에 두 곳 이상 넣었다가 모두 당첨되면 <b>전부 무효</b>가 될 수 있어요. 15일 발표 단지는 한 곳만 고르세요.')),
        ('일광 THE S: 분양가와 일광 실거래', rb.table(['구분', '84㎡ 가격', '비고'], [
            ['일광 THE S 분양가', f'<b>{rb.eok(IL_PRE)}~</b>', '3.3㎡당 2,408만원부터, 계약금 5%·중도금 60% 무이자'],
            ['일광읍 84㎡ 실거래 중위값', f'<b>{rb.eok(IL_MED)}</b>', f'최근 1년 {IL_N}건'],
            ['부산 전체 84㎡ 중위값', rb.eok(BS_MED), '같은 기간']]) +
         '<p class="lead" style="margin-top:14px">일광 신도시 2020년 입주 단지들의 최근 1년 84㎡ 거래예요.</p>' +
         rb.table(['단지', '준공', '세대', '거래', '84㎡ 중위값'], top_cx(il)) +
         so(f'THE S 84㎡ 분양가는 일광 신도시 신축 실거래의 <b>약 {IL_PRE / IL_MED:.1f}배</b>예요. 바다 앞 초고층·고급 마감이라 그대로 비교할 수는 없지만, 기장군에서 84㎡ 9억원대는 처음 보는 가격대라는 현장 반응도 있었어요.')),
        ('연산역 수자인 센트리오: 분양가와 연산동 실거래', rb.table(['구분', '84㎡ 가격', '비고'], [
            ['연산역 수자인 84㎡B 분양가', f'<b>{rb.eok(YS_PRE)}</b>', '일반분양 21세대, 59㎡는 6.5억대'],
            ['연산동 2018년 이후 신축 84㎡ 중위값', f'<b>{rb.eok(YS_NEW)}</b>', '최근 1년'],
            ['연산동 전체 84㎡ 중위값', rb.eok(YS_MED), f'최근 1년 {YS_N}건']]) +
         '<p class="lead" style="margin-top:14px">연산동 2015년 이후 입주 단지의 최근 1년 84㎡ 거래예요.</p>' +
         rb.table(['단지', '준공', '세대', '거래', '84㎡ 중위값'], top_cx(ys)) +
         so(f'84㎡는 동네 신축 중위값보다 <b>{(YS_PRE - YS_NEW) / 10000:.1f}억</b> 높아요. 일반분양의 85%가 59·74㎡라, 실제로 비교할 건 59㎡ 6.5억대와 주변 59㎡ 시세예요.')),
        ('청약 결과로 본 분위기', rb.table(['단지', '결과'], [
            ['연산역 수자인 센트리오', '84㎡B만 2순위 마감, 나머지 주택형은 공급보다 신청이 적었어요'],
            ['일광 THE S 특별공급', '525세대에 16건 신청 (0.03 대 1)']]) +
         so('신청이 공급보다 적으면 남은 집은 무순위·선착순으로 다시 나와요. 서두르지 않아도 되는 대신, <b>입주 때 시세가 분양가를 따라올지</b>는 더 꼼꼼히 봐야 해요.')),
        ('청약 전 체크리스트', rb.table(['확인할 것', '어디서', '왜'], [
            ['같은 동네 신축 84㎡ 실거래', '국토부 실거래가', '분양가가 비싼지 싼지 기준'],
            ['계약금·중도금·잔금 비율', '모집공고문', '잔금 35~80%를 입주 때 마련해야 해요'],
            ['발코니 확장·옵션 비용', '모집공고문', '분양가에 빠져 있는 경우가 많아요'],
            ['전매 제한·실거주 의무', '모집공고문', '두 단지 모두 비규제지역이라 실거주 의무 없음'],
            ['1순위 자격 지역', '모집공고문', '연산역 수자인은 부산·울산·경남 거주자 1순위']])),
    ]
    html = rb.page('12월 부산 분양', '분양 캘린더', '2026년 12월 11일',
                   '새 아파트 분양가,<br><span class="hl">동네 시세와 비교하면</span>',
                   '12월 부산에서 나온 두 단지를 주변 실거래 중위값과 나란히 놓았어요.',
                   '두 단지 모두 84㎡ 분양가가 동네 신축 실거래보다 한참 높아요.',
                   f'일광은 약 {IL_PRE / IL_MED:.1f}배, 연산은 동네 신축보다 {(YS_PRE - YS_NEW) / 10000:.1f}억 위. 청약 성적도 조용해서, 서두르기보다 조건을 비교할 때예요.',
                   [('일광 THE S 84㎡', f'{rb.eok(IL_PRE)}~', f'일광 중위 {rb.eok(IL_MED)}'),
                    ('연산역 수자인 84㎡B', rb.eok(YS_PRE), f'연산 신축 {rb.eok(YS_NEW)}'),
                    ('일광 특별공급', '0.03:1', '525세대에 16건')],
                   sections,
                   '· 분양 정보: 청약홈 입주자모집공고(2026.11.27 일광 THE S), 데일리안·헤럴드경제·아시아투데이·한국금융신문 보도, 청약 결과는 신아일보 주간분양과 청약홈 집계를 정리한 자료.<br>'
                   '· 실거래: 국토교통부 아파트 매매 실거래(해제 거래 제외, 2025.12~2026.11 신고분), 전용 80~86㎡를 84㎡로 봤어요.<br>'
                   '· 분양가는 같은 주택형 안에서도 층·향에 따라 달라요. 일광 THE S는 84㎡ 최저 공급가, 연산역 수자인은 84㎡B 최고가 기준이에요.<br>'
                   '· 분양 단지는 아직 지어지지 않은 새 아파트라 기존 아파트 실거래와 그대로 비교할 수는 없어요. 차이의 크기를 보는 참고용이에요.')
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    open(REPORT, 'w', encoding='utf-8').write(html)


if __name__ == '__main__':
    c.render(SLIDES, OUT)
    open(os.path.join(OUT, 'caption.txt'), 'w', encoding='utf-8').write(CAPTION + '\n')
    open(os.path.join(OUT, 'comment.txt'), 'w', encoding='utf-8').write(TAGS + '\n')
    open(os.path.join(OUT, 'report.txt'), 'w', encoding='utf-8').write(URL + '\n')
    report()
    print(IL_MED, IL_N, YS_MED, YS_NEW, BS_MED)
