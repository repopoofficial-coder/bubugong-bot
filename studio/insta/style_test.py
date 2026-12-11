"""디자인 방향 3종 비교: 같은 내용(체크리스트 표지 + 1~3번)을 A·B·C 스타일로."""
import os, subprocess
OUT = '/home/claude/busan/insta/style'
os.makedirs(OUT, exist_ok=True)
BASE = "* { box-sizing:border-box; margin:0; padding:0 } html,body{width:1080px;height:1350px;overflow:hidden}"

ITEMS = [('역까지 실제로 걸어서 몇 분', '지도 직선거리 말고 도보 경로로. 언덕·큰길 때문에 훨씬 멀 수 있어요.'),
         ('배정 학교', '배정 초등학교와 중학구를 확인. 가깝다고 배정되는 건 아니에요.'),
         ('출퇴근 시간', '직장까지 출근 시간대 대중교통·자동차 소요시간.')]

# ---------- A. 에디토리얼(경제지 지면 / 스터디 노트)
A_CSS = BASE + """
body{background:#F4F1EA;color:#1A1A1A;font-family:'Noto Sans CJK KR';}
.wrap{position:absolute;inset:70px 78px 70px}
.mast{display:flex;justify-content:space-between;border-top:6px solid #1A1A1A;border-bottom:1.5px solid #1A1A1A;padding:14px 0;font-size:24px;letter-spacing:.02em}
.mast b{font-weight:900}
.kicker{margin-top:70px;font-size:26px;color:#B3261E;font-weight:700}
h1{font-family:'Noto Serif CJK KR';font-weight:900;font-size:112px;line-height:1.16;letter-spacing:-.04em;margin-top:22px}
.dek{margin-top:40px;font-size:33px;line-height:1.6;color:#3A3A3A;width:820px}
.rule{border-top:1.5px solid #1A1A1A;margin-top:50px}
.foot{position:absolute;left:0;right:0;bottom:0;display:flex;justify-content:space-between;font-size:22px;color:#555;border-top:1.5px solid #1A1A1A;padding-top:14px}
.no{font-family:'Noto Serif CJK KR';font-weight:900;font-size:120px;line-height:1;color:#B3261E}
.it{display:grid;grid-template-columns:130px 1fr;gap:10px;padding:34px 0;border-bottom:1px solid #9A948A}
.it h3{font-family:'Noto Serif CJK KR';font-size:46px;font-weight:900;letter-spacing:-.03em;margin-top:6px}
.it p{font-size:29px;line-height:1.6;color:#3A3A3A;margin-top:12px}
h2{font-family:'Noto Serif CJK KR';font-weight:900;font-size:70px;letter-spacing:-.03em;margin-top:40px}
"""
A1 = f"""<div class="wrap"><div class="mast"><span><b>부부공</b> 부산부동산공부방</span><span>임장 노트 No.1</span></div>
<div class="kicker">임장 가기 전에 저장</div>
<h1>아파트 고를 때<br>체크리스트 10</h1>
<div class="dek">지도로 보는 것 다섯, 현장에서 보는 것 다섯. 부산이라 더 챙겨야 할 경사와 침수까지 넣었습니다.</div>
<div class="rule"></div>
<div class="foot"><span>부산부동산공부방 · 부부공</span><span>1 / 6</span></div></div>"""
A2 = f"""<div class="wrap"><div class="mast"><span><b>부부공</b> 임장 노트</span><span>지도로 먼저</span></div>
<h2>집 밖에서 확인할 것</h2>
<div style="margin-top:20px">{''.join(f'<div class="it"><div class="no">{i}</div><div><h3>{t}</h3><p>{s}</p></div></div>' for i,(t,s) in enumerate(ITEMS,1))}</div>
<div class="foot"><span>부산부동산공부방 · 부부공</span><span>2 / 6</span></div></div>"""

