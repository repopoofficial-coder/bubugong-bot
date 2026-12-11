#!/bin/bash
# 국토부 실거래가 API로 부산 매매·전월세를 받아 studio/data/{sale,rent}.pkl.xz 를 새로 만든다.
# 필요: 환경변수 DATA_GO_KR_KEY (GitHub Secret). 사용: bash studio/pipeline/update_data.sh [YYYY-MM]
set -e
cd "$(dirname "$0")/.."
export DATA_DIR=$(pwd)
MONTH=${1:-$(TZ=Asia/Seoul date +%Y-%m)}
mkdir -p raw data
python pipeline/fetch_molit.py "$MONTH"
python pipeline/prep.py
python - <<'PY'
import pandas as pd
for n in ['sale', 'rent']:
    d = pd.read_pickle(f'data/{n}.pkl')
    d.to_pickle(f'data/{n}.pkl.xz', compression='xz')
    print(n, len(d), d.ym.min(), d.ym.max())
PY
