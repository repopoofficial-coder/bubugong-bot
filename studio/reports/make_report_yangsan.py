"""양산선 개통 분석표(심화) — 1호선 북부(구서·두실·남산·범어사·노포) 생활권.
python make_report_yangsan.py OUT.html
구성: 한 줄 결론 → 핵심 숫자 3 → 기본 정보 → 과거 노선 개통 사례 → 10년 흐름 → 역별 요약 → 전세·공급 → 점수 → 단지표 → 지켜볼 지표 → 방법·한계
리포트 원칙: 단지 등급·점수는 넣지 않는다. 비교는 "지역 평균", "중위값"으로 표현한다.
"""
import html
import json
import sys

import numpy as np
import pandas as pd

D = '/home/claude/busan'
NORTH = ['구서', '두실', '남산', '범어사', '노포']
CUR, PREV = (202512, 202611), (202412, 202511)
CASES = [  # 과거 부산 새 노선: (이름, 개통 연월, 새 역들, 비교할 구)
    ('1호선 다대선', 201704, ['동매', '장림', '신장림', '낫개', '다대포항', '다대포해수욕장'], ['사하구']),
    ('동해선 부전~일광', 201701, ['거제해맞이', '안락', '재송', '신해운대', '송정', '오시리아', '기장', '일광'],
     ['해운대구', '수영구', '동래구', '연제구', '기장군']),
]


def eok(v):
    if v is None or pd.isna(v):
        return '–'
    v = float(v)
    return f'{v/10000:.2f}억' if v >= 10000 else f'{v:,.0f}만'


def pct(v, sign=True):
    return '–' if v is None or pd.isna(v) else (f'{v:+.1f}%' if sign else f'{v:.1f}%')


