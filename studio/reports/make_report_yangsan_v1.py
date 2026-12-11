"""양산선 개통 분석표 — 1호선 북부(구서·두실·남산·범어사·노포) 생활권 단지·시세표.
python make_report_yangsan.py OUT.html
점수 원칙: 낮은 점수 단지는 이름과 점수를 함께 공개하지 않는다 → 표에는 사실 데이터만, 점수는 C 이상만 이름 공개.
"""
import sys, html
import pandas as pd

D = '/home/claude/busan'
NORTH = ['구서', '두실', '남산', '범어사', '노포']
CUR, PREV = (202512, 202611), (202412, 202511)


def eok(v):
    if pd.isna(v):
        return '–'
    v = float(v)
    return f'{v/10000:.2f}억' if v >= 10000 else f'{v:,.0f}만'


def build():
    f = pd.read_pickle(f'{D}/data/cx_features.pkl')
    s = pd.read_pickle(f'{D}/data/sale.pkl')
    s = s[~s.is_cancel.astype(bool)].copy()
    s['ym'] = s.ym.astype(int)
    sc = pd.read_csv(f'{D}/scoring/scores_2026-11.csv')
    cx = f[f.stn_name.isin(NORTH) & (f.n_all >= 100)][['key', 'name', 'emd', 'built', 'n_all', 'stn_name', 'stn_m']].copy()
    m = s[s.key.isin(cx.key)]
    cur = m[m.ym.between(*CUR)]
    prev = m[m.ym.between(*PREV)]
    is84 = lambda d: d[(d.area >= 80) & (d.area <= 86)]
    a = cur.groupby('key').agg(n=('price', 'size'), ppsm=('ppsm', 'median'), mx=('price', 'max'))
    a['med84'] = is84(cur).groupby('key').price.median()
    a['n84'] = is84(cur).groupby('key').size()
    b = prev.groupby('key').agg(n_prev=('price', 'size'), ppsm_prev=('ppsm', 'median'))
    cx = cx.merge(a, left_on='key', right_index=True, how='left').merge(b, left_on='key', right_index=True, how='left')
    cx = cx.merge(sc[['key', '총점', '등급']], on='key', how='left')
    ok = (cx.n.fillna(0) >= 5) & (cx.n_prev.fillna(0) >= 5)
    cx['chg'] = ((cx.ppsm / cx.ppsm_prev - 1) * 100).where(ok)
    cx['age'] = 2026 - cx.built
    # 역별 요약 (같은 단지끼리 비교한 ㎡당가 변동의 거래량 가중 평균)
    rows = []
    for st in NORTH:
        g = cx[cx.stn_name == st]
        if g.empty:
            continue
        w = g.dropna(subset=['chg'])
        chg = (w.chg * w.n).sum() / w.n.sum() if len(w) else None
        dd = is84(cur[cur.key.isin(g.key)])
        rows.append(dict(st=st, cnt=len(g), units=int(g.n_all.sum()), age=g.age.mean(), n=int(g.n.fillna(0).sum()),
                         med84=dd.price.median() if len(dd) else None, n84=len(dd), chg=chg))
    # 부산 전체 등급 분포
    dist = sc.등급.value_counts().reindex(['A', 'B', 'C', 'D', 'E']).fillna(0).astype(int)
    return cx, pd.DataFrame(rows), dist, cx.등급.value_counts().reindex(['A', 'B', 'C', 'D', 'E']).fillna(0).astype(int)


