"""부부공 카드뉴스 템플릿 (DESIGN.md 확정안).
- 표지: make_pinned_v2.cover (현재 표지 그대로, paper=True면 흰 표지)
- 본문: B안 '정돈' — 블랙한산스 제목, 한 장 한 생각, 노랑 형광펜은 한 장에 한 번, 눈썹 라벨·가운뎃점 나열·화살표·이모지 없음
"""
import os
import subprocess

import make_pinned_v2 as m

Y, INK, MUTE, LINE = m.Y, m.INK, '#6B6B66', '#DEDED8'
LOCK = m.LOCKUP.replace('fill="#FFFFFF"/></svg>\n    <div class="bhs"', f'fill="{Y}"/></svg>\n    <div class="bhs"', 1)

CSS = m.CSS + f'''
.bw {{ position:absolute; left:88px; right:88px; top:110px; }}
.bh {{ font-family:'BHS'; font-weight:400; font-size:80px; line-height:1.2; letter-spacing:-0.01em; }}
.bd {{ font-size:36px; line-height:1.6; margin-top:40px; color:#222; }}
.bs {{ font-size:28px; color:{MUTE}; margin-top:18px; }}
.big {{ font-family:'BHS'; font-size:330px; line-height:.95; margin-top:30px; letter-spacing:-0.02em; }}
.big small {{ font-size:120px; }}
.bar {{ display:flex; align-items:center; gap:18px; margin:16px 0; font-size:32px; }}
.bar i {{ display:block; height:48px; background:{LINE}; }}
.bar.on i {{ background:{INK}; }}
.bar span {{ width:150px; }}
.rw {{ display:flex; justify-content:space-between; align-items:baseline; gap:30px; border-bottom:1.5px solid {LINE}; padding:26px 0; }}
.rw:first-child {{ border-top:3px solid {INK}; }}
.rw .rl {{ font-size:32px; color:#333; }} .rw .rr {{ font-family:'BHS'; font-size:46px; text-align:right; }}
.ft {{ position:absolute; left:88px; right:88px; bottom:60px; display:flex; justify-content:space-between; align-items:center;
  border-top:1.5px solid {INK}; padding-top:22px; font-size:24px; color:{MUTE}; }}
'''


def foot(n, total, note=''):
    return (f'<div class="ft"><div style="transform:scale(.8);transform-origin:left center">{LOCK}</div>'
            f'<div>{note}{n}/{total}</div></div>')


def page(body, n, total, note='', bg='paper'):
    return f'<body class="{bg}"><div class="bw">{body}</div>{foot(n, total, note)}</body>'


def h(text):
    return f'<h2 class="bh">{text}</h2>'


def big(num, unit=''):
    return f'<div class="big">{num}<small>{unit}</small></div>'


def bars(items, unit='억', on=0, scale=600):
    mx = max(v for _, v in items)
    return '<div style="margin-top:40px">' + ''.join(
        f'<div class="bar{" on" if i == on else ""}"><span>{n}</span><i style="width:{v / mx * scale:.0f}px"></i><b>{(f'{v:.2f}' if unit == '억' else f'{v:,.0f}')}{unit}</b></div>'
        for i, (n, v) in enumerate(items)) + '</div>'


def rows(items):
    return '<div style="margin-top:50px">' + ''.join(f'<div class="rw"><div class="rl">{a}</div><div class="rr">{b}</div></div>' for a, b in items) + '</div>'


def render(slides, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for i, body in enumerate(slides, 1):
        hp = os.path.join(out_dir, f'{i:02d}.html')
        open(hp, 'w', encoding='utf-8').write(f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{CSS}</style></head>{body}</html>')
        subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                        '--force-device-scale-factor=1', '--window-size=1080,1350', '--virtual-time-budget=3000',
                        f'--screenshot={out_dir}/{i:02d}.png', 'file://' + hp], check=True, capture_output=True)
        os.remove(hp)


def summary_cover(chip, kicker, title, nums, line, paper=False):
    """요약 표지: 지금 표지 디자인 + 핵심 숫자 3개 + 한 줄 결론 + 저장 안내."""
    from make_pinned_v2 import cover
    cells = ''.join(
        f'<div style="padding:22px 0 0;{"border-left:2px solid #111;padding-left:26px;" if i else ""}">'
        f'<div style="font-size:24px;font-weight:700;color:#4A4A42">{lab}</div>'
        f'<div class="bhs" style="font-size:58px;line-height:1.15;margin-top:8px">{val}</div>'
        f'<div style="font-size:22px;color:#4A4A42;margin-top:6px">{sub}</div></div>'
        for i, (lab, val, sub) in enumerate(nums))
    extra = (f'<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:26px;margin-top:44px;border-top:3px solid #111">{cells}</div>'
             f'<p style="margin-top:40px;font-size:34px;line-height:1.5;font-weight:700">{line}</p>')
    h = cover(chip, kicker, title, '', '저장해 두고 보세요 · 자세히는 →', extra=extra, paper=paper)
    return h.replace('<p style="margin-top:40px;font-size:36px;line-height:1.6;font-weight:500"></p>', '', 1).replace(
        'font-size:128px;line-height:1.12', 'font-size:112px;line-height:1.12', 1)


def hook_cover(chip, hook, sub='', paper=False):
    """후킹 표지(1장): 브랜드 노랑·Black Han Sans로 한 문장만 크게. 숫자는 2장(요약 표지)에서."""
    from make_pinned_v2 import cover
    mark = ('background:#FFE14D;color:#111' if paper else 'background:#111;color:#FFE14D')
    hook = hook.replace('<span class="hl">', f'<span style="{mark};padding:0 14px;box-decoration-break:clone">')
    h = cover(chip, '', hook, sub, '넘겨서 확인 →', paper=paper)
    h = h.replace('font-size:128px;line-height:1.12', 'font-size:136px;line-height:1.16;word-break:keep-all', 1)
    h = h.replace('top:290px">\n  <div style="font-size:34px;font-weight:700"></div>', 'top:250px">', 1)
    return h


def hook_plain(hook, note=''):
    """흰 바탕 후킹 표지(로고·칩 없음): 문장만 크게, 핵심 말은 노랑 상자. 아래 작은 근거 한 줄."""
    hook = hook.replace('<span class="hl">', '<span style="background:#FFE14D;padding:0 16px;box-decoration-break:clone">')
    return (f'<body style="margin:0;width:1080px;height:1350px;background:#FFFFFF;position:relative;overflow:hidden">'
            f'<div style="position:absolute;left:84px;right:84px;top:50%;transform:translateY(-55%)">'
            f'<h1 class="bhs" style="margin:0;font-size:150px;line-height:1.22;letter-spacing:-0.02em;color:#111;word-break:keep-all">{hook}</h1></div>'
            + (f'<div style="position:absolute;left:84px;right:84px;bottom:90px;font-size:30px;color:#555">{note}</div>' if note else '')
            + '</body>')
