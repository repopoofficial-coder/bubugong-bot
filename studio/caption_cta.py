"""캡션 분석표 안내를 'DM으로 세부 내용' 문구로 바꾸고, 첫 줄 아래에 한 줄 안내를 넣는다(이미 바뀐 건 건너뜀).
사용: python3 studio/caption_cta.py  (오늘 이후, 아직 게시 안 된 posts 전부)"""
import json
import re
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
P = REPO / 'bubugong-bot' / 'posts'
PAT = re.compile(r'댓글에 "분석표"라고 남기면 (.+?)[을를] DM으로 보내 드려요\.')
TEASER = '📩 세부 분석은 댓글에 "분석표" → DM으로 보내 드려요'

if __name__ == '__main__':
    st = json.loads((REPO / 'bubugong-bot' / 'state' / 'state.json').read_text(encoding='utf-8'))['days']
    for d in sorted(P.iterdir()):
        f = d / 'caption.txt'
        if d.name[:10] < date.today().isoformat() or st.get(d.name, {}).get('status') == 'published' or not f.exists():
            continue
        s = f.read_text(encoding='utf-8')
        if TEASER in s:
            continue
        s = PAT.sub(lambda m: f'📩 이 게시물에 다 못 담은 세부 내용은 DM으로 드려요. 댓글에 "분석표"라고 남기면 한 줄 결론, 핵심 숫자, '
                              f'{m.group(1)}까지 정리해서 바로 보내 드려요.', s, 1)
        first, rest = s.split('\n', 1)
        f.write_text(first + '\n' + TEASER + '\n' + rest, encoding='utf-8')
        print('updated', d.name)
