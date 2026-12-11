"""12/12(토) A vs B: 5억대 84타입, 구축 대단지 vs 신축 나홀로 — 카드뉴스 + 분석표."""
import os
import sys

import pandas as pd

import cards as c
from make_pinned_v2 import cover

sys.path.insert(0, '/home/claude/busan/reports')
import report_base as rb  # noqa: E402

DAY = '2026-12-12'
OUT = os.path.join(c.m.HERE, 'out_posts', DAY)
REPORT = f'/home/claude/repo-bot/docs/r/{DAY}-avsb.html'
URL = f'https://repopoofficial-coder.github.io/bubugong-bot/r/{DAY}-avsb.html'
N = 6
A = '금정구|구서동|1051|구서동롯데캐슬골드1단지(1051)'
B = '연제구|연산동|1361-9|시청역SKVIEW'
NA, NB = '구서 롯데캐슬골드 1단지', '시청역 SK뷰'

f = pd.read_pickle('/home/claude/busan/data/cx_features.pkl').set_index('key')
s = pd.read_pickle('/home/claude/busan/data/sale.pkl')
r = pd.read_pickle('/home/claude/busan/data/rent.pkl')
s = s[~s.is_cancel.astype(bool)].copy()
s['ym'] = s.ym.astype(int)


def stat(k):
    d = s[s.key == k]
    c_, p = d[d.ym.between(202512, 202611)], d[d.ym.between(202412, 202511)]
    c84 = c_[c_.area.between(80, 86)]
    j = r[(r.key == k) & (r.monthly == 0) & r.area.between(80, 86)].deposit.median()
    fx = f.loc[k]
    peak = d[d.ym.between(202107, 202206)].ppsm.median()
    q = d.assign(q=(d.ym // 100).astype(str) + 'Q' + (((d.ym % 100) - 1) // 3 + 1).astype(str)).groupby('q').ppsm.median()
    return dict(built=int(fx.built), units=int(fx.n_all), stn=fx.stn_name, stn_m=fx.stn_m, seomyeon=fx['d_서면'] / 1000,
                centum=fx['d_센텀시티'] / 1000, maxf=int(fx.max_floor), n=len(c_), n84=len(c84), med84=c84.price.median(),
                lo=c84.price.min(), hi=c84.price.max(), jr=j / c84.price.median() * 100, chg=(c_.ppsm.median() / p.ppsm.median() - 1) * 100,
                dd=(c_.ppsm.median() / peak - 1) * 100, q=q, areas=sorted(set(int(round(a)) for a in c_.area)))


SA, SB = stat(A), stat(B)


def vs(rows):
    head = (f'<div style="display:grid;grid-template-columns:1.1fr 1fr 1fr;gap:0;margin-top:44px;border-top:3px solid #111">'
            f'<div></div><div class="bh" style="font-size:34px;padding:18px 0">A</div><div class="bh" style="font-size:34px;padding:18px 0">B</div>')
    body = ''.join(f'<div style="font-size:28px;color:#555;padding:20px 0;border-top:1.5px solid #DEDED8">{k}</div>'
                   f'<div style="font-family:BHS;font-size:40px;padding:16px 0;border-top:1.5px solid #DEDED8">{a}</div>'
                   f'<div style="font-family:BHS;font-size:40px;padding:16px 0;border-top:1.5px solid #DEDED8">{b}</div>' for k, a, b in rows)
    return head + body + '</div>'


SLIDES = [
    c.summary_cover('부부공 A vs B', f'같은 5억대 84타입 · {NA} vs {NB}', '구축 대단지<br>vs <span class="hl">신축 나홀로</span>',
                    [('84타입 중위값', f"{SA['med84']/10000+1e-9:.2f} · {SB['med84']/10000+1e-9:.2f}", '억, A · B'),
                     ('1년 거래', f"{SA['n']} · {SB['n']}", '건, A · B'), ('연식', f"{2026-SA['built']} · {2026-SB['built']}", '년 차, A · B')],
                    'B가 3천만원 싸고 12년 새 집,<br>A는 거래가 세 배 넘게 많아요.', paper=True),
    c.page(c.h(f'A {NA}<br>B {NB}') + vs([
        ('준공', f"{SA['built']}년", f"{SB['built']}년"), ('세대수', f"{SA['units']}", f"{SB['units']}"),
        ('가까운 역', f"{SA['stn']} {SA['stn_m']:.0f}m", f"{SB['stn']} {SB['stn_m']:.0f}m"),
        ('서면까지', f"{SA['seomyeon']:.1f}km", f"{SB['seomyeon']:.1f}km")]), 2, N),
    c.page(c.h('84타입 값은<br><span class="hl">3천만원 차이</span>') +
           c.bars([('A 구서', SA['med84'] / 10000), ('B 시청역', SB['med84'] / 10000)], scale=520, on=None) +
           f'<p class="bd">최근 1년 84타입 실거래 중위값이에요. B가 조금 싸면서 12년 더 새 아파트예요. 대신 A는 단지가 다섯 배 넘게 커요.</p>', 3, N),
    c.page(c.h('팔 때를 생각하면<br>거래량이 <span class="hl">세 배 넘게</span>') + c.big(f"{SA['n']}", f" vs {SB['n']}건") +
           f'<p class="bd">최근 1년 거래 건수예요. 거래가 많은 단지는 팔고 싶을 때 살 사람을 찾기 쉬워요. 전세가율은 A {SA["jr"]:.0f}%, B {SB["jr"]:.0f}%예요.</p>', 4, N),
    c.page(c.h('둘 다 고점보다<br><span class="hl">20% 넘게</span> 낮아요') +
           c.rows([('2021~22년 고점 대비 ㎡당', f"A {SA['dd']:.0f}% · B {SB['dd']:.0f}%"), ('최근 1년 ㎡당 변화', f"A {SA['chg']:+.1f}% · B {SB['chg']:+.1f}%")]) +
           '<p class="bd" style="margin-top:50px">고점 대비로는 비슷하게 빠졌고, 최근 1년은 A가 조금 먼저 움직였어요.</p>', 5, N),
    c.page(c.h('나라면<br><span class="hl">어디를</span> 볼까') +
           c.rows([('서면·시청으로 출퇴근', 'B 쪽이 가까워요'), ('아이 키우며 오래 살 집', 'A 큰 단지'), ('나중에 팔 때', 'A 거래가 많아요')]) +
           '<p class="bd" style="margin-top:56px">댓글에 <b>분석표</b>라고 남기면 두 단지 10년 가격 흐름과 평형별 시세를 DM으로 보내 드려요.</p>', N, N,
           note='투자 권유가 아닌 공부 자료예요   '),
]

CAPTION = f'''같은 5억대 84타입, 구축 대단지와 신축 나홀로 중 어디를 고를까요?

A {NA}: {SA['built']}년, {SA['units']}세대, {SA['stn']}역 {SA['stn_m']:.0f}m
B {NB}: {SB['built']}년, {SB['units']}세대, {SB['stn']}역 {SB['stn_m']:.0f}m

최근 1년 84타입 실거래 중위값은 A {rb.eok(SA['med84'])}, B {rb.eok(SB['med84'])}예요. B가 3천만원쯤 싸고 12년 새 아파트예요.
대신 거래는 A {SA['n']}건, B {SB['n']}건으로 A가 세 배 넘게 많아요. 팔 때 살 사람 찾기가 쉬운 쪽이에요.

서면·시청 출퇴근이 중요하면 B, 큰 단지에서 오래 살고 싶으면 A. 정답은 내 생활에 달려 있어요.

댓글에 "분석표"라고 남기면 두 단지 10년 가격 흐름과 평형별 시세를 DM으로 보내 드려요.

출처: 국토교통부 실거래가(2025.12~2026.11), 역 거리는 직선거리
투자 권유가 아닌 공부 자료예요.'''
TAGS = '#부부공 #부산부동산공부방 #부산아파트 #구서동아파트 #연산동아파트 #금정구아파트 #연제구아파트 #부산실거래 #아파트비교 #내집마련공부'


def chart(qa, qb):
    q = sorted(set(qa.index) | set(qb.index))
    q = [x for x in q if x >= '2016Q1']
    W, H, L, R, T, B_ = 700, 300, 46, 12, 16, 32
    vals = [v for v in list(qa.reindex(q)) + list(qb.reindex(q)) if v == v]
    lo, hi = min(vals) * 0.95, max(vals) * 1.05
    X = lambda i: L + (W - L - R) * i / (len(q) - 1)
    Y = lambda v: T + (H - T - B_) * (1 - (v - lo) / (hi - lo))
    out = [f'<svg viewBox="0 0 {W} {H}" style="width:100%;height:auto;display:block;background:#fff;border:2px solid #111">']
    for i, lab in enumerate(q):
        if lab.endswith('Q1') and int(lab[:4]) % 2 == 0:
            out.append(f'<text x="{X(i):.0f}" y="{H-10}" font-size="12" text-anchor="middle" fill="#888">{lab[:4]}</text>')
    for ser, col, nm in [(qa, '#111', 'A'), (qb, '#D4A800', 'B')]:
        pts = [(X(i), Y(ser.get(lab))) for i, lab in enumerate(q) if lab in ser.index]
        out.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{col}" stroke-width="3"/>')
        out.append(f'<text x="{pts[-1][0]-4:.0f}" y="{pts[-1][1]-8:.0f}" font-size="13" font-weight="700" text-anchor="end" fill="{col}">{nm}</text>')
    out.append('</svg>')
    return ''.join(out)


def report():
    so = lambda t: f'<div class="so">{t}</div>'
    t = lambda k, a, b: [k, a, b]
    sections = [
        ('두 단지 기본 정보', rb.table(['항목', f'A {NA}', f'B {NB}'], [
            t('준공', f"{SA['built']}년", f"{SB['built']}년"), t('세대수', f"{SA['units']:,}", f"{SB['units']:,}"),
            t('최고층', f"{SA['maxf']}층", f"{SB['maxf']}층"),
            t('가까운 역(직선)', f"{SA['stn']}역 {SA['stn_m']:.0f}m", f"{SB['stn']}역 {SB['stn_m']:.0f}m"),
            t('서면·센텀시티(직선)', f"{SA['seomyeon']:.1f}km · {SA['centum']:.1f}km", f"{SB['seomyeon']:.1f}km · {SB['centum']:.1f}km"),
            t('최근 1년 거래된 면적(㎡)', ', '.join(map(str, SA['areas'])), ', '.join(map(str, SB['areas'])))])),
        ('최근 1년 84타입 실거래', rb.table(['항목', 'A', 'B'], [
            t('중위값', f"<b>{rb.eok(SA['med84'])}</b>", f"<b>{rb.eok(SB['med84'])}</b>"),
            t('최저 ~ 최고', f"{rb.eok(SA['lo'])} ~ {rb.eok(SA['hi'])}", f"{rb.eok(SB['lo'])} ~ {rb.eok(SB['hi'])}"),
            t('84타입 거래 / 전체 거래', f"{SA['n84']}건 / {SA['n']}건", f"{SB['n84']}건 / {SB['n']}건"),
            t('전세가율(84타입)', f"{SA['jr']:.0f}%", f"{SB['jr']:.0f}%")]) +
         so(f'값은 B가 {(SA["med84"] - SB["med84"]) / 10000:.1f}억 낮고, 거래는 A가 {SA["n"] / SB["n"]:.1f}배 많아요. B는 전세가율이 높아 매매가와 전세가 차이가 작은 편이에요.')),
        ('10년 가격 흐름(㎡당 분기 중위값)', chart(SA['q'], SB['q']) +
         rb.table(['항목', 'A', 'B'], [t('2021~22년 고점 대비', f"{SA['dd']:.0f}%", f"{SB['dd']:.0f}%"), t('최근 1년 변화', f"{SA['chg']:+.1f}%", f"{SB['chg']:+.1f}%")]) +
         so('두 단지 모두 2021~22년에 크게 올랐다가 비슷한 폭으로 내려왔어요. 거래가 적은 B는 분기마다 출렁임이 커요.')),
        ('현장에서 확인할 것', rb.table(['확인할 것', 'A 구축 대단지', 'B 신축 나홀로'], [
            ['주차', '지하 연결 여부, 세대당 대수', '세대당 대수, 기계식 여부'],
            ['관리비', '대단지라 공용 관리비가 나뉘는 편', '소단지라 세대당 부담이 클 수 있음'],
            ['수리 상태', '20년 차: 배관·외벽·엘리베이터', '하자보수 기간과 처리 이력'],
            ['생활', '단지 안 상가·놀이터', '역·상권과 바로 붙은 편의'],
            ['경사', '구서동 언덕 여부를 걸어서', '대로변 소음']])),
    ]
    html = rb.page(f'{NA} vs {NB}', 'A vs B', '2026년 12월 12일', '5억대 84타입,<br><span class="hl">구축 대단지 vs 신축 나홀로</span>',
                   f'{NA}와 {NB}를 같은 기준(국토부 실거래, 최근 1년)으로 비교했어요.',
                   '값은 B가 조금 싸고 새 집, 거래는 A가 훨씬 많아요.',
                   '출퇴근 거리가 중요하면 B, 큰 단지에서 오래 살며 팔 때 편한 쪽을 원하면 A가 맞아요.',
                   [('84타입 중위값', f"{rb.eok(SA['med84'])} · {rb.eok(SB['med84'])}", 'A · B'),
                    ('1년 거래', f"{SA['n']} · {SB['n']}건", 'A · B'), ('준공', f"{SA['built']} · {SB['built']}", 'A · B')],
                   sections,
                   '· 국토교통부 아파트 매매·전월세 실거래(해제 거래 제외, 2015.12~2026.11 신고분). 84타입은 전용 80~86㎡.<br>'
                   '· 역·서면·센텀시티 거리는 직선거리라 실제 걷는 거리와 달라요.<br>'
                   '· 한 단지의 분기 중위값은 거래가 적으면 층·향 차이로 크게 출렁여요.')
    open(REPORT, 'w', encoding='utf-8').write(html)


if __name__ == '__main__':
    c.render(SLIDES, OUT)
    open(os.path.join(OUT, 'caption.txt'), 'w', encoding='utf-8').write(CAPTION + '\n')
    open(os.path.join(OUT, 'comment.txt'), 'w', encoding='utf-8').write(TAGS + '\n')
    open(os.path.join(OUT, 'report.txt'), 'w', encoding='utf-8').write(URL + '\n')
    report()
    print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in SA.items() if k not in ('q',)})
    print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in SB.items() if k not in ('q',)})
