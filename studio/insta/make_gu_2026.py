"""2026 구별 결산 16편 (저녁 슬롯: posts/YYYY-MM-DD-pm/, 12/16~12/31).
실행: python3 make_gu_2026.py [날짜 ...]   (없으면 전부)   MW=--noreel 이면 릴스 생략
표지는 항상 흰 표지(아침 게시물과 노랑이 이어지지 않게).
"""
import os
import re
import sys

import pandas as pd

import cards as c
from gu_cfg_2026 import GU, REDEV, REDEV_KIND

sys.path.insert(0, '/home/claude/busan/reports')
import report_base as rb  # noqa: E402

BASE = 'https://repopoofficial-coder.github.io/bubugong-bot/r/'
DOCS = '/home/claude/repo-bot/docs/r/'
N = 8
NOTE = '투자 권유가 아닌 공부 자료예요   '
CTA = '<p class="bd" style="margin-top:44px">댓글에 <b>분석표</b>라고 남기면 {} DM으로 보내 드려요.</p>'

f = pd.read_pickle('/home/claude/busan/data/cx_features.pkl').set_index('key')
s = pd.read_pickle('/home/claude/busan/data/sale.pkl')
s = s[~s.is_cancel.astype(bool)].copy()
s['ym'] = s.ym.astype(int)
Y26 = s[s.ym.between(202601, 202611)]
Y25 = s[s.ym.between(202501, 202511)]
E = rb.eok
pct = lambda a, b: (a / b - 1) * 100
B84_26 = Y26[Y26.area.between(80, 86)].price.median()


def nm(k, cut=13):
    n = f.loc[k, 'name'] if k in f.index else k.split('|')[-1]
    n = re.sub(r'\([0-9-]+\)$', '', n)
    return n if len(n) <= cut else n[:cut - 1] + '…'


def same_cx(a, b):
    ga, gb = a.groupby('key').ppsm.agg(['median', 'size']), b.groupby('key').ppsm.agg(['median', 'size'])
    j = ga.join(gb, lsuffix='_a', rsuffix='_b', how='inner')
    j = j[(j.size_a >= 3) & (j.size_b >= 3)]
    return pct(j.median_a, j.median_b).median(), len(j)


def bars(items, scale=420, on=0):
    mx = max(v for _, v in items)
    return '<div style="margin-top:40px">' + ''.join(
        f'<div class="bar{" on" if i == on else ""}"><span style="width:220px">{n}</span><i style="width:{v / mx * scale:.0f}px"></i><b>{E(v * 10000)}</b></div>'
        for i, (n, v) in enumerate(items)) + '</div>'


def emd_key(gu, e):
    return e.split()[0] if gu == '기장군' else e


