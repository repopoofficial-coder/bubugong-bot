"""런칭 고정 게시물 3종 생성: 1080x1350 PNG 캐러셀 + 캡션.
python make_launch.py  →  out/<post>/<nn>.png, out/<post>/caption.txt
"""
import json, os, subprocess, html

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
D = '/home/claude/busan/'
BRAND = '부산부동산공부방'
SHORT = '부부공'
ASOF = '2026.11 실거래 기준'

NAVY, ORANGE, INK, MUTED, BG, LINE, BLUE = '#1E3A6E', '#F26B1D', '#111827', '#6B7280', '#F6F7FB', '#E5E7EB', '#3B6FB6'

gu = {r['gu']: r for r in json.load(open(D + 'out/gu_summary.json'))['rows']}
GUS = [g for g in gu if g != '부산 전체']

CSS = f'''
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1080px; height: 1350px; }}
body {{ font-family: 'Pretendard', 'Noto Sans CJK KR', sans-serif; color: {INK}; background: #fff; position: relative; overflow: hidden; letter-spacing: -0.02em; }}
.pad {{ position: absolute; inset: 0; padding: 96px 88px 120px; display: flex; flex-direction: column; }}
.tag {{ font-size: 28px; font-weight: 700; color: {ORANGE}; letter-spacing: .04em; }}
.h1 {{ font-size: 92px; font-weight: 800; line-height: 1.12; color: {NAVY}; margin-top: 28px; }}
.h2 {{ font-size: 60px; font-weight: 800; line-height: 1.2; color: {NAVY}; margin-top: 20px; }}
.sub {{ font-size: 34px; color: #374151; line-height: 1.5; margin-top: 28px; }}
.big {{ font-size: 220px; font-weight: 800; color: {ORANGE}; line-height: 1; letter-spacing: -0.04em; }}
.foot {{ position: absolute; left: 88px; right: 88px; bottom: 56px; display: flex; justify-content: space-between; font-size: 24px; color: {MUTED}; border-top: 2px solid {LINE}; padding-top: 22px; }}
.foot b {{ color: {NAVY}; }}
.bar {{ position: absolute; left: 0; top: 0; width: 100%; height: 18px; background: {NAVY}; }}
.bar i {{ display: block; width: 180px; height: 18px; background: {ORANGE}; }}
.dark {{ background: {NAVY}; color: #fff; }}
.dark .h1, .dark .h2 {{ color: #fff; }} .dark .sub {{ color: #C9D3E3; }} .dark .foot {{ color: #A9B7D0; border-color: rgba(255,255,255,.18); }} .dark .foot b {{ color: #fff; }}
.list {{ margin-top: 48px; display: flex; flex-direction: column; gap: 26px; }}
.item {{ background: {BG}; border-radius: 28px; padding: 34px 40px; display: flex; gap: 30px; align-items: flex-start; }}
.num {{ font-size: 40px; font-weight: 800; color: {ORANGE}; min-width: 76px; white-space: nowrap; }}
.it {{ font-size: 40px; font-weight: 700; color: {NAVY}; }} .id {{ font-size: 29px; color: #4B5563; margin-top: 8px; line-height: 1.45; }}
.stats {{ margin-top: 56px; display: flex; flex-direction: column; gap: 30px; }}
.stat {{ border-left: 10px solid {ORANGE}; padding: 10px 0 10px 36px; }}
.stat .l {{ font-size: 32px; color: {MUTED}; }} .stat .v {{ font-size: 110px; font-weight: 800; color: {NAVY}; line-height: 1.05; }}
.note {{ font-size: 24px; color: {MUTED}; line-height: 1.5; margin-top: auto; }}
.rank {{ margin-top: 50px; display: flex; flex-direction: column; gap: 22px; }}
.row {{ display: flex; align-items: baseline; justify-content: space-between; border-bottom: 2px solid {LINE}; padding-bottom: 22px; }}
.row .n {{ font-size: 54px; font-weight: 800; color: {NAVY}; }} .row .n small {{ font-size: 30px; color: {MUTED}; font-weight: 500; margin-left: 14px; }}
.row .p {{ font-size: 64px; font-weight: 800; }}
.up {{ color: #D9480F; }} .dn {{ color: #1C64B5; }}
.cta {{ margin-top: auto; background: {ORANGE}; color: #fff; border-radius: 30px; padding: 40px 44px; font-size: 40px; font-weight: 800; line-height: 1.35; }}
.cta small {{ display: block; font-size: 28px; font-weight: 500; margin-top: 10px; opacity: .92; }}
.chip {{ display: inline-block; background: {BG}; color: {NAVY}; border-radius: 999px; padding: 12px 26px; font-size: 28px; font-weight: 700; margin: 0 12px 12px 0; }}
'''


def page(body, cls='', n=None, total=None):
    pg = f'<span>{n}/{total}</span>' if n else ''
    return f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head>
<body class="{cls}"><div class="bar"><i></i></div><div class="pad">{body}</div>
<div class="foot"><span><b>{SHORT}</b> · {BRAND}</span>{pg}</div></body></html>'''


def hbars(items, key, fmt, width=904, row=52, ref=None, color_fn=None, label_w=150, val_w=150):
    """Horizontal bar chart as SVG. items: list of (label, value)."""
    vals = [v for _, v in items]
    lo, hi = min(0, min(vals)), max(0, max(vals), ref or 0)
    span = (hi - lo) or 1
    plot = width - label_w - val_w
    x = lambda v: label_w + (v - lo) / span * plot
    h = len(items) * row + 10
    out = [f'<svg width="{width}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="Noto Sans CJK KR, sans-serif">']
    out.append(f'<line x1="{x(0)}" x2="{x(0)}" y1="0" y2="{h}" stroke="#9CA3AF" stroke-width="2"/>')
    if ref is not None:
        out.append(f'<line x1="{x(ref)}" x2="{x(ref)}" y1="0" y2="{h}" stroke="{ORANGE}" stroke-width="3" stroke-dasharray="8 6"/>')
    for i, (lab, v) in enumerate(items):
        y = i * row + 8
        c = color_fn(lab, v) if color_fn else NAVY
        x0, x1 = sorted([x(0), x(v)])
        out.append(f'<text x="{label_w - 16}" y="{y + row / 2 + 4}" text-anchor="end" font-size="28" fill="{INK}" font-weight="600" dominant-baseline="middle">{html.escape(lab)}</text>')
        out.append(f'<rect x="{x0}" y="{y + 8}" width="{max(x1 - x0, 3)}" height="{row - 18}" rx="6" fill="{c}"/>')
        tx, anchor = (x(v) + 12, 'start') if v >= 0 else (x(v) - 12, 'end')
        if v < 0 and x(v) - 12 < label_w + 70:
            tx, anchor = x(0) + 12, 'start'
        out.append(f'<text x="{tx}" y="{y + row / 2 + 4}" text-anchor="{anchor}" font-size="27" fill="{c}" font-weight="700" dominant-baseline="middle">{fmt(v)}</text>')
    out.append('</svg>')
    return ''.join(out)


pct = lambda v: f'{v:+.1f}%'


def render(post, slides, skip=False):
    d = os.path.join(OUT, post)
    os.makedirs(d, exist_ok=True)
    for i, (body, cls) in enumerate(slides, 1):
        hp = os.path.join(d, f'{i:02d}.html')
        open(hp, 'w', encoding='utf-8').write(page(body, cls, i, len(slides)))
        subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                        '--force-device-scale-factor=1', '--window-size=1080,1350', f'--screenshot={d}/{i:02d}.png', 'file://' + hp],
                       check=True, capture_output=True)
        os.remove(hp)


