"""분석표 웹페이지 공통 틀 (A안 지면). 규칙: 단지 등급·점수 없음, 비교는 중위값·지역 평균."""
import os

CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report_base.css'), encoding='utf-8').read()
FONTS = 'https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@700;900&family=Noto+Sans+KR:wght@400;500;700;900&display=swap'


def eok(v):
    if v is None or v != v:
        return '–'
    v = float(v)
    return f'{v/10000:.2f}억' if v >= 10000 else f'{v:,.0f}만'


def page(title, series, date, h1, lead, conclusion, conclusion_sub, k3, sections, sources):
    toc = ''.join(f'<li>{t}</li>' for t, _ in sections)
    body = ''.join(f'<h2><span class="n">{i}</span>{t}</h2>{h}' for i, (t, h) in enumerate(sections, 1))
    k3h = ''.join(f'<div>{a}<b>{b}</b>{c}</div>' for a, b, c in k3)
    return f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>부부공 분석표 · {title}</title><link href="{FONTS}" rel="stylesheet"><style>{CSS}</style></head><body>
<header><div style="display:flex;justify-content:space-between;font-size:13px;color:#666;border-top:6px solid #111;padding-top:10px"><span>부부공 분석표, {series}</span><span>{date}</span></div>
<h1>{h1}</h1><p class="lead">{lead}</p></header>
<main>
<div style="background:var(--y);border:3px solid var(--k);padding:16px 18px;margin:8px 0 4px">
<div style="font-weight:700;font-size:13px">한 줄 결론</div>
<div style="font-family:'Noto Serif KR',serif;font-weight:900;font-size:23px;line-height:1.4;margin-top:4px">{conclusion}</div>
<div style="font-size:14px;margin-top:6px">{conclusion_sub}</div></div>
<div class="k3">{k3h}</div><ol class="toc">{toc}</ol>
{body}
<h2><span class="n">{len(sections) + 1}</span>출처와 한계</h2><p class="sm">{sources}</p>
</main>
<footer>부산부동산공부방(부부공)이 공개 데이터로 만든 공부 자료이며 투자 권유가 아닙니다. 청약·매수 판단은 모집공고문과 직접 확인한 정보로 하세요.</footer>
</body></html>'''


def table(head, rows):
    return ('<div class="tw"><table><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>' +
            ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</table></div>')


def lines(idx, cols, lo=None, hi=None, base_label=''):
    """idx: DataFrame(index=분기 'YYYYQn', columns=계열). cols: {계열: 색}. 첫 계열을 굵게."""
    q = list(idx.index)
    W, H, L, R, T, B = 700, 320, 44, 12, 16, 32
    v = idx[list(cols)].stack()
    lo = lo if lo is not None else float(v.min()) * 0.95
    hi = hi if hi is not None else float(v.max()) * 1.05
    X = lambda i: L + (W - L - R) * i / (len(q) - 1)
    Y = lambda x: T + (H - T - B) * (1 - (x - lo) / (hi - lo))
    out = [f'<svg viewBox="0 0 {W} {H}" style="width:100%;height:auto;display:block;background:#fff;border:2px solid #111">']
    raw = (hi - lo) / 6
    step = next(x for x in [1, 2, 5, 10, 20, 25, 50, 100, 200, 500, 1000] if x >= raw)
    for g in range(int(lo // step * step + step), int(hi), step):
        out.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(g):.0f}" y2="{Y(g):.0f}" stroke="#E4E4DC"/><text x="{L-6}" y="{Y(g)+4:.0f}" font-size="12" text-anchor="end" fill="#888">{g}</text>')
    for i, lab in enumerate(q):
        if lab.endswith('Q1') and int(lab[:4]) % 2 == 0:
            out.append(f'<text x="{X(i):.0f}" y="{H-10}" font-size="12" text-anchor="middle" fill="#888">{lab[:4]}</text>')
    labels = []
    for n, (g, c) in enumerate(cols.items()):
        pts = [(X(i), Y(x)) for i, x in enumerate(idx[g]) if x == x]
        out.append(f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="{c}" stroke-width="{3.4 if n == 0 else 2.2}" stroke-linejoin="round"/>')
        labels.append((pts[-1][1], g, c, idx[g].dropna().iloc[-1]))
    labels.sort()
    last = -99
    for y, g, c, val in labels:
        y = max(y, last + 16)
        last = y
        out.append(f'<text x="{W-R-4}" y="{y-6:.0f}" font-size="13" font-weight="700" text-anchor="end" fill="{c}">{g} {val:.0f}</text>')
    out.append('</svg>')
    return ''.join(out)
