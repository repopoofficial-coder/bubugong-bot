"""국토교통부 실거래가 공개 API (공공데이터포털) → rt.molit 「조건별 자료제공」과 같은 모양의 CSV.

Replaces the manual CSV download in docs/DATA_UPDATE.md §1. The output files have the same names, header
line and columns that pipeline/prep.py already reads, so the rest of the pipeline does not change:
  DATA_DIR/raw/busan_sale_YYYY.csv   아파트 매매 (20 columns), 2015-01 .. the data month
  DATA_DIR/raw/busan_rent_2026.csv   아파트 전월세 (21 columns), the 12 months up to the data month
APIs (DATA_GO_KR_KEY, 활용신청 필요):
  국토교통부_아파트 매매 실거래가 상세 자료  RTMSDataSvcAptTradeDev/getRTMSDataSvcAptTradeDev
  국토교통부_아파트 전월세 실거래가 자료      RTMSDataSvcAptRent/getRTMSDataSvcAptRent
One request per 구·군 × month (16 × 143 for a full 2015-01..2026-11 history). Answers are cached in
DATA_DIR/raw/molit_cache/; months older than REFRESH_MONTHS (24, as the manual guide said: late reports and
cancellations change the recent two years) are read from the cache, newer months are asked again.

    DATA_DIR=... python pipeline/fetch_molit.py 2026-11          # data month
    DATA_DIR=... REFRESH_MONTHS=0 python pipeline/fetch_molit.py 2026-11   # cache only (no requests for cached months)
"""
import csv
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get('DATA_DIR') or sys.exit('DATA_DIR 환경변수가 필요합니다.')
RAW = os.path.join(DATA_DIR, 'raw')
CACHE = os.path.join(RAW, 'molit_cache')
REFRESH_MONTHS = int(os.environ.get('REFRESH_MONTHS', '24'))
FIRST = (2015, 1)
RENT_MONTHS = 12
API = 'https://apis.data.go.kr/1613000/'
SALE_OP = 'RTMSDataSvcAptTradeDev/getRTMSDataSvcAptTradeDev'
RENT_OP = 'RTMSDataSvcAptRent/getRTMSDataSvcAptRent'
SGG = {'26110': '중구', '26140': '서구', '26170': '동구', '26200': '영도구', '26230': '부산진구', '26260': '동래구',
       '26290': '남구', '26320': '북구', '26350': '해운대구', '26380': '사하구', '26410': '금정구', '26440': '강서구',
       '26470': '연제구', '26500': '수영구', '26530': '사상구', '26710': '기장군'}

SALE_COLS = ['NO', '시군구', '번지', '본번', '부번', '단지명', '전용면적(㎡)', '계약년월', '계약일', '거래금액(만원)', '동', '층',
             '매수자', '매도자', '건축년도', '도로명', '해제사유발생일', '거래유형', '중개사소재지', '등기일자']
RENT_COLS = ['NO', '시군구', '번지', '본번', '부번', '단지명', '전월세구분', '전용면적(㎡)', '계약년월', '계약일', '보증금(만원)',
             '월세금(만원)', '층', '건축년도', '도로명', '계약기간', '계약구분', '갱신요구권 사용', '종전계약 보증금(만원)',
             '종전계약 월세(만원)', '주택유형']


def data_key():
    env = dict(os.environ)
    p = os.path.join(REPO, '.env.local')
    if os.path.exists(p):
        for line in open(p, encoding='utf-8-sig'):
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                k, v = line.split('=', 1)
                env.setdefault(k.strip(), v.strip())
    return env.get('DATA_GO_KR_KEY') or sys.exit('DATA_GO_KR_KEY가 없습니다(.env.local).')


KEY = None


def months(last, n=None):
    y, m = FIRST
    out = []
    while (y, m) <= last:
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out[-n:] if n else out


def request(op, sgg, ym):
    """All rows of one 구·군 × month (paged by 1,000)."""
    rows, page = [], 1
    while True:
        q = urllib.parse.urlencode({'serviceKey': KEY, 'LAWD_CD': sgg, 'DEAL_YMD': ym, 'numOfRows': 1000, 'pageNo': page})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(API + op + '?' + q, headers={'User-Agent': 'busan-score'}), timeout=60) as r:
                    root = ET.fromstring(r.read())
                break
            except Exception:  # noqa: BLE001 - network or throttling: wait and retry
                if attempt == 3:
                    raise
                time.sleep(5 * (attempt + 1))
        code = root.findtext('./header/resultCode')
        if code not in ('00', '000'):
            raise RuntimeError(f'{op} {sgg} {ym}: {code} {root.findtext("./header/resultMsg")}')
        items = root.findall('./body/items/item')
        rows += [{c.tag: (c.text or '').strip() for c in it} for it in items]
        total = int(root.findtext('./body/totalCount') or 0)
        if len(rows) >= total or not items:
            return rows
        page += 1


