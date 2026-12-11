"""디자인 샘플: Hallmark(안티 AI 슬롭 규칙) + awesome-design-md(WIRED 편집 구조, Ramp 색 배급) + Humanizer(문장).
A안 '지면'  : 흰 바탕, 명조 굵은 제목, 머리선(hairline), 노랑은 한 장에 한 번만.
B안 '정돈'  : 지금 폰트(블랙한산스) 유지, Hallmark 규칙만 적용(눈썹 라벨·가운뎃점 나열·화살표·이모지 제거, 한 장 한 생각).
python make_design_samples.py → out_design/{A,B}/NN.png
"""
import os
import subprocess

import make_pinned_v2 as m

OUT = os.path.join(m.HERE, 'out_design')
Y, INK, MUTE, LINE, PAPER = '#FFE14D', '#111111', '#6B6B66', '#DEDED8', '#FFFFFF'

BASE = f'''
@font-face {{ font-family: 'BHS'; src: url('file://{m.FONT}') format('truetype'); }}
:root {{ --y:{Y}; --ink:{INK}; --mute:{MUTE}; --line:{LINE}; --paper:{PAPER};
  --serif:'Noto Serif CJK KR', serif; --sans:'Noto Sans CJK KR', sans-serif; --bhs:'BHS', var(--sans); }}
* {{ box-sizing:border-box; margin:0; padding:0; }}
html,body {{ width:1080px; height:1350px; overflow-x:clip; }}
body {{ background:var(--paper); color:var(--ink); font-family:var(--sans); position:relative; overflow:hidden; }}
.bhs {{ font-family:var(--bhs); font-weight:400; }}
.mark {{ background:linear-gradient(transparent 58%, var(--y) 58%, var(--y) 92%, transparent 92%); }}
.foot {{ position:absolute; left:88px; right:88px; bottom:60px; display:flex; justify-content:space-between; align-items:center;
  border-top:1.5px solid var(--ink); padding-top:22px; font-size:24px; color:var(--mute); }}
'''

LOCK = m.LOCKUP.replace('fill="#FFFFFF"/></svg>\n    <div class="bhs"', f'fill="{Y}"/></svg>\n    <div class="bhs"', 1)


def foot(n, total, note=''):
    return f'<div class="foot"><div style="transform:scale(.8);transform-origin:left center">{LOCK}</div><div>{note}{n}/{total}</div></div>'


# ------------------------------------------------------------------ A안: 지면
A_CSS = BASE + '''
.wrap { position:absolute; left:88px; right:88px; top:96px; }
.rule { border-top:6px solid var(--ink); padding-top:18px; display:flex; justify-content:space-between; font-size:24px; color:var(--mute); }
h1 { font-family:var(--serif); font-weight:900; font-size:112px; line-height:1.12; letter-spacing:-0.035em; margin-top:120px; }
h2 { font-family:var(--serif); font-weight:900; font-size:76px; line-height:1.16; letter-spacing:-0.03em; margin-top:56px; }
.dek { font-size:36px; line-height:1.6; color:#333; margin-top:44px; max-width:860px; }
.big { font-family:var(--serif); font-weight:900; font-size:300px; line-height:1; letter-spacing:-0.05em; margin-top:40px; }
.big small { font-size:110px; }
.row { display:flex; justify-content:space-between; align-items:baseline; border-bottom:1px solid var(--line); padding:22px 0; font-size:32px; }
.row b { font-family:var(--serif); font-size:44px; }
'''