def page(cx, st, dist, local):
    e = html.escape
    top = cx[cx.등급.isin(['A', 'B', 'C'])].sort_values('총점', ascending=False).head(5)
    st_rows = ''.join(
        f'<tr><td><b>{r.st}</b></td><td>{r.cnt}곳 · {r.units:,}세대</td><td>{r.age:.0f}년</td><td>{r.n}건</td>'
        f'<td><b>{eok(r.med84)}</b><small> ({r.n84}건)</small></td>'
        f'<td class="{ "up" if (r.chg or 0) > 0 else "dn"}">{"–" if r.chg is None or pd.isna(r.chg) else f"{r.chg:+.1f}%"}</td></tr>'
        for r in st.itertuples())
    cx_rows = ''.join(
        f'<tr><td><b>{e(r.name)}</b><small>{e(r.emd)}</small></td><td>{int(r.built)}</td><td>{int(r.n_all):,}</td>'
        f'<td>{r.stn_name}<small>직선 {r.stn_m:,.0f}m</small></td><td>{int(r.n) if pd.notna(r.n) else 0}</td>'
        f'<td>{eok(r.med84)}</td><td>{"–" if pd.isna(r.chg) else f"{r.chg:+.1f}%"}</td></tr>'
        for r in cx.sort_values(['stn_name', 'n_all'], ascending=[True, False]).itertuples())
    top_rows = ''.join(f'<li><b>{e(r.name)}</b> <span class="g">{r.등급} · {r.총점:.0f}점</span><small>{r.stn_name}역 · {int(r.built)}년 · {int(r.n_all)}세대</small></li>'
                       for r in top.itertuples())
    dist_txt = ' · '.join(f'{k} {v:,}' for k, v in dist.items())
    c_up = (dist['A'] + dist['B'] + dist['C']) / dist.sum() * 100
    local_txt = ' · '.join(f'{k} {v}' for k, v in local.items() if v)
    return f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>부부공 분석표 · 양산선 개통과 1호선 북부</title>
