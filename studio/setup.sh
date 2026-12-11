#!/bin/bash
# 예약 실행용: 저장소의 studio/ 를 /home/claude/busan 으로 연결하고 데이터 압축을 풀어요.
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p /home/claude
[ -e /home/claude/busan ] || ln -s "$REPO/studio" /home/claude/busan
[ -e /home/claude/repo-bot ] || ln -s "$REPO" /home/claude/repo-bot
cd "$REPO/studio/data"
python3 -c "
import pandas as pd, os
for n in ['sale','rent']:
    if not os.path.exists(n+'.pkl'):
        pd.read_pickle(n+'.pkl.xz', compression='xz').to_pickle(n+'.pkl')
"
mkdir -p "$REPO/studio/insta/out_posts"
echo setup ok
