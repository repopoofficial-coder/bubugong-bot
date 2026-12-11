"""Session C-0: parse raw rt.molit CSVs into clean parquet-like pickles."""
import glob, json, re
import numpy as np
import pandas as pd

import os
R = os.environ['DATA_DIR'] + '/raw/'
O = os.environ['DATA_DIR'] + '/data/'


def read_rt(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    hi = next(i for i, l in enumerate(lines) if l.startswith('"NO"'))
    from io import StringIO
    return pd.read_csv(StringIO("\n".join(lines[hi:])), dtype=str, on_bad_lines="skip")


sale = pd.concat([read_rt(f) for f in sorted(glob.glob(R + 'busan_sale_*.csv'))], ignore_index=True)
sale.columns = ['no', 'sgg_full', 'bunji', 'bon', 'bu', 'name', 'area', 'ym', 'day', 'price', 'dong_no', 'floor',
                'buyer', 'seller', 'built', 'road', 'cancel', 'dealtype', 'agent', 'regdate']
sale['gu'] = sale['sgg_full'].str.split().str[1]
sale['emd'] = sale['sgg_full'].str.split().str[2:].str.join(' ')
sale['area'] = sale['area'].astype(float)
sale['price'] = sale['price'].str.replace(',', '').astype(float)
sale['floor'] = pd.to_numeric(sale['floor'], errors='coerce')
sale['built'] = pd.to_numeric(sale['built'], errors='coerce')
sale['y'] = sale['ym'].str[:4].astype(int)
sale['mo'] = sale['ym'].str[4:].astype(int)
sale['t'] = (sale['y'] - 2015) * 12 + sale['mo'] - 1  # 2015-01 = 0
sale['is_cancel'] = sale['cancel'].fillna('-') != '-'
sale['is_direct'] = sale['dealtype'].fillna('') == '직거래'
sale['key'] = sale['gu'] + '|' + sale['emd'] + '|' + sale['bunji'] + '|' + sale['name']
sale['ppsm'] = sale['price'] / sale['area']
sale = sale.drop(columns=['no', 'sgg_full', 'buyer', 'seller', 'agent', 'regdate', 'dong_no'])
sale.to_pickle(O + 'sale.pkl')
print('sale rows', len(sale), 'cancel', sale.is_cancel.sum(), 'direct', sale.is_direct.sum(), 'months', sale.ym.min(), sale.ym.max())
print(sale.groupby('gu').size())

rent = pd.concat([read_rt(f) for f in sorted(glob.glob(R + "busan_rent_2026.csv")) + sorted(glob.glob(R + "busanrent*.csv"))], ignore_index=True)
rent.columns = ['no', 'sgg_full', 'bunji', 'bon', 'bu', 'name', 'kind', 'area', 'ym', 'day', 'deposit', 'monthly', 'floor',
                'built', 'road', 'term', 'ctype', 'renew', 'prev_dep', 'prev_mon', 'htype']
rent['gu'] = rent['sgg_full'].str.split().str[1]
rent['emd'] = rent['sgg_full'].str.split().str[2:].str.join(' ')
rent['area'] = rent['area'].astype(float)
rent['deposit'] = rent['deposit'].str.replace(',', '').astype(float)
rent['monthly'] = rent['monthly'].str.replace(',', '').astype(float)
rent['key'] = rent['gu'] + '|' + rent['emd'] + '|' + rent['bunji'] + '|' + rent['name']
rent['t'] = (rent['ym'].str[:4].astype(int) - 2015) * 12 + rent['ym'].str[4:].astype(int) - 1
rent = rent[['key', 'gu', 'emd', 'bunji', 'name', 'kind', 'area', 'ym', 't', 'deposit', 'monthly', 'floor', 'built', 'htype']]
rent.to_pickle(O + 'rent.pkl')
print('rent rows', len(rent), rent.kind.value_counts().to_dict())