def build(day, gu, slug, items, nexts):
    a, b = Y26[Y26.gu == gu].copy(), Y25[Y25.gu == gu].copy()
    a['eg'], b['eg'] = a.emd.map(lambda e: emd_key(gu, e)), b.emd.map(lambda e: emd_key(gu, e))
    a84, b84 = a[a.area.between(80, 86)], b[b.area.between(80, 86)]
    n, n25 = len(a), len(b)
    yoy = pct(n, n25)
    m84, m84p = a84.price.median(), b84.price.median()
    sc, ns = same_cx(a, b)
    sc = 0.0 if abs(sc) < 0.05 else sc
    g = a.groupby('key').agg(n=('price', 'size'), med=('price', 'median')).sort_values(['n', 'med'], ascending=[False, False])
    top5 = g.head(5)
    # 동별 84타입
    e84 = a84.groupby('eg').price.agg(['median', 'size'])
    e84 = e84[e84['size'] >= 10]
    use84 = len(e84) >= 2
    if use84:
        eb = e84.sort_values('size', ascending=False).head(5).sort_values('median', ascending=False)
    else:
        eb = a.groupby('eg').price.agg(['median', 'size']).sort_values('size', ascending=False).head(5).sort_values('median', ascending=False)
    hi = a.sort_values('price', ascending=False).head(3)
    up = '늘었' if yoy > 0 else '줄었'
    yoy_txt = '작년과 비슷했' if abs(yoy) < 0.5 else (f'작년보다 {abs(yoy):.1f}% {up}' if abs(yoy) < 1.5 else f'작년보다 {abs(yoy):.0f}% {up}')
    yoy_cell = '작년과 비슷' if abs(yoy) < 0.5 else f'작년보다 {yoy:+.0f}%'
    if abs(round(sc, 1)) < 1:
        mv = '거의 그대로였어요'
    else:
        mv = f'{abs(sc):.1f}% {"올랐" if sc > 0 else "내렸"}어요'
    line = f'거래는 {yoy_txt}고,<br>같은 단지끼리 보면 값은 {mv}.'
    rd, kind = REDEV[gu], REDEV_KIND.get(gu, '정비구역')
    rd_note = '정비사업이 적어 택지·개발 사업으로 골랐어요.' if kind == '개발지' else '2026년 인가·시공사 선정·분양 같은 진척과 보도 기준으로 골랐어요. 가격과는 관계없어요.'

    slides = [
        c.summary_cover('부부공 2026 결산', f'2026년 {gu} 아파트 한 해 정리', f'{gu}<br>2026 <span class="hl">결산</span>',
                        [('1~11월 매매', f'{n:,}', f'건, {yoy_cell}'), ('84타입 중위값', E(m84).replace('억', ''), '억, 1~11월'),
                         ('같은 단지 ㎡당', f'{sc:+.1f}%', '작년 같은 기간 대비')], line, paper=True),
        c.page(c.h(f'올해 {gu}에서<br><span class="hl">많이 팔린 단지</span>') +
               c.rows([(f'{i + 1}. {nm(k)}', f'{int(t.n)}건 · {E(t.med)}') for i, (k, t) in enumerate(top5.iterrows())]) +
               '<p class="bd" style="margin-top:44px">2026년 1~11월 매매 건수와 전체 면적 중위값이에요. 면적 구성이 달라 단지끼리 값 비교는 맞지 않아요.</p>', 2, N),
        c.page(c.h(f'동네마다<br><span class="hl">값이 달라요</span>') + bars([(e, v / 10000) for e, v in eb['median'].items()]) +
               f'<p class="bd">거래가 많은 동네 {len(eb)}곳의 올해 {"84타입" if use84 else "전체 면적"} 실거래 중위값이에요. 부산 84타입은 {E(B84_26)}예요.</p>', 3, N),
        c.page(c.h('올해 있었던 일<br><span class="hl">' + str(len(items)) + '가지</span>') + c.rows([(x['l'], x['r']) for x in items]) +
               '<p class="bd" style="margin-top:40px">언론 보도와 고시로 확인한 내용이에요. 출처는 캡션과 분석표에 있어요.</p>', 4, N),
        c.page(c.h(f'지금 가장 활발한<br><span class="hl">{kind} {len(rd)}곳</span>') + c.rows([(f'{i + 1}. {x["l"]}', x['r']) for i, x in enumerate(rd)]) +
               f'<p class="bd" style="margin-top:40px">{rd_note}</p>', 5, N),
        c.page(c.h('올해 가장 비싸게<br><span class="hl">팔린 집</span>') +
               c.rows([(f'{nm(t.key, 11)} {t.area:.0f}㎡', f'{E(t.price)} · {t.ym % 100}월') for _, t in hi.iterrows()]) +
               f'<p class="bd" style="margin-top:44px">올해 {gu} 매매 중 가장 높은 거래 세 건이에요. 같은 기간 {gu} 84타입 중위값은 {E(m84)}예요.{f" 84타입 거래가 {len(a84)}건뿐이라 경향으로만 보세요." if len(a84) < 40 else ""}</p>', 6, N),
        c.page(c.h('2027년에<br><span class="hl">볼 것</span>') + c.rows([(x['l'], x['r']) for x in nexts]) +
               '<p class="bd" style="margin-top:40px">일정은 보도·고시 기준이라 바뀔 수 있어요.</p>', 7, N),
        c.page(c.h(f'{gu} 2026,<br><span class="hl">한 장 정리</span>') +
               c.rows([('매매', f'{n:,}건, {yoy_cell}'), ('같은 단지 ㎡당', f'{sc:+.1f}%'), ('84타입 중위값', E(m84)), (f'가장 활발한 {kind}', rd[0]['l'])]) +
               f'<p class="bd" style="margin-top:36px">{line.replace("<br>", " ")}</p>' +
               CTA.format(f'{gu} 동별 시세와 {kind}·거래 TOP10을').replace('margin-top:44px', 'margin-top:16px'), N, N, note=NOTE),
    ]
    srcs = []
    for x in items + rd + nexts:
        for s_ in x['src'].split(', '):
            if s_ not in srcs:
                srcs.append(s_)
    cap = f'''2026년 {gu} 아파트 시장, 한 해 동안 어땠을까요?

1~11월 매매 {n:,}건 (작년 같은 기간 {n25:,}건)
84타입 실거래 중위값 {E(m84)} (작년 {E(m84p)})
같은 단지끼리 ㎡당 값 {sc:+.1f}% ({ns}개 단지)

거래는 {yoy_txt}어요. 같은 단지끼리 비교하면 값은 {mv}.

올해 있었던 일
''' + '\n'.join(x['cap'] for x in items) + '''

지금 가장 활발한 {kind}
''' + '\n'.join(f"{i + 1}. {x['l']}: {x['r']}" for i, x in enumerate(rd)) + '''

2027년에 볼 것
''' + '\n'.join(x['cap'] for x in nexts) + f'''

11월 계약분은 12월에도 신고돼서 건수는 조금 더 늘어요.

댓글에 "분석표"라고 남기면 {gu} 동별 시세와 {kind}·거래 TOP10을 DM으로 보내 드려요.

출처: {', '.join(srcs)}, 국토교통부 실거래가(2025.1~2026.11 신고분)
투자 권유가 아닌 공부 자료예요.'''
    e1 = eb.index[0].replace(' ', '')
    tags = f'#부부공 #부산부동산공부방 #{gu}아파트 #{gu}부동산 #2026결산 #부산아파트 #부산실거래 #{e1}아파트 #부산재개발 #내집마련공부'

    # 분석표
    t10 = []
    for i, (k, t) in enumerate(g.head(10).iterrows()):
        x = a[a.key == k]
        ar = x.groupby(x.area.round()).price.agg(['median', 'size'])
        ar = ar[ar['size'] >= 3]
        t10.append([str(i + 1), f'<b>{nm(k, 30)}</b>', f"{a[a.key == k].emd.iloc[0]}", f"{int(f.loc[k, 'built'])}" if k in f.index else '-',
                    f"{int(f.loc[k, 'n_all']):,}" if k in f.index else '-', f'{int(t.n)}건', ', '.join(f'{int(a_)}㎡ {E(p)}' for a_, p in ar['median'].items()) or '-'])
    et = a.groupby('eg').agg(n=('price', 'size'), med=('price', 'median')).join(a84.groupby('eg').price.agg(['median', 'size']).rename(columns={'median': 'm84', 'size': 'n84'})) \
        .join(b.groupby('eg').size().rename('o')).sort_values('n', ascending=False)
    erows = [[e, f'{int(t.n)}건', f'{int(t.o)}건' if t.o == t.o else '-', E(t.med), f'{E(t.m84)} ({int(t.n84)}건)' if t.n84 == t.n84 and t.n84 >= 5 else '-'] for e, t in et.iterrows()]
    mon = a.groupby('ym').size()
    mrows = [[f'{m % 100}월', f'{v:,}건', f"{int((b.ym == m - 100).sum()):,}건"] for m, v in mon.items()]
    sections = [
        ('한눈에 보는 2026년', rb.table(['항목', '2026년 1~11월', '2025년 1~11월', '변화'], [
            ['매매', f'{n:,}건', f'{n25:,}건', f'{yoy:+.1f}%'], ['84타입 중위값', f'<b>{E(m84)}</b> ({len(a84)}건)', f'{E(m84p)} ({len(b84)}건)', f'{pct(m84, m84p):+.1f}%'],
            ['㎡당 중위값', f'{a.ppsm.median():,.0f}만원', f'{b.ppsm.median():,.0f}만원', f'{pct(a.ppsm.median(), b.ppsm.median()):+.1f}%'],
            ['같은 단지끼리 ㎡당 변화', '-', '-', f'<b>{sc:+.1f}%</b> ({ns}곳)'], ['부산 84타입 중위값', E(B84_26), E(Y25[Y25.area.between(80, 86)].price.median()), '-']]) +
         '<div class="so">"같은 단지끼리"는 두 해 모두 3건 이상 거래된 단지의 ㎡당 중위값 변화를 모아 가운데 값을 본 거예요. 구 전체 중위값은 어떤 단지가 많이 거래됐는지에 따라 흔들려서 함께 봐야 해요.</div>'),
        ('올해 있었던 일', rb.table(['시점', '내용', '출처'], [[x['when'], x['rep'], x['src']] for x in items]) +
         '<p class="sm">언론 보도·고시 기준이에요. 일정은 바뀔 수 있어요.</p>'),
        (f'지금 가장 활발한 {kind} {len(rd)}곳', rb.table(['구역', '단계', '내용', '출처'], [[f"<b>{x['l']}</b>", x['r'], x['rep'], x['src']] for x in rd]) +
         f'<p class="sm">{rd_note} 단계는 보도·고시 기준이에요.</p>'),
        ('2027년에 볼 것', rb.table(['시점', '내용', '출처'], [[x['when'], x['rep'], x['src']] for x in nexts])),
        ('올해 거래 TOP10 (면적별 중위값)', rb.table(['순위', '단지', '동', '준공', '세대수', '매매', '면적별 중위값(3건 이상)'], t10)),
        ('동별 시세 (2026년 1~11월)', rb.table(['동', '매매', '작년 같은 기간', '중위값(전 면적)', '84타입 중위(5건 이상)'], erows) +
         '<p class="sm">거래가 적은 동은 몇 건에 값이 크게 흔들려요. 경향으로만 보세요.</p>'),
        ('월별 매매', rb.table(['월', '2026년', '2025년'], mrows)),
    ]
    rep = rb.page(f'{gu} 2026 결산', '2026 결산', f'2026년 12월 {int(day[-2:])}일', f'{gu}<br>2026 <span class="hl">결산</span>',
                  f'2026년 1~11월 {gu} 아파트 실거래와 올해 있었던 일을 한 장에 정리했어요.',
                  f'{gu} 1~11월 매매 {n:,}건, 작년보다 {yoy:+.1f}%예요.',
                  f'같은 단지끼리 보면 ㎡당 값은 {sc:+.1f}%({ns}곳)예요. 84타입 중위값은 {E(m84)}로 부산 전체({E(B84_26)})와 비교해 보세요.',
                  [('1~11월 매매', f'{n:,}건', f'작년 {n25:,}건'), ('84타입 중위값', E(m84), f'작년 {E(m84p)}'), ('같은 단지 ㎡당', f'{sc:+.1f}%', f'{ns}개 단지')],
                  sections,
                  '· ' + ', '.join(srcs) + '.<br>· 국토교통부 아파트 매매 실거래(해제 거래 제외, 2025.1~2026.11 신고분). 84타입은 전용 80~86㎡. 11월 계약분은 12월에도 신고돼 건수가 늘 수 있어요.')
    return dict(day=day, slug=f'{slug}-2026', slides=slides, caption=cap, tags=tags, report=rep, reel=f'{gu} 2026 결산')


