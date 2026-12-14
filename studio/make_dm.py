"""게시물 폴더마다 dm.txt(분석표 DM 본문)를 만든다.
분석표 HTML에서 한 줄 결론·핵심 숫자·짚을 점·목차를 뽑아, 카드뉴스에 못 담은 세부 내용을 DM 한 통으로 정리한다.
사용: python3 studio/make_dm.py [posts/날짜 ...]   (없으면 오늘 이후 전부)
"""
import html
import re
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
POSTS = REPO / 'bubugong-bot' / 'posts'
DOCS = REPO / 'docs' / 'r'
LIMIT = 950  # 인스타 DM 한 통 1000자 제한 안쪽


def text(h):
    h = re.sub(r'<br\s*/?>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip()


def build(post):
    url_f = post / 'report.txt'
    if not url_f.exists():
        return None
    url = url_f.read_text(encoding='utf-8').strip()
    page = DOCS / url.rsplit('/', 1)[-1]
    if not page.exists():
        return None
    h = page.read_text(encoding='utf-8')
    title = text(re.search(r'<title>(.*?)</title>', h).group(1)).replace('부부공 분석표 · ', '')
    m = re.search(r'한 줄 결론</div>\s*<div[^>]*>(.*?)</div>\s*<div[^>]*>(.*?)</div>', h, re.S)
    concl, sub = (text(m.group(1)), text(m.group(2))) if m else ('', '')
    k3 = re.search(r'<div class="k3">(.*?)</div><ol', h, re.S)
    nums = []
    if k3:
        for a, b, c in re.findall(r'<div>(.*?)<b>(.*?)</b>(.*?)</div>', k3.group(1), re.S):
            nums.append(f'· {text(a)}: {text(b)}' + (f' ({text(c)})' if text(c) else ''))
    sos = [text(x) for x in re.findall(r'<div class="so">(.*?)</div>', h, re.S)]
    toc = [text(x) for x in re.findall(r'<li>(.*?)</li>', h)]

    head = f'안녕하세요, 부부공이에요 😊\n요청하신 「{title}」 세부 분석이에요.\n\n'
    tail = f'\n\n📊 표·그래프가 있는 전체 분석표\n{url}\n\n투자 권유가 아닌 공부 자료예요. 궁금한 건 DM으로 편하게 물어보세요!'
    body = ''
    if concl:
        body += f'■ 한 줄 결론\n{concl}' + (f'\n{sub}' if sub else '')
    if nums:
        body += '\n\n■ 핵심 숫자\n' + '\n'.join(nums)
    extra = ''
    for s in sos:
        cand = extra + f'\n· {s}'
        if len(head + body + '\n\n■ 짚어 볼 점' + cand + tail) > LIMIT - 120:
            break
        extra = cand
    if extra:
        body += '\n\n■ 짚어 볼 점' + extra
    if toc:
        t = '\n\n■ 분석표 목차\n' + ' / '.join(toc)
        if len(head + body + t + tail) <= LIMIT:
            body += t
    msg = head + body + tail
    while len(msg) > LIMIT and '\n· ' in body:  # 넘치면 뒤에서부터 줄인다
        body = body[:body.rfind('\n· ')]
        msg = head + body + tail
    return msg


if __name__ == '__main__':
    today = date.today().isoformat()
    dirs = [Path(a) for a in sys.argv[1:]] or [p for p in sorted(POSTS.iterdir()) if p.name[:10] >= today]
    for p in dirs:
        msg = build(p)
        if msg:
            (p / 'dm.txt').write_text(msg + '\n', encoding='utf-8')
            print(p.name, len(msg))
        else:
            print(p.name, '분석표 없음, 건너뜀')