# ---------- B. 공부 노트(모눈종이 + 형광펜 + 빨간펜)
B_CSS = BASE + """
body{background:#FBFBF7;background-image:linear-gradient(#E3E8EF 1.5px,transparent 1.5px),linear-gradient(90deg,#E3E8EF 1.5px,transparent 1.5px);background-size:54px 54px;color:#1F2430;font-family:'Noto Sans CJK KR'}
.wrap{position:absolute;inset:86px 86px 80px}
.tab{display:inline-block;background:#1F2430;color:#fff;font-size:26px;font-weight:700;padding:10px 20px;transform:rotate(-2deg)}
h1{font-size:104px;font-weight:900;line-height:1.2;letter-spacing:-.04em;margin-top:60px}
.hl{background:linear-gradient(transparent 58%,#FFE45C 58%,#FFE45C 92%,transparent 92%);padding:0 6px}
.red{color:#E03E2D;position:relative}
.circle{position:absolute;left:-26px;top:-14px;width:calc(100% + 52px);height:calc(100% + 26px)}
.memo{margin-top:56px;font-size:34px;line-height:1.7;color:#454B57}
.memo u{text-decoration:none;border-bottom:4px solid #E03E2D}
.foot{position:absolute;left:0;right:0;bottom:0;display:flex;justify-content:space-between;font-size:24px;color:#6B7280}
h2{font-size:66px;font-weight:900;letter-spacing:-.03em;margin-top:40px}
.it{margin-top:44px;display:flex;gap:30px}
.cb{flex:none;width:64px;height:64px;border:5px solid #1F2430;border-radius:6px;position:relative;margin-top:4px}
.cb svg{position:absolute;left:-6px;top:-18px}
.it h3{font-size:44px;font-weight:800;letter-spacing:-.03em}
.it p{font-size:30px;line-height:1.6;color:#454B57;margin-top:10px}
.pen{font-size:27px;color:#E03E2D;font-weight:700;margin-top:10px}
"""
CHECK = '<svg width="90" height="80" viewBox="0 0 90 80"><path d="M10 42 L34 66 L84 8" fill="none" stroke="#E03E2D" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></svg>'
B1 = """<div class="wrap"><span class="tab">부부공 임장 노트 #1</span>
<h1>아파트 고를 때<br><span class="hl">체크리스트</span> <span class="red">10<svg class="circle" viewBox="0 0 200 140" preserveAspectRatio="none"><path d="M100 8 C40 4 6 34 10 72 C14 116 70 134 120 130 C176 126 196 92 190 58 C184 22 140 6 92 12" fill="none" stroke="#E03E2D" stroke-width="5" stroke-linecap="round"/></svg></span></h1>
<div class="memo">지도로 보는 것 5개 + 현장에서 보는 것 5개.<br>부산이라 <u>경사</u>와 <u>침수</u>는 꼭!</div>
<div class="foot"><span>부산부동산공부방 · 부부공</span><span>1 / 6</span></div></div>"""
B2 = f"""<div class="wrap"><span class="tab">지도로 먼저 · 1~3</span>
<h2><span class="hl">집 밖에서</span> 확인할 것</h2>
{''.join(f'<div class="it"><div class="cb">{CHECK if i==1 else ""}</div><div><h3>{t}</h3><p>{s}</p>{"<div class=pen>← 부산은 이게 제일 중요!</div>" if i==1 else ""}</div></div>' for i,(t,s) in enumerate(ITEMS,1))}
<div class="foot"><span>부산부동산공부방 · 부부공</span><span>2 / 6</span></div></div>"""

# ---------- C. 굵은 타이포 미니멀(한 가지 색)
C_CSS = BASE + """
body{background:#0F3D5C;color:#fff;font-family:'Noto Sans CJK KR'}
body.light{background:#F2F0EB;color:#111}
.wrap{position:absolute;inset:90px 84px 80px}
.lab{font-size:26px;font-weight:700;letter-spacing:.12em;opacity:.7}
.giant{font-size:420px;font-weight:900;line-height:.8;letter-spacing:-.06em;color:#7FD1C7;margin-top:90px}
h1{font-size:92px;font-weight:900;line-height:1.12;letter-spacing:-.045em;margin-top:40px}
.foot{position:absolute;left:0;right:0;bottom:0;display:flex;justify-content:space-between;font-size:24px;opacity:.6}
h2{font-size:64px;font-weight:900;letter-spacing:-.04em;margin-top:30px;line-height:1.2}
.it{display:grid;grid-template-columns:110px 1fr;margin-top:64px}
.n{font-size:72px;font-weight:900;color:#0F3D5C;line-height:1;letter-spacing:-.04em}
.it h3{font-size:42px;font-weight:800;letter-spacing:-.03em}
.it p{font-size:29px;line-height:1.6;color:#555;margin-top:10px}
"""
C1 = """<div class="wrap"><div class="lab">BUBUGONG · 임장 노트</div>
<div class="giant">10</div>
<h1>아파트 고를 때<br>꼭 보는 체크리스트</h1>
<div class="foot"><span>부산부동산공부방</span><span>01 — 06</span></div></div>"""
C2 = f"""<div class="wrap"><div class="lab" style="color:#0F3D5C;opacity:1">지도로 먼저 · 01—03</div>
<h2>집 밖에서<br>확인할 것</h2>
{''.join(f'<div class="it"><div class="n">0{i}</div><div><h3>{t}</h3><p>{s}</p></div></div>' for i,(t,s) in enumerate(ITEMS,1))}
<div class="foot" style="color:#111"><span>부산부동산공부방</span><span>02 — 06</span></div></div>"""

for name, css, body, cls in [('A1', A_CSS, A1, ''), ('A2', A_CSS, A2, ''), ('B1', B_CSS, B1, ''), ('B2', B_CSS, B2, ''),
                             ('C1', C_CSS, C1, ''), ('C2', C_CSS, C2, 'light')]:
    p = f'{OUT}/{name}.html'
    open(p, 'w', encoding='utf-8').write(f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{css}</style></head><body class="{cls}">{body}</body></html>')
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
                    '--window-size=1080,1350', f'--screenshot={OUT}/{name}.png', 'file://' + p], check=True, capture_output=True)

from PIL import Image, ImageDraw, ImageFont
f = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 34, index=1)
W = Image.new('RGB', (3 * 1120 + 40, 2 * 1390 + 120), 'white')
d = ImageDraw.Draw(W)
for c, (k, lab) in enumerate([('A', 'A. 경제지 지면 · 임장 노트'), ('B', 'B. 공부 노트 · 형광펜·빨간펜'), ('C', 'C. 굵은 타이포 · 한 가지 색')]):
    d.text((40 + c * 1120, 30), lab, fill='black', font=f)
    for r in (1, 2):
        W.paste(Image.open(f'{OUT}/{k}{r}.png'), (40 + c * 1120, 100 + (r - 1) * 1390))
W.resize((W.width // 2, W.height // 2)).save(f'{OUT}/compare.png')
print('ok')