FIX = lambda x: x.replace('+0.0%', '0.0%').replace('억예요', '억이에요').replace('억로 ', '억으로 ').replace('억와 ', '억과 ').replace('만원예요', '만원이에요')

if __name__ == '__main__':
    import make_reel
    want = sys.argv[1:]
    for day, gu, slug, items, nexts in GU:
        if want and day not in want:
            continue
        p = build(day, gu, slug, items, nexts)
        p['caption'], p['report'], p['slides'] = FIX(p['caption']), FIX(p['report']), [FIX(x) for x in p['slides']]
        key = f'{day}-pm'
        out = os.path.join(c.m.HERE, 'out_posts', key)
        c.render(p['slides'], out)
        url = f"{BASE}{key}-{p['slug']}.html"
        open(os.path.join(out, 'caption.txt'), 'w', encoding='utf-8').write(p['caption'] + '\n')
        open(os.path.join(out, 'comment.txt'), 'w', encoding='utf-8').write(p['tags'] + '\n')
        open(os.path.join(out, 'report.txt'), 'w', encoding='utf-8').write(url + '\n')
        open(f"{DOCS}{key}-{p['slug']}.html", 'w', encoding='utf-8').write(p['report'])
        if '--noreel' not in os.environ.get('MW', ''):
            make_reel.build(out, os.path.join(out, 'reel.mp4'), p['reel'])
        print('ok', key)
