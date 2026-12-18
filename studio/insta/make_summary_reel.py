"""요약 릴스: 요약 표지 한 장을 8~9초로 움직여 보여 준다(후킹용).
0~0.7초 제목 → 숫자 3칸이 하나씩 올라오며 세어 올라감 → 한 줄 결론 → 마지막에 '게시물 · 분석표 DM' 안내.
사용: build(spec, out_mp4)   spec = {chip, kicker, title(HTML: <br>, <span class="hl">), nums[(라벨, 값, 보조)], line, paper(bool)}
"""
import json
import math
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 8.6
Y, INK, PAPER, GREY = (255, 225, 77), (17, 17, 17), (250, 250, 246), (74, 74, 66)
BHS = '/home/claude/busan/insta/fonts/BlackHanSans-Regular.ttf'
NOTO = '/usr/share/fonts/opentype/noto/NotoSansCJK-{}.ttc'
L, R = 84, 960          # 오른쪽 120px는 인스타 버튼 자리
TOP = 260               # 위쪽 260px는 인스타 상단 UI 자리


def font(kind, size):
    if kind == 'bhs':
        return ImageFont.truetype(BHS, size)
    return ImageFont.truetype(NOTO.format(kind), size, index=1)


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def plain(h):
    return re.sub(r'<[^>]+>', '', h.replace('<br>', '\n'))


def title_runs(h):
    """'A<br>B <span class="hl">C</span>' → [[(text, hl)], ...] 줄별."""
    lines = []
    for ln in h.split('<br>'):
        runs, pos = [], 0
        for m in re.finditer(r'<span class="hl">(.*?)</span>', ln):
            if m.start() > pos:
                runs.append((plain(ln[pos:m.start()]), False))
            runs.append((plain(m.group(1)), True))
            pos = m.end()
        if pos < len(ln):
            runs.append((plain(ln[pos:]), False))
        lines.append(runs)
    return lines


def fit_title(lines, max_w):
    for size in range(156, 70, -4):
        f = font('bhs', size)
        if all(sum(f.getlength(t) for t, _ in ln) <= max_w for ln in lines):
            return f, size
    return font('bhs', 72), 72


def count_text(val, p):
    """'3.12' → p만큼 세어 올라간 문자열. 첫 숫자만 움직이고 나머지 모양은 그대로."""
    m = re.search(r'\d[\d,]*(\.\d+)?', val)
    if not m or p >= 1:
        return val
    num = float(m.group(0).replace(',', ''))
    dec = len(m.group(1)) - 1 if m.group(1) else 0
    cur = num * ease(p)
    s = f'{cur:,.{dec}f}' if ',' in m.group(0) else f'{cur:.{dec}f}'
    return val[:m.start()] + s + val[m.end():]


def wrap(text, f, max_w):
    out = []
    for para in text.split('\n'):
        cur = ''
        for word in para.split(' '):
            cand = (cur + ' ' + word).strip()
            if f.getlength(cand) <= max_w or not cur:
                cur = cand
            else:
                out.append(cur)
                cur = word
        out.append(cur)
    return out


HOOK = 1.6  # 후킹 문장만 크게 보여 주는 시간(초)