def load():
    f = pd.read_pickle(f'{D}/data/cx_features.pkl')
    s = pd.read_pickle(f'{D}/data/sale.pkl')
    s = s[~s.is_cancel.astype(bool)].copy()
    s['ym'] = s.ym.astype(int)
    s['mi'] = (s.ym // 100) * 12 + (s.ym % 100) - 1
    s = s.merge(f[['key', 'stn_name', 'stn_m']], on='key', how='left')
    r = pd.read_pickle(f'{D}/data/rent.pkl').merge(f[['key', 'stn_name']], on='key', how='left')
    sc = pd.read_csv(f'{D}/scoring/scores_2026-11.csv')
    sup = pd.read_csv(f'{D}/data/supply_aptgin_2026.csv')
    cfg = json.load(open(f'{D}/scoring/score_config.json'))['categories']
    return f, s, r, sc, sup, cfg


def event(s, stations, gus, open_ym, maxd=800):
    """같은 단지의 개통 전 12개월 대비 ㎡당 중위가 변화: 새 역 800m 이내 vs 같은 구 나머지."""
    o = (open_ym // 100) * 12 + (open_ym % 100) - 1
    d = s[s.gu.isin(gus)].copy()
    d['rel'] = d.mi - o
    d['treat'] = d.stn_name.isin(stations) & (d.stn_m <= maxd)

    def win(a, b):
        return d[d.rel.between(a, b)].groupby(['key', 'treat']).agg(p=('ppsm', 'median'), n=('ppsm', 'size'))
    pre, out = win(-12, -1), []
    for a, b in [(0, 11), (12, 23), (24, 35)]:
        j = pre.join(win(a, b), lsuffix='_pre', rsuffix='_post', how='inner')
        j = j[(j.n_pre >= 3) & (j.n_post >= 3)].reset_index()
        j['chg'] = (j.p_post / j.p_pre - 1) * 100
        j['w'] = np.minimum(j.n_pre, j.n_post)
        t, c = j[j.treat], j[~j.treat]
        out.append(dict(t=np.average(t.chg, weights=t.w), c=np.average(c.chg, weights=c.w), nt=len(t), nc=len(c)))
    return out


def build():
    f, s, r, sc, sup, cfg = load()
    cx = f[f.stn_name.isin(NORTH) & (f.n_all >= 100)][['key', 'name', 'emd', 'built', 'n_all', 'stn_name', 'stn_m']].copy()
    is84 = lambda d: d[d.area.between(80, 86)]
    cur, prev = s[s.ym.between(*CUR)], s[s.ym.between(*PREV)]
    m = cur[cur.key.isin(cx.key)]
    a = m.groupby('key').agg(n=('price', 'size'), ppsm=('ppsm', 'median'))
    a['med84'] = is84(m).groupby('key').price.median()
    b = prev[prev.key.isin(cx.key)].groupby('key').agg(n_prev=('price', 'size'), ppsm_prev=('ppsm', 'median'))
    jeon = r[(r.monthly == 0) & r.area.between(80, 86)]
    jr = (jeon.groupby('key').deposit.median() / is84(cur).groupby('key').price.median() * 100).rename('jr')
    cx = cx.merge(a, left_on='key', right_index=True, how='left').merge(b, left_on='key', right_index=True, how='left')
    cx = cx.merge(jr, left_on='key', right_index=True, how='left')
    ok = (cx.n.fillna(0) >= 5) & (cx.n_prev.fillna(0) >= 5)
    cx['chg'] = ((cx.ppsm / cx.ppsm_prev - 1) * 100).where(ok)
    cx['age'] = 2026 - cx.built

    st = []
    for name in NORTH:
        g = cx[cx.stn_name == name]
        if g.empty:
            continue
        w = g.dropna(subset=['chg'])
        dd = is84(cur[cur.key.isin(g.key)])
        st.append(dict(st=name, cnt=len(g), units=int(g.n_all.sum()), age=g.age.mean(), n=int(g.n.fillna(0).sum()),
                       med84=dd.price.median() if len(dd) else None, n84=len(dd),
                       chg=(w.chg * w.n).sum() / w.n.sum() if len(w) else None, jr=g.jr.median()))
    st = pd.DataFrame(st)

    # 10년 흐름: 단지별 전체기간 중위 ㎡당가 대비 상대가격의 분기 중위수, 2019Q1=100
    s['grp'] = np.where(s.stn_name.isin(NORTH), '1호선 북부', np.where(s.gu == '금정구', '금정구 나머지', '부산 그 외'))
    s['q'] = (s.ym // 100).astype(str) + 'Q' + (((s.ym % 100) - 1) // 3 + 1).astype(str)
    s['rel'] = s.ppsm / s.groupby('key').ppsm.transform('median')
    idx = s.groupby(['grp', 'q']).rel.median().unstack(0)
    idx = idx / idx.loc['2019Q1'] * 100
    idx = idx.loc[idx.index >= '2016Q1', ['1호선 북부', '금정구 나머지', '부산 그 외']]

    # 전세가율(같은 단지 84㎡ 전세 중위 / 매매 중위)
    k = is84(cur).groupby('key').price.median().to_frame('s').join(jeon.groupby('key').deposit.median().to_frame('j'), how='inner')
    k = k.join(f.set_index('key')[['stn_name', 'gu']])
    k['jr'] = k.j / k.s * 100
    jr_tbl = dict(north=k[k.stn_name.isin(NORTH)].jr.median(), gj=k[k.gu == '금정구'].jr.median(), bs=k.jr.median())

    vol = s[s.stn_name.isin(NORTH) & (s.ym >= 202412)].groupby('ym').size()
    cols = ['가격적정성', '입지', '상품성', '흐름', '수급', '타이밍']
    cat = pd.DataFrame({'here': sc[sc.key.isin(cx.key)][cols].mean(), 'bs': sc[cols].mean(),
                        'max': pd.Series(dict(zip(cols, [c['max'] for c in cfg])))})
    return dict(cx=cx, st=st, idx=idx, jr=jr_tbl, vol_cur=vol.loc[202512:].mean(), vol_prev=vol.loc[:202511].mean(), cat=cat,
                bs_med84=is84(cur).price.median(), gj_med84=is84(cur[cur.gu == '금정구']).price.median(),
                nb_med84=is84(cur[cur.key.isin(cx.key)]).price.median(),
                bs_age=2026 - f[f.key.isin(cur.key.unique())].built.median(), nb_age=2026 - cx.built.median(),
                bs_ppsm=cur.ppsm.median(), nb_ppsm=cur[cur.key.isin(cx.key)].ppsm.median(),
                cases=[(n, ym, event(s, sts, gus, ym)) for n, ym, sts, gus in CASES],
                sup=sup[sup.gu == '금정구'].iloc[0])


def line_chart(idx):
    cols = {'1호선 북부': '#111111', '금정구 나머지': '#D4A800', '부산 그 외': '#A3A39A'}
    q = list(idx.index)
    W, H, L, R, T, B = 700, 320, 40, 12, 16, 32
    lo, hi = 85, 130
    X = lambda i: L + (W - L - R) * i / (len(q) - 1)
    Yp = lambda v: T + (H - T - B) * (1 - (v - lo) / (hi - lo))
    svg = [f'<svg viewBox="0 0 {W} {H}" style="width:100%;height:auto;display:block;background:#fff;border:2px solid #111">']
    for v in range(90, 131, 10):
        svg.append(f'<line x1="{L}" x2="{W-R}" y1="{Yp(v):.0f}" y2="{Yp(v):.0f}" stroke="#E4E4DC"/>'
                   f'<text x="{L-6}" y="{Yp(v)+4:.0f}" font-size="12" text-anchor="end" fill="#888">{v}</text>')
    for i, lab in enumerate(q):
        if lab.endswith('Q1') and int(lab[:4]) % 2 == 0:
            svg.append(f'<text x="{X(i):.0f}" y="{H-10}" font-size="12" text-anchor="middle" fill="#888">{lab[:4]}</text>')
    ys = []
    for g, c in cols.items():
        pts = ' '.join(f'{X(i):.1f},{Yp(v):.1f}' for i, v in enumerate(idx[g]) if pd.notna(v))
        svg.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="{3.4 if g == "1호선 북부" else 2.2}" stroke-linejoin="round"/>')
        ys.append((Yp(idx[g].iloc[-1]), g, c))
    ys.sort()
    last = -99
    for y, g, c in ys:  # 라벨 겹침 방지
        y = max(y, last + 16)
        last = y
        svg.append(f'<text x="{W-R-4}" y="{y-6:.0f}" font-size="13" font-weight="700" text-anchor="end" fill="{c}">{g} {idx[g].iloc[-1]:.0f}</text>')
    svg.append('</svg>')
    return ''.join(svg)


def page(d):
    e = html.escape
    cx, st, idx, jr, sup = d['cx'], d['st'], d['idx'], d['jr'], d['sup']
    peak, now = idx.max(), idx.iloc[-1]
    dd = (now / peak - 1) * 100
    gs = st.set_index('st')
    c1, c2 = d['cases'][0][2], d['cases'][1][2]
    case_rows = ''
    for name, ym, res in d['cases']:
        for i, (lab, x) in enumerate(zip(['개통 후 1년', '2년 차', '3년 차'], res)):
            case_rows += (f'<tr><td>{"<b>" + name + "</b><small>" + str(ym // 100) + "년 " + str(ym % 100) + "월</small>" if i == 0 else ""}</td><td>{lab}</td>'
                          f'<td><b>{pct(x["t"])}</b><small>{x["nt"]}개 단지</small></td><td>{pct(x["c"])}<small>{x["nc"]}개 단지</small></td>'
                          f'<td class="{"dn" if x["t"] < x["c"] else "up"}"><b>{x["t"]-x["c"]:+.1f}%p</b></td></tr>')
    st_rows = ''.join(
        f'<tr><td><b>{r.st}</b></td><td>{r.cnt}곳 · {r.units:,}세대</td><td>{r.age:.0f}년</td><td>{r.n}건</td>'
        f'<td><b>{eok(r.med84)}</b><small>{r.n84}건</small></td><td class="{"up" if (r.chg or 0) > 0 else "dn"}">{pct(r.chg)}</td><td>{pct(r.jr, False)}</td></tr>'
        for r in st.itertuples())
    cx_rows = ''.join(
        f'<tr><td><b>{e(r.name)}</b><small>{e(r.emd)}</small></td><td>{int(r.built)}</td><td>{int(r.n_all):,}</td>'
        f'<td>{r.stn_name}<small>직선 {r.stn_m:,.0f}m</small></td><td>{int(r.n) if pd.notna(r.n) else 0}</td>'
        f'<td>{eok(r.med84)}</td><td>{pct(r.chg)}</td><td>{pct(r.jr, False)}</td></tr>'
        for r in cx.sort_values(['stn_name', 'n_all'], ascending=[True, False]).itertuples())
    trend_rows = ''.join(f'<tr><td><b>{g}</b></td><td>{peak[g]:.1f}<small>{idx[g].idxmax()[:4]}년 {idx[g].idxmax()[-1]}분기</small></td>'
                         f'<td>{now[g]:.1f}</td><td class="dn">{dd[g]:+.1f}%</td></tr>' for g in idx.columns)
    nq = idx.index[-1]
    return f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>부부공 분석표 · 양산선 개통과 1호선 북부</title>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@700;900&family=Noto+Sans+KR:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>
:root{{--y:#FFE14D;--k:#111;--p:#FAFAF6;--g:#666}}
*{{box-sizing:border-box}}body{{margin:0;background:#fff;color:var(--k);font-family:'Noto Sans KR',sans-serif;line-height:1.65;letter-spacing:-.01em}}
header{{padding:22px 20px 8px;max-width:760px;margin:auto}}
.chip{{display:inline-block;background:var(--k);color:var(--y);font-weight:700;font-size:13px;padding:4px 10px}}
h1{{font-family:'Noto Serif KR',serif;font-weight:900;font-size:38px;line-height:1.22;letter-spacing:-.02em;margin:22px 0 8px}}
h2{{font-family:'Noto Serif KR',serif;font-weight:900;font-size:25px;line-height:1.35;margin:48px 0 8px;padding-top:14px;border-top:3px solid var(--k)}}
h2 .n{{font-family:'Noto Sans KR';font-weight:700;font-size:15px;color:var(--g);margin-right:8px;vertical-align:4px}}
.hl{{background:linear-gradient(transparent 58%,var(--y) 58%)}}
main{{max-width:760px;margin:auto;padding:0 20px 40px}}
.lead{{color:#333;font-size:15px}}.sm{{font-size:12px;color:var(--g)}}
.box{{background:#fff;border:2.5px solid var(--k);padding:14px 16px;font-size:14px;margin:14px 0}}
.box b,.so b,.lead b{{background:linear-gradient(transparent 55%,var(--y) 55%)}}
.so{{border-left:6px solid var(--y);background:#fff;padding:10px 14px;margin:12px 0;font-size:15px}}

.k3{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:14px 0}}
.k3 div{{background:#fff;border:2px solid var(--k);padding:10px;font-size:12px;line-height:1.4}}
k3b{{}}
.k3 b{{display:block;font-family:'Noto Serif KR',serif;font-weight:900;font-size:26px;line-height:1.2;margin:2px 0}}
.facts{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0}}
.facts div{{background:#fff;border:2px solid var(--k);padding:10px 12px;font-size:13px}}.facts b{{display:block;font-size:18px}}
.tw{{overflow-x:auto;border-top:3px solid var(--k)}}
table{{border-collapse:collapse;width:100%;font-size:13px;white-space:nowrap}}
th{{text-align:left;color:var(--g);font-weight:700;padding:8px 6px;border-bottom:1.5px solid #BDBDB5}}
td{{padding:9px 6px;border-bottom:1px solid #DDD;vertical-align:top}}td small{{display:block;color:var(--g);font-size:11px}}
.up{{color:#C62828}}.dn{{color:#1565C0}}
ol{{padding-left:20px}}li{{margin:8px 0}}li small{{display:block;color:var(--g)}}.g{{background:var(--k);color:var(--y);font-size:12px;padding:1px 7px;margin-left:4px}}
.toc{{font-size:13px;color:#333;margin:10px 0 0;padding-left:18px}}
footer{{max-width:760px;margin:auto;padding:16px 20px 40px;font-size:12px;color:var(--g);border-top:1.5px solid var(--k)}}
</style></head><body>
<header><div style="display:flex;justify-content:space-between;font-size:13px;color:#666;border-top:6px solid #111;padding-top:10px"><span>부부공 분석표, 교통과 개발</span><span>2026년 12월 10일</span></div>
<h1>양산선 개통과<br><span class="hl">1호선 북부 생활권</span></h1>
<p class="lead">카드뉴스에서 다 못 한 이야기예요. 구서·두실·남산·범어사·노포역이 가장 가까운 100세대 이상 단지 {len(cx)}곳, 그리고 부산에서 예전에 새 노선이 열렸을 때 집값이 실제로 어떻게 움직였는지까지 데이터로 봤어요.</p></header>
<main>
<div style="background:var(--y);border:3px solid var(--k);padding:16px 18px;margin:8px 0 4px">
<div style="font-weight:700;font-size:13px">한 줄 결론</div>
<div style="font-family:'Noto Serif KR',serif;font-weight:900;font-size:23px;line-height:1.4;margin-top:4px">양산선은 집값보다 <u>출퇴근 동선</u>을 바꾸는 뉴스예요.</div>
<div style="font-size:14px;margin-top:6px">직접 효과는 역 6개가 있는 양산 쪽이 커요. 부산의 지난 두 노선은 개통 뒤 3년 동안 역 주변 단지가 같은 구 평균보다 <b>덜 올랐어요</b>. 진짜 신호는 개통 후 거래량(지금 월 {d['vol_cur']:.0f}건 안팎)이에요.</div></div>

<div class="k3"><div>2022년 고점 대비<b>{dd['1호선 북부']:+.0f}%</b>같은 단지 기준</div>
<div>전세가율<b>{jr['north']:.0f}%</b>부산 {jr['bs']:.0f}% · 금정구 {jr['gj']:.0f}%</div>
<div>금정구 입주<b>{int(sup.sup_cur):,}세대</b>올해 · 내년 {int(sup.sup_next):,}세대</div></div>
<ol class="toc"><li>양산선 기본 정보</li><li>양산 쪽은 어떤가</li><li>과거 사례: 새 노선, 집값을 올렸을까?</li><li>10년 흐름</li><li>역별 요약</li><li>전세와 공급</li><li>부산 중위값과 비교</li><li>단지별 시세표</li><li>앞으로 지켜볼 것</li><li>방법과 한계</li></ol>

<h2><span class="n">1</span>양산선 기본 정보</h2>
<div class="facts"><div>구간<b>노포 ~ 북정</b>11.4km · 7개 역 · 25분</div><div>개통<b>12/31 첫차</b>12/30 개통식 · 노포 05:15</div>
<div>배차<b>7분 30초</b>출퇴근 · 평시 13분 30초</div><div>환승<b>1·2호선</b>노포(1호선) · 양산중앙(2호선)</div></div>
<p class="lead">부산 쪽 역은 <b>노포역 하나</b>예요. 시간이 가장 많이 줄어드는 건 사송·양산시청 등 양산 쪽 주민이고, 1호선 북부 단지는 양산선 역과 바로 붙어 있지 않아요.</p>

<h2><span class="n">2</span>양산 쪽은 어떤가</h2>
<p class="lead">양산선 역 7개 중 6개가 양산에 있어요. 출퇴근 시간이 실제로 줄어드는 곳도 사송·양산시청·물금 쪽이에요.</p>
<div class="facts"><div>물금 대표 단지 84㎡<b>4.83억 → 5.64억</b>같은 층, 2026년 2월 → 8월</div>
<div>양산 매매가 변동<b>-3.31% → -1.36%</b>2024년 → 2025년 1~11월</div>
<div>2026년 양산 입주<b>308세대</b>1990년 이후 최저, 2027년 계획 없음</div>
<div>미분양(2025년 10월)<b>200세대</b>비공개 포함 354세대</div></div>
<div class="so">양산은 <b>입주가 거의 없는 해</b>에 양산선이 열려요. 새 아파트 공급이 끊긴 상태라 기존 단지와 분양 단지에 관심이 몰리기 쉬운 조건이에요. 다만 물금 상승 사례는 한 단지·한 층의 거래라, 양산 전체가 올랐다고 보기는 일러요(2025년 양산 지역 평균은 아직 마이너스).</div>
<p class="lead">부산과 비교하면, 물금 대표 단지 84㎡(5.64억)는 부산 전체 84㎡ 중위값({eok(d['bs_med84'])})과 1호선 북부 중위값({eok(d['nb_med84'])})보다 높아요. 노포역 바로 옆 단지들(84㎡ 2억대)과 비교하면 두 배가 넘어요. 양산에서 부산으로 출퇴근하던 사람에게는 <b>노포역 환승으로 1호선 북부와 양산의 거리가 가까워지는</b> 변화예요.</p>
<p class="lead">다음 교통 이슈도 있어요. 울산 KTX역에서 양산 웅상을 거쳐 노포역까지 가는 <b>울산~양산~부산 광역철도</b>(47.6km, 11개 역)가 예비타당성조사를 통과했고 2031년 개통이 목표예요. 노포역이 양쪽 노선의 환승 거점이 되는 그림이에요.</p>
<p class="sm">출처: 국토교통부 실거래가 공개시스템(2026년 8월 보도 인용), 한국부동산원 매매가격지수(양산신문 2025년 12월 보도), 양산시 주택건설사업계획(국제신문 2025년 12월 보도), 아시아투데이 2026년 8월 보도.</p>

<h2><span class="n">3</span>과거 사례: 새 노선, 집값을 올렸을까?</h2>
<p class="lead">부산에서 최근 열린 두 노선을 같은 방법으로 봤어요. 같은 단지의 <b>개통 전 1년</b>과 비교한 ㎡당 실거래 중위가 변화를, 새 역 800m 안 단지와 같은 구의 나머지 단지로 나눠 비교했어요.</p>
<div class="tw"><table><tr><th>노선</th><th>기간</th><th>새 역 800m 안</th><th>같은 구 나머지</th><th>차이</th></tr>{case_rows}</table></div>
<div class="so">다대선은 개통 첫해부터 역 주변이 구 평균보다 {c1[0]["t"]-c1[0]["c"]:+.1f}%p, 3년 차엔 {c1[2]["t"]-c1[2]["c"]:+.1f}%p. 동해선은 첫해 {c2[0]["t"]-c2[0]["c"]:+.1f}%p로 비슷했다가 3년 차 {c2[2]["t"]-c2[2]["c"]:+.1f}%p. <b>개통 자체가 역 주변 집값을 끌어올린 흔적은 보이지 않아요.</b> "개통 = 상승"보다 "개통 후에도 거래가 붙는가"를 봐야 하는 이유예요.</div>
<p class="sm">한계: 실거래 자료가 2015년 12월부터라 착공·확정 뉴스 때 미리 오른 부분(선반영)은 측정하지 못했어요. 새 역 주변에 오래된 단지가 많았고, 2018~2019년 부산 하락기가 외곽에 더 크게 온 영향도 섞여 있어요.</p>

<h2><span class="n">4</span>10년 흐름: 덜 오르고, 늦게 꺾였다</h2>
<p class="lead">같은 단지끼리 비교한 가격지수예요(2019년 1분기 = 100).</p>
{line_chart(idx)}
<div class="tw" style="margin-top:10px"><table><tr><th>구분</th><th>고점</th><th>지금</th><th>고점 대비</th></tr>{trend_rows}</table></div>
<div class="so">2021년 부산 급등기에 1호선 북부는 <b>덜 올랐고</b>(고점 {peak['1호선 북부']:.0f}, 부산 {peak['부산 그 외']:.0f}), 꺾인 것도 2022년으로 늦었어요. 지금은 2019년 초와 {'비슷하거나 조금 낮은' if now['1호선 북부'] < 100 else '비슷하거나 조금 높은'} 수준이에요. 크게 오르지 않은 만큼 크게 빠지지도 않은 동네예요.</div>
<p class="sm">지금 = {nq[:4]}년 {nq[-1]}분기(신고된 거래까지). 거래가 적은 분기는 출렁임이 커요.</p>

<h2><span class="n">5</span>역별 요약 <span class="sm">2025.12~2026.11</span></h2>
<div class="tw"><table><tr><th>역</th><th>단지</th><th>평균 연식</th><th>거래</th><th>84㎡ 중위가</th><th>㎡당가 변동</th><th>전세가율</th></tr>{st_rows}</table></div>
<div class="so">같은 생활권 안에서도 <b>구서역권(신축·대단지)</b>과 남산·노포역권(오래된 소단지)이 완전히 다른 시장이에요. 84㎡ 기준 2배 넘게 차이 나요.</div>
<p class="sm">㎡당가 변동: 같은 단지의 전년 대비(양쪽 5건 이상), 거래량 가중. 전세가율: 같은 단지 84㎡ 전세 중위 ÷ 매매 중위.</p>

<h2><span class="n">6</span>전세와 공급: 바닥을 받치는 힘</h2>
<div class="so">전세가율 <b>{jr['north']:.0f}%</b>는 부산 평균({jr['bs']:.0f}%)보다 높아요. 실거주 수요가 탄탄한 편이라는 신호지만, 매매가와 전세가 차이가 작아 <b>전세 끼고 사기(갭)</b>에는 위험 신호가 될 수 있어요.</div>
<p class="lead">금정구 새 아파트 입주는 작년 {int(sup.sup_prev):,}세대 → 올해 {int(sup.sup_cur):,}세대 → 내년 {int(sup.sup_next):,}세대. 인구로 계산한 적정 수요(연 {int(sup.dem_cur):,}세대 안팎)보다 적어서 <b>전세 시장에 큰 부담은 없는 편</b>이에요.</p>

<h2><span class="n">7</span>부산 중위값과 비교</h2>
<div class="tw"><table><tr><th>항목</th><th>1호선 북부</th><th>부산 전체</th></tr>
<tr><td>84㎡ 실거래 중위값</td><td><b>{eok(d['nb_med84'])}</b></td><td>{eok(d['bs_med84'])}<small>금정구 {eok(d['gj_med84'])}</small></td></tr>
<tr><td>㎡당 실거래 중위값</td><td><b>{d['nb_ppsm']:,.0f}만원</b></td><td>{d['bs_ppsm']:,.0f}만원</td></tr>
<tr><td>단지 연식 중위값</td><td><b>{d['nb_age']:.0f}년</b></td><td>{d['bs_age']:.0f}년</td></tr>
<tr><td>전세가율(같은 단지 기준)</td><td><b>{jr['north']:.0f}%</b></td><td>{jr['bs']:.0f}%</td></tr></table></div>
<div class="so">평균으로 보면 1호선 북부는 <b>부산 중위값과 비슷한</b> 동네예요(84㎡ {eok(d['nb_med84'])} vs {eok(d['bs_med84'])}). 다르다면 전세가율이 {jr['north'] - jr['bs']:.0f}%p 높다는 점이에요. 다만 이 평균은 구서역권 대단지가 끌어올린 값이라, 남산·노포역권만 보면 부산 중위값의 절반 수준이에요(4장 표).</div>

<h2><span class="n">8</span>단지별 시세표</h2>
<div class="tw"><table><tr><th>단지</th><th>준공</th><th>세대</th><th>가까운 역</th><th>거래</th><th>84㎡ 중위</th><th>㎡당 변동</th><th>전세가율</th></tr>{cx_rows}</table></div>
<p class="sm">역 거리는 직선거리. 거래가 적은 단지는 변동률·전세가율을 비웠어요.</p>

<h2><span class="n">9</span>앞으로 지켜볼 것</h2>
<div class="tw"><table><tr><th>지표</th><th>지금</th><th>이렇게 되면 신호</th></tr>
<tr><td><b>1호선 북부 월 거래량</b></td><td>월 {d['vol_cur']:.0f}건<small>1년 전 {d['vol_prev']:.0f}건</small></td><td>70건 이상이 3개월 이어지면<br>수요가 붙는 신호</td></tr>
<tr><td><b>같은 단지 ㎡당가</b></td><td>{pct(gs.loc['구서', 'chg'])}<small>구서역권</small></td><td>남산·노포역권이<br>구서역권을 따라 오르는지</td></tr>
<tr><td><b>노포역 이용객</b></td><td>개통 전</td><td>환승 수요가 늘면<br>노포 주변 생활 편의에 영향</td></tr>
<tr><td><b>전세가율</b></td><td>{jr['north']:.0f}%</td><td>80% 넘으면 갭 위험,<br>내려가면 매매가 강해지는 신호</td></tr>
<tr><td><b>양산 물금·사송 거래</b></td><td>물금 84㎡ 5억 중반</td><td>개통 뒤에도 5억대가 이어지는지,<br>사송 쪽이 따라오는지</td></tr>
<tr><td><b>금정구 입주</b></td><td>내년 {int(sup.sup_next):,}세대</td><td>입주가 몰리는 달엔<br>전세가가 약해질 수 있어요</td></tr></table></div>
<div class="box">개통 6개월 뒤(<b>2027년 6월</b>) 이 표를 다시 업데이트해서 결과를 같이 확인할게요.</div>

<h2><span class="n">10</span>방법과 한계</h2>
<p class="sm">· 자료: 국토교통부 아파트 매매·전월세 실거래(해제 거래 제외, 2015.12~2026.11 신고분), 부산시·양산시·부산교통공사 발표, 양산 관련 언론 보도(2장 출처 참고).<br>
· "가까운 역"은 단지에서 직선거리로 가장 가까운 도시철도역이에요. 실제 걷는 거리·경사는 다를 수 있어요.<br>
· 가격지수는 같은 단지의 가격을 그 단지 평균과 비교해 단지 구성 차이를 줄였지만, 층·향·면적 차이는 남아 있어요.<br>
· 과거 사례 비교는 인과관계를 증명하지 않아요. 같은 시기 금리·지역 경기·재건축 같은 다른 요인이 함께 작용했어요.</p>
</main>
<footer>부산부동산공부방(부부공)이 공개 데이터로 만든 공부 자료이며 투자 권유가 아닙니다. 매수·매도 판단은 직접 확인한 정보로 하세요.</footer>
</body></html>'''


if __name__ == '__main__':
    d = build()
    open(sys.argv[1], 'w', encoding='utf-8').write(page(d))
    print(d['st'].round(1).to_string())
    for n, ym, res in d['cases']:
        print(n, [(round(x['t'], 1), round(x['c'], 1)) for x in res])