A = [
    f'''<div class="wrap"><div class="rule"><span>부부공 교통 브리핑</span><span>2026년 12월 10일</span></div>
<h1>양산선이 열려도<br>부산 집값은<br><span class="mark">그대로일까</span></h1>
<p class="dek">12월 31일 첫차가 다닙니다. 노포에서 북정까지 25분. 과거 부산 노선 두 개의 실거래로 답을 찾아봤어요.</p></div>{foot(1, 6)}''',
    f'''<div class="wrap"><div class="rule"><span>다대선 개통 3년 뒤</span><span>사하구 같은 단지 비교</span></div>
<div class="big">-12<small>%p</small></div>
<h2 style="margin-top:30px;font-size:64px">새 역 800m 안 단지가<br>구 평균보다 덜 올랐어요</h2>
<p class="dek">2017년 4월 개통. 동해선도 3년 차에 <span class="mark">-6.7%p</span>였어요. 개통이 역 주변 값을 끌어올린 흔적은 데이터에 없습니다.</p></div>{foot(3, 6)}''',
    f'''<div class="wrap"><div class="rule"><span>정리</span><span>1호선 북부 생활권</span></div>
<h2>볼 것은<br>개통 뒤 거래량</h2>
<div style="margin-top:60px">
<div class="row"><span>지금 한 달 거래</span><b>53건</b></div>
<div class="row"><span>수요가 붙는 신호</span><b>70건 이상 3개월</b></div>
<div class="row"><span>다시 확인할 때</span><b>2027년 6월</b></div></div>
<p class="dek" style="margin-top:56px">댓글에 <b class="mark">분석표</b>라고 남기면 역별 단지 시세표를 DM으로 보내 드려요.</p></div>
{foot(6, 6, '투자 권유가 아닌 공부 자료예요  ')}''',
]

# ------------------------------------------------------------------ B안: 정돈 (블랙한산스 유지)
B_CSS = BASE + '''
body.y { background:var(--y); }
.wrap { position:absolute; left:88px; right:88px; top:110px; }
h1 { font-family:var(--bhs); font-weight:400; font-size:124px; line-height:1.14; letter-spacing:-0.02em; }
h2 { font-family:var(--bhs); font-weight:400; font-size:78px; line-height:1.2; }
.dek { font-size:36px; line-height:1.6; margin-top:44px; max-width:860px; }
.big { font-family:var(--bhs); font-size:330px; line-height:.95; margin-top:20px; }
.big small { font-size:120px; }
.tag { display:inline-block; background:var(--ink); color:var(--y); font-size:28px; font-weight:700; padding:8px 18px; }
.bar { display:flex; align-items:center; gap:18px; margin:14px 0; font-size:30px; }
.bar i { display:block; height:44px; background:var(--line); }
.bar.on i { background:var(--ink); }
'''

BARS = [('구서', 5.30), ('두실', 2.69), ('남산', 2.61), ('노포', 2.05)]
B = [
    f'''<body class="y"><div class="wrap"><span class="tag">12월 31일 첫차</span>
<h1 style="margin-top:150px">양산선 개통,<br>부산 집값엔<br>약일까</h1>
<p class="dek">노포에서 북정까지 25분. 지난 두 노선의 실거래로 확인했어요.</p></div>{foot(1, 6)}</body>''',
    f'''<body><div class="wrap"><h2>다대선 역 주변은<br>3년 뒤 <span class="mark">덜 올랐어요</span></h2>
<div class="big">-12<small>%p</small></div>
<p class="dek">사하구 다른 단지와 비교한 값이에요. 동해선도 3년 차에 -6.7%p였어요.</p></div>{foot(3, 6)}</body>''',
    f'''<body><div class="wrap"><h2>같은 1호선 북부도<br>역마다 <span class="mark">두 배 차이</span></h2>
<p class="dek" style="margin-top:20px;color:var(--mute);font-size:28px">84㎡ 실거래 중위가, 2025년 12월부터 1년</p>
<div style="margin-top:40px">{''.join(f'<div class="bar{" on" if i == 0 else ""}"><span style="width:90px">{n}</span><i style="width:{v / 5.3 * 600:.0f}px"></i><b>{v:.2f}억</b></div>' for i, (n, v) in enumerate(BARS))}</div>
<p class="dek">구서는 새 대단지, 노포 쪽은 오래된 소단지가 많아요. 차이는 역보다 단지에서 나와요.</p></div>{foot(4, 6)}</body>''',
]


def render(css, bodies, sub):
    d = os.path.join(OUT, sub)
    os.makedirs(d, exist_ok=True)
    for i, b in enumerate(bodies, 1):
        if not b.startswith('<body'):
            b = f'<body>{b}</body>'
        hp = os.path.join(d, f'{i:02d}.html')
        open(hp, 'w', encoding='utf-8').write(f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{css}</style></head>{b}</html>')
        subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                        '--force-device-scale-factor=1', '--window-size=1080,1350', '--virtual-time-budget=3000',
                        f'--screenshot={d}/{i:02d}.png', 'file://' + hp], check=True, capture_output=True)
        os.remove(hp)


if __name__ == '__main__':
    render(A_CSS, A, 'A_지면')
    render(B_CSS, B, 'B_정돈')
    print('ok')