def hook_frame(spec, bg):
    """첫 화면: 후킹 문장만 크게(형광 부분은 검정 상자·노랑 글씨, 흰 바탕이면 노랑 상자)."""
    plain = spec.get('hook_plain')  # 흰 바탕·로고/칩 없이 문장만
    if plain:
        bg = (255, 255, 255)
    im = Image.new('RGB', (W, H), bg)
    d = ImageDraw.Draw(im)
    lines = title_runs(spec['hook'])
    for size in range(170, 80, -6):
        f = font('bhs', size)
        if all(sum(f.getlength(t) for t, _ in ln) + 40 <= R - L for ln in lines):
            break
    lh = int(size * 1.32)
    y = int((TOP + 1560) / 2 - lh * len(lines) / 2)
    box, ink2 = ((17, 17, 17), Y) if bg == Y else (Y, INK)
    if plain:
        box, ink2 = Y, INK
    fc = font('Bold', 38)  # 브랜드 칩(본문과 같은 자리)
    cw = fc.getlength(spec['chip']) + 60
    ct = y - 170
    if not plain:
        d.rounded_rectangle([L, ct, L + cw, ct + 72], radius=36, fill=INK)
        d.text((L + 30, ct + 36), spec['chip'], font=fc, fill=(255, 255, 255), anchor='lm')
    for ln in lines:
        x = L
        for txt, is_hl in ln:
            wtxt = f.getlength(txt)
            bb = d.textbbox((x, y), txt, font=f)
            if is_hl:
                d.rectangle([x - 12, bb[1] - 18, x + wtxt + 12, bb[3] + 18], fill=box)
                d.text((x, y), txt, font=f, fill=ink2)
            else:
                d.text((x, y), txt, font=f, fill=INK)
            x += wtxt
        y += lh
    return im