<link href="https://fonts.googleapis.com/css2?family=Black+Han+Sans&family=Noto+Sans+KR:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>
:root{{--y:#FFE14D;--k:#111;--p:#FAFAF6;--g:#666}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--p);color:var(--k);font-family:'Noto Sans KR',sans-serif;line-height:1.6;letter-spacing:-.01em}}
header{{border-top:10px solid var(--k);padding:28px 20px 8px;max-width:760px;margin:auto}}
.chip{{display:inline-block;background:var(--k);color:var(--y);font-weight:700;font-size:13px;padding:4px 10px}}
h1{{font-family:'Black Han Sans';font-weight:400;font-size:36px;line-height:1.2;margin:14px 0 6px}}
h2{{font-family:'Black Han Sans';font-weight:400;font-size:24px;margin:34px 0 10px}}
.hl{{background:linear-gradient(transparent 58%,var(--y) 58%)}}
main{{max-width:760px;margin:auto;padding:0 20px 40px}}
.lead{{color:#333;font-size:15px}}
.box{{background:#fff;border:2.5px solid var(--k);padding:14px 16px;font-size:14px;margin:14px 0}}
.box b{{background:linear-gradient(transparent 55%,var(--y) 55%)}}
.facts{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0}}
.facts div{{background:#fff;border:2px solid var(--k);padding:10px 12px;font-size:13px}}.facts b{{display:block;font-size:18px}}
.tw{{overflow-x:auto;border-top:3px solid var(--k)}}
table{{border-collapse:collapse;width:100%;font-size:13px;white-space:nowrap}}
th{{text-align:left;color:var(--g);font-weight:700;padding:8px 6px;border-bottom:1.5px solid #BDBDB5}}
td{{padding:9px 6px;border-bottom:1px solid #DDD;vertical-align:top}}td small{{display:block;color:var(--g);font-size:11px}}
.up{{color:#C62828;font-weight:700}}.dn{{color:#1565C0;font-weight:700}}
ol{{padding-left:20px}}li{{margin:8px 0}}li small{{display:block;color:var(--g)}}.g{{background:var(--k);color:var(--y);font-size:12px;padding:1px 7px;margin-left:4px}}
footer{{max-width:760px;margin:auto;padding:16px 20px 40px;font-size:12px;color:var(--g);border-top:1.5px solid var(--k)}}
</style></head><body>
<header><span class="chip">부부공 분석표 · 교통·개발</span>
<h1>양산선 개통과<br><span class="hl">1호선 북부 생활권</span></h1>
<p class="lead">카드뉴스에서 다 못 보여 드린 숫자예요. 구서·두실·남산·범어사·노포역이 가장 가까운 100세대 이상 단지 {len(cx)}곳을 모았어요.</p></header>
<main>
<div style="background:var(--y);border:3px solid var(--k);padding:16px 18px;margin:8px 0 4px">
<div style="font-weight:900;font-size:13px">📌 한 줄 결론</div>
<div style="font-family:'Black Han Sans';font-size:22px;line-height:1.35;margin-top:4px">양산선은 집값보다 <u>출퇴근 동선</u>을 바꾸는 뉴스예요.</div>
<div style="font-size:14px;margin-top:6px">1호선 북부는 역마다 84㎡ 시세가 2배 넘게 차이(구서 {eok(st.loc[st.st=="구서","med84"].iloc[0])} · 노포 {eok(st.loc[st.st=="노포","med84"].iloc[0])}). 진짜 신호는 <b>개통 후 6개월 거래량</b>이에요.</div></div>
<h2>양산선 기본 정보</h2>
<div class="facts"><div>구간<b>노포 ~ 북정</b>11.4km · 7개 역 · 25분</div><div>개통<b>12/31 첫차</b>12/30 개통식 · 노포 05:15</div>
<div>배차<b>7분 30초</b>출퇴근 · 평시 13분 30초</div><div>환승<b>1·2호선</b>노포(1호선) · 양산중앙(2호선)</div></div>
<div class="box">이 단지들은 양산선 역과 바로 붙어 있지 않아요. 변화는 <b>노포역이 환승역이 되는 것</b>과 <b>양산 방면 이동이 편해지는 것</b> 정도라, 가격 영향은 지켜봐야 해요.</div>

<h2>역별 요약 <small style="font-family:Noto Sans KR;font-size:13px;color:#666">2025.12~2026.11</small></h2>
<div class="tw"><table><tr><th>역</th><th>단지</th><th>평균 연식</th><th>거래</th><th>84㎡ 중위가</th><th>㎡당가 변동</th></tr>{st_rows}</table></div>
<p style="font-size:12px;color:#666">㎡당가 변동: 같은 단지의 전년(2024.12~2025.11) 대비 ㎡당 중위가 변동, 양쪽 모두 5건 이상인 단지만 거래량으로 가중.</p>

<h2>단지별 시세표</h2>
<div class="tw"><table><tr><th>단지</th><th>준공</th><th>세대</th><th>가까운 역</th><th>거래</th><th>84㎡ 중위</th><th>㎡당 변동</th></tr>{cx_rows}</table></div>
<p style="font-size:12px;color:#666">역 거리는 직선거리라 실제 걷는 거리는 더 길어요. 거래가 적은 단지(5건 미만)는 변동률을 비웠어요.</p>

<h2>부부공 점수로 보면</h2>
<p class="lead">이 생활권 {len(cx)}곳의 등급: {local_txt}<br><small style="color:#666">부산 전체 등급 분포: {dist_txt} (절대평가라 C 이상이면 부산 상위 약 {c_up:.0f}%)</small></p>
<p style="font-size:14px"><b>C 이상 상위 단지</b></p><ol>{top_rows}</ol>
<div class="box">점수는 <b>가격 적정성·입지·상품성·흐름·수급·타이밍</b> 6개 항목, 14개 지표로 매긴 100점 만점 절대평가예요. 관심 단지 점수는 프로필 링크에서 검색할 수 있어요.</div>
</main>
<footer>출처: 국토교통부 아파트 실거래가(해제 거래 제외), 부산시·양산시·부산교통공사 발표. 기준: 2026년 11월 신고분까지.<br>
부산부동산공부방(부부공)이 공개 데이터로 만든 공부 자료이며 투자 권유가 아닙니다.</footer>
</body></html>'''


if __name__ == '__main__':
    cx, st, dist, local = build()
    open(sys.argv[1], 'w', encoding='utf-8').write(page(cx, st, dist, local))
    print(st.to_string())
