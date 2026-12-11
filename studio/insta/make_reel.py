"""카드뉴스 슬라이드(1080x1350 PNG) → 릴스(1080x1920 mp4).
python make_reel.py SLIDES_DIR OUT.mp4 "상단 문구" ["하단 문구"]
- 위·아래 285px 여백에 브랜드 띠, 가운데 슬라이드
- 장마다 살짝 확대(줌인), 0.4초 밀어내기 전환
- 무음 AAC 트랙 포함(인스타 업로드 호환). 음원은 앱에서 직접 올릴 때만 붙이세요.
"""
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BHS = os.path.join(HERE, 'fonts', 'BlackHanSans-Regular.ttf')
NOTO = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
Y, INK, PAPER = (255, 225, 77), (17, 17, 17), (250, 250, 246)
W, H, TOP = 1080, 1920, 285
DUR_FIRST, DUR, DUR_LAST, XF = 2.6, 3.2, 3.8, 0.4


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', size)


def frame(slide_path, top_text, bottom_text, out):
    c = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(c)
    # 상단: 검정 띠 + 노란 칩 문구
    d.rectangle([0, 0, W, 14], fill=INK)
    f1 = font(BHS, 58)
    tw = d.textlength(top_text, font=f1)
    d.rectangle([80, 165, 80 + tw + 44, 165 + 92], fill=INK)  # 인스타 상단 UI 피해서
    d.text((102, 175), top_text, font=f1, fill=Y)
    # 가운데 슬라이드
    s = Image.open(slide_path).convert('RGB').resize((W, 1350))
    c.paste(s, (0, TOP))
    # 하단: 노란 띠 + 안내
    d.rectangle([0, TOP + 1350, W, H], fill=Y)
    f2 = font(NOTO, 40)
    d.text((80, TOP + 1350 + 26), bottom_text, font=f2, fill=INK)  # 하단 캡션 UI 피해서 위쪽에
    d.text((80, TOP + 1350 + 86), '부산부동산공부방 · 부부공', font=font(NOTO, 30), fill=(60, 60, 54))
    c.save(out)


def build(slides_dir, out, top_text, bottom_text='자세한 건 피드 카드뉴스 · 댓글 "분석표"'):
    slides = sorted(glob.glob(os.path.join(slides_dir, '[0-9][0-9].png')))
    if not slides:
        raise SystemExit('슬라이드가 없어요')
    tmp = tempfile.mkdtemp()
    frames = []
    for i, sp in enumerate(slides):
        fp = os.path.join(tmp, f'f{i:02d}.png')
        frame(sp, top_text, bottom_text, fp)
        frames.append(fp)
    durs = [DUR_FIRST] + [DUR] * (len(frames) - 2) + [DUR_LAST] if len(frames) > 1 else [DUR_LAST]
    cmd = ['ffmpeg', '-y', '-loglevel', 'error']
    for fp, du in zip(frames, durs):
        cmd += ['-loop', '1', '-t', f'{du + XF:.2f}', '-i', fp]
    cmd += ['-f', 'lavfi', '-t', f'{sum(durs) + XF:.2f}', '-i', 'anullsrc=r=44100:cl=stereo']
    parts = []
    for i, du in enumerate(durs):  # 장마다 3% 줌인
        n = int((du + XF) * 30)
        parts.append(f'[{i}:v]scale=1188:2112,zoompan=z=\'1+0.03*on/{n}\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d={n}:s={W}x{H}:fps=30,setsar=1[v{i}]')
    last, t = 'v0', durs[0]
    for i in range(1, len(durs)):
        parts.append(f'[{last}][v{i}]xfade=transition=slideleft:duration={XF}:offset={t:.2f}[x{i}]')
        last, t = f'x{i}', t + durs[i]
    cmd += ['-filter_complex', ';'.join(parts), '-map', f'[{last}]', '-map', f'{len(durs)}:a',
            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-r', '30',
            '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    return out


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3], *(sys.argv[4:5]))
    print('ok', sys.argv[2])
