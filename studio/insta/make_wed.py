"""수요일 교통·개발 브리핑 샘플 — 양산선 개통 (2026-12-09)
python make_wed.py → out_wed/1210_양산선/NN.png + caption.txt
"""
import os, subprocess
import make_pinned_v2 as m
from make_pinned_v2 import cover, content, end, rows, head, cta, Y, INK, GREY

OUT = os.path.join(m.HERE, 'out_wed', '양산선개통')
N = 6

# ---- 노선도 -----------------------------------------------------------------
STOPS = [('노포', '1호선 환승'), ('사송', ''), ('내송', ''), ('양산시청', ''), ('양산중앙', '2호선 환승'), ('신기', ''), ('북정', '')]


def line_map():
    W, x0, x1, y = 920, 70, 850, 120
    gap = (x1 - x0) / (len(STOPS) - 1)
    svg = [f'<svg width="{W}" height="250" viewBox="0 0 {W} 250" style="display:block;margin-top:40px">',
           f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>']
    for i, (nm, tr) in enumerate(STOPS):
        x = x0 + gap * i
        big = bool(tr)
        r = 26 if big else 17
        svg.append(f'<circle cx="{x:.0f}" cy="{y}" r="{r}" fill="{Y if big else "#fff"}" stroke="{INK}" stroke-width="6"/>')
        ty = y + 70 if i % 2 == 0 else y - 46
        svg.append(f'<text x="{x:.0f}" y="{ty}" text-anchor="middle" font-family="Noto Sans CJK KR" font-weight="900" font-size="30" fill="{INK}">{nm}</text>')
        if tr:
            svg.append(f'<rect x="{x-62:.0f}" y="{y+86}" width="124" height="38" fill="{INK}"/>'
                       f'<text x="{x:.0f}" y="{y+113}" text-anchor="middle" font-family="Noto Sans CJK KR" font-weight="700" font-size="22" fill="{Y}">{tr}</text>')
    svg.append('</svg>')
    return ''.join(svg)


# ---- 막대그래프 ---------------------------------------------------------------
# 2025.12~2026.11 국토부 실거래, 전용 80~86㎡, 가장 가까운 역 기준, 해제 거래 제외
BARS = [('부산대', 5.55, 195), ('구서', 5.15, 130), ('장전', 4.70, 119), ('온천장', 4.45, 59),
        ('두실', 2.65, 72), ('남산', 2.29, 28), ('노포', 2.05, 11), ('범어사', 1.81, 24)]
NORTH = {'노포', '범어사', '남산'}


def bars():
    mx = 6.0
    out = ['<div style="margin-top:34px;display:flex;flex-direction:column;gap:14px">']
    for nm, v, n in BARS:
        w = v / mx * 640
        hi = nm in NORTH
        out.append(f'<div style="display:flex;align-items:center;gap:18px">'
                   f'<div style="width:110px;text-align:right;font-size:29px;font-weight:{900 if hi else 700}">{nm}</div>'
                   f'<div style="width:{w:.0f}px;height:46px;background:{Y if hi else "#D6D6CE"};border:{"3px solid " + INK if hi else "0"}"></div>'
                   f'<div style="font-size:29px;font-weight:900">{v:.2f}억</div>'
                   f'<div style="font-size:21px;color:{GREY}">{n}건</div></div>')
    out.append('</div>')
    return ''.join(out)


SLIDES = [
    cover('부부공 교통·개발 브리핑', '12월 31일 첫차', '양산선 개통,<br>부산엔 뭐가<br><span class="hl">달라질까</span>',
          '노포에서 북정까지 25분.<br>부산 사람에게 의미를 정리했어요.', '넘겨서 확인 →', paper=True),
    content(head('양산선 한눈에', '노포~북정 <span class="hl">11.4km</span>') + line_map() + rows([
        ('12/30 개통식 · 12/31 첫차', '노포역 첫차 오전 5시 15분, 하루 219회 운행'),
        ('출퇴근 7분 30초 간격', '평소에는 13분 30초 간격'),
        ('요금·환승은 부산 도시철도와 같아요', '노포에서 1호선, 양산중앙에서 2호선으로 환승'),
    ], labels=['✓'] * 3, cls='tight'), 2, N),
    content(head('달라지는 점', '부산 쪽에서 보면<br><span class="hl">이 3가지</span>') + rows([
        ('양산 → 부산 도심, 환승 2번이 1번으로', '지금은 2호선을 타고 덕천·연산에서 두 번 갈아타야 했어요.'),
        ('1호선 끝 노포역이 환승역으로', '종점이던 노포가 양산과 이어지는 관문이 됩니다.'),
        ('2호선 낮 배차는 살짝 늘어요', '평일 낮 7분 → 7분 30초 (부산교통공사 발표)'),
    ]), 3, N),
    content(head('데이터로 보기', '같은 금정구도<br><span class="hl">역마다 2배 차이</span>', '역별 전용 84㎡ 실거래 중위가 (2025.12~2026.11)') + bars() +
            '<div class="box" style="font-size:26px">노란 막대가 <b>1호선 북쪽 끝</b>(노포·범어사·남산). 오래된 소단지가 많아 가격대가 낮아요. '
            '역 자체의 효과가 아니라 <b>단지 구성 차이</b>가 커요. 거래가 적은 역은 참고만.</div>', 4, N),
    content(head('공부 포인트', '개통 뉴스,<br><span class="hl">이렇게 읽어요</span>') +
            '<div class="pts">' + ''.join(f'<div class="pt"><div>{p}</div></div>' for p in [
                '<b>누가 더 편해지나:</b> 시간이 가장 많이 줄어드는 건 사송·양산시청 등 <b>양산 쪽</b>',
                '<b>수송력:</b> 2칸짜리 경전철, 국내 첫 <b>단선</b> 도시철도라 배차에 한계',
                '<b>이미 반영됐나:</b> 개통 확정 전후의 실거래를 비교해 보기',
                '<b>진짜 효과:</b> 개통 후 <b>6개월 거래량</b>과 출퇴근 이용객 수를 확인',
            ]) + '</div><div class="box">개통 = 집값 상승은 아니에요. <b>실제로 출퇴근이 빨라지는 사람</b>이 누구인지부터 보세요.</div>', 5, N),
    end('오늘의 정리', rows([
        ('12/31 첫차', '노포~북정 11.4km · 7개 역 · 25분'),
        ('부산 쪽 변화', '노포역 환승역화 · 양산→도심 환승 1번'),
        ('공부 포인트', '혜택 보는 사람 · 수송력 · 개통 후 거래량'),
    ], labels=['1', '2', '3'], cls='tight') + cta('댓글로 "분석표" 남겨 주세요', '1호선 북부 역별 단지 점수·시세표를 DM으로 보내드려요'), N, N,
        note='출처: 부산시·양산시·부산교통공사 발표, 국토교통부 실거래가(전용 80~86㎡, 해제 거래 제외). 투자 권유가 아닌 공부 자료입니다.'),
]

CAPTION = '''양산선, 12월 31일 첫차 🚇 부산엔 뭐가 달라질까?

노포(1호선)~북정 11.4km, 7개 역, 25분
12/30 개통식, 12/31 첫차 (노포 05:15)
출퇴근 7분 30초 · 평시 13분 30초 간격
요금·환승은 부산 도시철도와 같아요

부산 쪽에서 보면
① 양산→부산 도심, 환승 2번이 1번으로
② 1호선 끝 노포역이 양산과 이어지는 환승역으로
③ 2호선 평일 낮 배차 7분 → 7분 30초

📊 같은 금정구라도 역마다 84㎡ 실거래 중위가가 2배 넘게 차이 나요.
1호선 북쪽 끝(노포·범어사·남산)은 오래된 소단지가 많아 가격대가 낮아요.

개통 = 집값 상승은 아니에요. 실제로 출퇴근이 빨라지는 사람이 누구인지,
개통 후 6개월 거래량이 어떻게 변하는지 같이 지켜봐요.

💬 댓글로 "분석표" 남기면 1호선 북부 역별 단지 점수·시세표를 DM으로 보내드려요.

출처: 부산시·양산시·부산교통공사 발표, 국토교통부 실거래가(2025.12~2026.11)
투자 권유가 아닌 공부 자료입니다.

#부부공 #부산부동산공부방 #양산선 #양산밸리라인 #노포역 #금정구아파트 #부산아파트 #부산부동산 #부산교통호재 #내집마련공부'''

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for i, body in enumerate(SLIDES, 1):
        hp = os.path.join(OUT, f'{i:02d}.html')
        open(hp, 'w', encoding='utf-8').write(f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>{m.CSS}</style></head>{body}</html>')
        subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                        '--force-device-scale-factor=1', '--window-size=1080,1350', '--virtual-time-budget=3000',
                        f'--screenshot={OUT}/{i:02d}.png', 'file://' + hp], check=True, capture_output=True)
        os.remove(hp)
    open(os.path.join(OUT, 'caption.txt'), 'w', encoding='utf-8').write(CAPTION)
    print('ok')