def build(spec, out, dur=DUR):
    bg = PAPER if spec.get('paper') else Y
    hl = Y if spec.get('paper') else (255, 255, 255)
    f_chip, f_kick = font('Bold', 38), font('Medium', 40)
    f_lab, f_sub, f_line, f_cta = font('Bold', 36), font('Regular', 30), font('Bold', 54), font('Bold', 40)
    lines = title_runs(spec['title'])
    f_title, ts = fit_title(lines, R - L)
    line_h = int(ts * 1.18)
    num_sizes = []
    col_w = (R - L) // 3
    parts_of = [v.split(' · ') for _, v, _ in spec['nums']]  # 'A · B' 값은 두 줄로
    for parts in parts_of:  # 값이 칸에 들어가는 크기
        s = 132 if len(parts) == 1 else 96
        while max(font("bhs", s).getlength(x) for x in parts) > col_w - 56 and s > 50:
            s -= 4
        num_sizes.append(s)
    blk = [int(sz * (1 + 1.05 * (len(pp) - 1))) for sz, pp in zip(num_sizes, parts_of)]
    f_nums = [font('bhs', s) for s in num_sizes]
    concl = wrap(plain(spec['line']), f_line, R - L)[:3]
    total = 200 + line_h * len(lines) + 100 + 70 + max(blk) + 90 + 120 + 76 * len(concl) + 70 + 96
    top = max(TOP, int((TOP + 1560) / 2 - total / 2))
    title_y = top + 200
    nums_y = title_y + line_h * len(lines) + 100
    line_y = nums_y + 70 + max(blk) + 90 + 120
    cta = '자세한 건 게시물에서  ·  댓글 남기면 → 세부 분석 DM'

    # 고정 배경(칩·윗글)
    base = Image.new('RGB', (W, H), bg)
    d = ImageDraw.Draw(base)
    cw = f_chip.getlength(spec['chip']) + 60
    d.rounded_rectangle([L, top, L + cw, top + 72], radius=36, fill=INK)
    d.text((L + 30, top + 36), spec['chip'], font=f_chip, fill=(255, 255, 255), anchor='lm')
    d.text((L, top + 132), spec['kicker'], font=f_kick, fill=GREY, anchor='lm')

    T_TITLE, T_NUMS, STEP, T_LINE, T_CTA = 0.0, 0.9, 1.0, 4.3, 5.6
    proc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                             '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest',
                             '-c:v', 'libx264', '-preset', 'medium', '-profile:v', 'high', '-tune', 'animation',
                             # 화면이 단순해 crf로는 0.25Mbps까지 떨어져 인스타 재압축 때 뭉개짐 → 비트레이트를 높게 고정
                             '-b:v', '8M', '-minrate', '8M', '-maxrate', '8M', '-bufsize', '8M', '-x264-params', 'nal-hrd=cbr:force-cfr=1',
                             '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                             '-c:a', 'aac', '-b:a', '128k',
                             '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    hook_im = hook_frame(spec, bg) if spec.get('hook') else None
    total = dur + (HOOK if hook_im else 0)
    for i in range(int(total * FPS)):
        t = i / FPS
        if hook_im:
            if t < HOOK - 0.25:
                proc.stdin.write(hook_im.tobytes())
                continue
            t -= HOOK
        im = base.copy()
        d = ImageDraw.Draw(im)
        # 제목: 아래에서 올라오며 나타남(첫 프레임부터 일부 보이게)
        p = ease((t - T_TITLE) / 0.6) if t > 0 else 0.35
        dy = int((1 - p) * 60)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        y = title_y + dy
        for ln in lines:
            x = L
            for txt, is_hl in ln:
                wtxt = f_title.getlength(txt)
                if is_hl:
                    bb = ld.textbbox((x, y), txt, font=f_title)
                    ld.rectangle([x - 8, bb[1] + int((bb[3] - bb[1]) * 0.5), x + wtxt + 8, bb[3] + 8], fill=hl + (255,))
                ld.text((x, y), txt, font=f_title, fill=INK + (255,))
                x += wtxt
            y += line_h
        if p < 1:
            a = layer.split()[3].point(lambda v: int(v * p))
            layer.putalpha(a)
        im.paste(layer, (0, 0), layer)
        d = ImageDraw.Draw(im)
        # 숫자 3칸
        for k, ((lab, val, sub), fn, sz) in enumerate(zip(spec['nums'], f_nums, num_sizes)):
            t0 = T_NUMS + k * STEP
            if t < t0:
                continue
            q = ease((t - t0) / 0.35)
            x0 = L + k * col_w
            yy = nums_y + int((1 - q) * 40)
            col = tuple(int(bg[c] + (INK[c] - bg[c]) * q) for c in range(3))
            gcol = tuple(int(bg[c] + (GREY[c] - bg[c]) * q) for c in range(3))
            d.line([x0, nums_y - 26, x0 + col_w - 20, nums_y - 26], fill=col, width=5)
            d.text((x0, yy), lab, font=f_lab, fill=gcol)
            for j, part in enumerate(parts_of[k]):
                d.text((x0, yy + 60 + int(j * sz * 1.05)), count_text(part, (t - t0) / 0.8), font=fn, fill=col)
            for j, sl in enumerate(wrap(sub, f_sub, col_w - 20)[:2]):
                d.text((x0, yy + 76 + max(blk) + 14 + j * 40), sl, font=f_sub, fill=gcol)
        # 한 줄 결론
        if t >= T_LINE:
            q = ease((t - T_LINE) / 0.5)
            col = tuple(int(bg[c] + (INK[c] - bg[c]) * q) for c in range(3))
            d.line([L, line_y - 34, R, line_y - 34], fill=col, width=3)
            for j, cl in enumerate(concl[:3]):
                d.text((L, line_y + j * 76 + int((1 - q) * 24)), cl, font=f_line, fill=col)
        # 마지막 안내 띠
        if t >= T_CTA:
            q = ease((t - T_CTA) / 0.45)
            by = line_y + 76 * len(concl) + 70 + int((1 - q) * 50)
            bw = f_cta.getlength(cta) + 64
            d.rounded_rectangle([L, by, L + bw, by + 96], radius=16, fill=INK)
            d.text((L + 32, by + 48), cta, font=f_cta, fill=(255, 255, 255), anchor='lm')
        if hook_im and t < 0:  # 후킹 → 본문 넘어가는 0.25초
            im = Image.blend(hook_im, im, (t + 0.25) / 0.25)
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    proc.wait()
    stories(out, spec, total)
    return out


def stories(mp4, spec, total):
    """스토리용 9:16 이미지 2장(같은 폴더): 1) 후킹 화면 2) 마지막 요약+DM 안내 화면. reel.mp4 옆에만 만든다."""
    import os
    if os.path.basename(mp4) != 'reel.mp4':
        return
    d = os.path.dirname(mp4)
    for name, t in (('story_01.png', 0.4 if spec.get('hook') else total - 0.2), ('story_02.png', total - 0.2)):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', mp4, '-frames:v', '1', os.path.join(d, name)], check=True)


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    build(spec, sys.argv[2])