def fetch(op, kind, ym_list, fresh):
    os.makedirs(CACHE, exist_ok=True)
    out, asked = {}, 0
    for (y, m) in ym_list:
        ym = f'{y}{m:02d}'
        for sgg in SGG:
            path = os.path.join(CACHE, f'{kind}_{ym}_{sgg}.json')
            if os.path.exists(path) and (y, m) not in fresh:
                rows = json.load(open(path, encoding='utf-8'))
            else:
                rows = request(op, sgg, ym)
                json.dump(rows, open(path, 'w', encoding='utf-8'), ensure_ascii=False)
                asked += 1
            out[(ym, sgg)] = rows
    return out, asked


def num(s):
    return str(int(s)) if s and s.strip().isdigit() else ''


def region(sgg, r):
    return f'부산광역시 {SGG[sgg]} {r.get("umdNm", "").strip()}'.strip()


def road(name, bon, bu):
    if not name:
        return ''
    b = int(bon) if bon and bon.isdigit() else 0
    s = int(bu) if bu and bu.isdigit() else 0
    return f'{name} {b}' + (f'-{s}' if s else '') if b else name


def bonbu(jibun):
    parts = (jibun or '').replace('산', '').split('-')
    bon = parts[0].strip().zfill(4) if parts and parts[0].strip().isdigit() else ''
    bu = parts[1].strip().zfill(4) if len(parts) > 1 and parts[1].strip().isdigit() else '0000'
    return bon, bu


def sale_row(sgg, r):
    return [region(sgg, r), r.get('jibun', ''), r.get('bonbun', ''), r.get('bubun', ''), r.get('aptNm', ''), r.get('excluUseAr', ''),
            f'{r["dealYear"]}{int(r["dealMonth"]):02d}', num(r.get('dealDay')), r.get('dealAmount', '').strip(), r.get('aptDong') or '-',
            r.get('floor', ''), r.get('buyerGbn') or '-', r.get('slerGbn') or '-', r.get('buildYear', ''),
            road(r.get('roadNm'), r.get('roadNmBonbun'), r.get('roadNmBubun')), r.get('cdealDay') or '-',
            r.get('dealingGbn') or '-', r.get('estateAgentSggNm') or '-', r.get('rgstDate') or '-']


def rent_row(sgg, r):
    bon, bu = bonbu(r.get('jibun'))
    monthly = (r.get('monthlyRent') or '0').replace(',', '').strip() or '0'
    return [region(sgg, r), r.get('jibun', ''), bon, bu, r.get('aptNm', ''), '월세' if int(monthly) > 0 else '전세',
            r.get('excluUseAr', ''), f'{r["dealYear"]}{int(r["dealMonth"]):02d}', num(r.get('dealDay')),
            r.get('deposit', '').strip(), monthly, r.get('floor', ''), r.get('buildYear', ''), r.get('roadnm') or '',
            r.get('contractTerm') or '-', r.get('contractType') or '-', r.get('useRRRight') or '-',
            r.get('preDeposit') or '-', r.get('preMonthlyRent') or '-', '아파트']


def write_csv(path, cols, rows):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        f.write('국토교통부 실거래가 공개 API(공공데이터포털)로 만든 파일입니다. pipeline/fetch_molit.py\n\n')
        w = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writerow(cols)
        for i, r in enumerate(rows, 1):
            w.writerow([str(i)] + r)


def main():
    global KEY
    if len(sys.argv) < 2 or len(sys.argv[1]) != 7:
        sys.exit('사용법: python pipeline/fetch_molit.py YYYY-MM')
    last = (int(sys.argv[1][:4]), int(sys.argv[1][5:]))
    KEY = data_key()
    all_months = months(last)
    fresh = set(all_months[-REFRESH_MONTHS:]) if REFRESH_MONTHS else set()

    sale, n_sale = fetch(SALE_OP, 'sale', all_months, fresh)
    by_year = {}
    for (ym, sgg), rows in sorted(sale.items()):
        for r in sorted(rows, key=lambda r: (r.get('umdNm', ''), r.get('aptNm', ''), int(r.get('dealDay') or 0))):
            by_year.setdefault(ym[:4], []).append(sale_row(sgg, r))
    for y, rows in by_year.items():
        write_csv(os.path.join(RAW, f'busan_sale_{y}.csv'), SALE_COLS, rows)

    rent_months = all_months[-RENT_MONTHS:]
    rent, n_rent = fetch(RENT_OP, 'rent', rent_months, fresh)
    rows = [rent_row(sgg, r) for (ym, sgg), rs in sorted(rent.items()) for r in rs]
    write_csv(os.path.join(RAW, 'busan_rent_2026.csv'), RENT_COLS, rows)

    print(f'fetch_molit: 매매 {sum(len(v) for v in by_year.values()):,}건({min(by_year)}~{max(by_year)}, 요청 {n_sale}), '
          f'전월세 {len(rows):,}건({rent_months[0][0]}-{rent_months[0][1]:02d}~, 요청 {n_rent}) -> {RAW}')


if __name__ == '__main__':
    main()
