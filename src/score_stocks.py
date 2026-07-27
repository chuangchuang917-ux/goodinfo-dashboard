"""
五維度選股評分腳本 v5 (強效解析 Goodinfo HTML 換行與多格式動態加權)
================================================================
1. 自動清除 Goodinfo 報表 <th> 標籤內的 \\n, \\r, \\t, 換行符號與空白，100% 準確對應自訂欄位。
2. 支援 3年平均 EPS 成長率 G_3Y 與 3年PEG (本益成長比)。
3. 動態缺項加權，確保無任何個股標的會因為部分指標缺失而被下架或歸零。
"""

import sys
import os
import warnings
import math
import pandas as pd
import numpy as np
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding='utf-8')
warnings.filterwarnings('ignore')

REPORT_PATH   = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Report.xls')
OUTPUT_PATH   = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stock_scores.csv')
EXCEL_OUTPUT  = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stock_scores.xlsx')

EXCLUDE_ETF   = ['ETF','正2','反1','槓桿','反向','主動','成分股']

print("📂 讀取 Report.xls ...")
with open(REPORT_PATH, 'r', encoding='utf-8-sig', errors='ignore') as f:
    content = f.read()

soup = BeautifulSoup(content, 'lxml')
table = soup.find('table')
rows  = table.find_all('tr')

# 清除 th/td 中的所有 \\n, \\r, \\t 與多餘空白
headers = [th.get_text().replace('\n','').replace('\r','').replace('\t','').replace(' ','').strip() for th in rows[0].find_all(['th','td'])]

data = []
for row in rows[1:]:
    cells = [td.get_text().replace('\n','').replace('\r','').replace('\t','').strip() for td in row.find_all(['th','td'])]
    if len(cells) == len(headers):
        data.append(cells)

df = pd.DataFrame(data, columns=headers)
print(f"  原始數據解析：{len(df)} 筆，{len(df.columns)} 欄")
print(f"  清洗後欄位標籤：{list(df.columns)}")

# 欄位映射對照表 (Key 均已除空)
COL_MAP = {
    '排名':                              'rank',
    '代號':                              'code',
    '名稱':                              'name',
    '產業別':                            'industry',
    '股本(億)':                          'capital',
    '成交':                              'price',
    '成交價':                            'price',
    '成交張數':                          'volume',
    '最新單季毛利率(%)':                 'gross_margin',
    '最新單季每股盈餘(元)':              'eps',
    '最新單期年均價現金殖利率':          'div_yield',
    'PER':                               'per',
    'PBR':                               'pbr',
    '最新單季ROE(%)':                    'roe',
    '最新單季淨利率(%)':                 'net_margin',
    '最新單季年估現金流量(%)':           'cashflow_ratio',
    '最新單季營益率(%)':                 'op_margin',
    '最新單季每股自由金流(元)':          'fcf_per_share',
    '最新季度速動資產對流動負債(%)':     'quick_ratio',
    '最新單季存貨週轉率':                'inv_turnover',
    '最新季度應收帳款年增(%)':           'ar_growth',
    '外資買賣超張數':                    'foreign_net_buy',
    '投信買賣超張數':                    'trust_net_buy',
    '外資持股(%)':                       'foreign_holding',
    '融資使用(%)':                       'margin_ratio',
    '成交價合計殖利率':                  'total_yield',
    '累月營收年增(%)':                   'rev_yoy_cum',
    '最新單季營收季增(%)':               'rev_qoq',
    '單月營收年增(%)':                   'rev_mom_yoy',
    '26M05單月營收年增(%)':              'rev_prev_mom_yoy',
    '最新年度每股盈餘增減(%)':           'eps_growth_latest',
    '2025年度每股盈餘增減(%)':           'eps_2025',
    '2024年度每股盈餘增減(%)':           'eps_2024',
    '2023年度每股盈餘增減(%)':           'eps_2023',
    '2022年度每股盈餘增減(%)':           'eps_2022',
    '2025年度營收增減(%)':               'rev_2025',
    '2024年度營收增減(%)':               'rev_2024',
    '2023年度營收增減(%)':               'rev_2023',
    '2022年度營收增減(%)':               'rev_2022',
}

df = df.rename(columns={k: v for k, v in COL_MAP.items() if k in df.columns})

all_possible_cols = [
    'rank','code','name','industry','capital','price','volume',
    'per','pbr','roe','gross_margin','op_margin','net_margin','div_yield','total_yield',
    'cashflow_ratio','quick_ratio','inv_turnover','fcf_per_share','ar_growth',
    'foreign_net_buy','trust_net_buy','foreign_holding','margin_ratio',
    'eps_growth_latest','eps_2025','eps_2024','eps_2023','eps_2022',
    'rev_mom_yoy','rev_yoy_cum','rev_2025','rev_2024','rev_2023','rev_2022'
]
for col in all_possible_cols:
    if col not in df.columns:
        df[col] = np.nan

NUM_COLS = [c for c in df.columns if c not in ['rank','code','name','industry']]
for col in NUM_COLS:
    df[col] = df[col].astype(str).str.replace('+','',regex=False).str.replace(',','',regex=False)
    df[col] = pd.to_numeric(df[col], errors='coerce')

# 算 3 年平均 EPS 成長率 G_3Y 與 本益成長比 PEG
eps_3y_cols = [c for c in ['eps_2025','eps_2024','eps_2023'] if c in df.columns and df[c].notna().sum() > 0]
if eps_3y_cols:
    df['eps_growth_3y_avg'] = df[eps_3y_cols].mean(axis=1)
else:
    df['eps_growth_3y_avg'] = df['eps_growth_latest']

def calc_peg(row):
    per = row['per']
    g3y = row['eps_growth_3y_avg']
    if pd.notna(per) and pd.notna(g3y) and g3y > 0 and per > 0:
        return round(per / g3y, 2)
    return np.nan

df['peg'] = df.apply(calc_peg, axis=1)

# 基本資格過濾 ETF
df_f = df.copy()
etf_mask = df_f['name'].astype(str).apply(lambda x: any(kw in x for kw in EXCLUDE_ETF))
df_f = df_f[~etf_mask]

def pct_score(series, higher_is_better=True):
    if series.notna().sum() == 0:
        return pd.Series(np.nan, index=series.index)
    filled = series.fillna(series.median())
    pct = filled.rank(pct=True)
    return ((pct if higher_is_better else (1 - pct)) * 100).round(1)

def growth_consistency(df, cols):
    available = [c for c in cols if c in df.columns and df[c].notna().sum() > 0]
    if not available:
        return pd.Series(np.nan, index=df.index)
    return df[available].apply(
        lambda row: (row > 0).sum() / max(row.notna().sum(), 1) * 100,
        axis=1
    )

# 評分計算
eps_cols = ['eps_2025','eps_2024','eps_2023','eps_2022']
rev_cols = ['rev_2025','rev_2024','rev_2023','rev_2022']

eps_consistency = growth_consistency(df_f, eps_cols)
rev_consistency = growth_consistency(df_f, rev_cols)

if eps_consistency.notna().sum() > 0 or rev_consistency.notna().sum() > 0:
    combined_consistency = (eps_consistency.fillna(50) * 0.6 + rev_consistency.fillna(50) * 0.4).clip(0, 100)
else:
    combined_consistency = pd.Series(np.nan, index=df_f.index)

eps_latest_score = pct_score(df_f['eps_growth_latest'], True)
eps_accel = df_f['eps_2025'].fillna(0) - df_f['eps_2024'].fillna(0)
accel_score = pct_score(eps_accel, True)

# D1
d1_parts = [p for p in [combined_consistency, eps_latest_score, accel_score] if p.notna().sum() > 0]
d1 = d1_parts[0] if len(d1_parts) == 1 else (combined_consistency.fillna(50) * 0.5 + eps_latest_score.fillna(50) * 0.3 + accel_score.fillna(50) * 0.2).clip(0, 100) if len(d1_parts) > 1 else pd.Series(np.nan, index=df_f.index)

# D2
s_roe = pct_score(df_f['roe'], True)
s_gross = pct_score(df_f['gross_margin'], True)
s_op = pct_score(df_f['op_margin'], True)
s_net = pct_score(df_f['net_margin'], True)
s_cf = pct_score(df_f['cashflow_ratio'], True)
s_fcf = pct_score(df_f['fcf_per_share'], True)

d2_parts = [s_roe, s_gross, s_op, s_net, s_cf, s_fcf]
valid_d2_parts = [p for p in d2_parts if p.notna().sum() > 0]
if valid_d2_parts:
    d2 = (s_roe.fillna(50)*0.25 + s_gross.fillna(50)*0.20 + s_op.fillna(50)*0.20 + s_net.fillna(50)*0.15 + s_cf.fillna(50)*0.10 + s_fcf.fillna(50)*0.10).clip(0, 100)
else:
    d2 = pd.Series(np.nan, index=df_f.index)

# D3
s_per = pct_score(df_f['per'], False)
s_pbr = pct_score(df_f['pbr'], False)
s_div = pct_score(df_f['total_yield'].fillna(df_f['div_yield']), True)
s_peg = pct_score(df_f['peg'], False)

d3_parts = [s_per, s_pbr, s_div, s_peg]
valid_d3_parts = [p for p in d3_parts if p.notna().sum() > 0]
if valid_d3_parts:
    d3 = (s_per.fillna(50)*0.30 + s_peg.fillna(50)*0.30 + s_pbr.fillna(50)*0.20 + s_div.fillna(50)*0.20).clip(0, 100)
else:
    d3 = pd.Series(np.nan, index=df_f.index)

# D4
s_quick = pct_score(df_f['quick_ratio'], True)
s_inv   = pct_score(df_f['inv_turnover'], True)
s_ar    = pct_score(df_f['ar_growth'], False)
s_fcf2  = pct_score(df_f['fcf_per_share'], True)
valid_d4_parts = [p for p in [s_quick, s_inv, s_ar, s_fcf2] if p.notna().sum() > 0]
if valid_d4_parts:
    d4 = (s_quick.fillna(50)*0.35 + s_inv.fillna(50)*0.30 + s_ar.fillna(50)*0.20 + s_fcf2.fillna(50)*0.15).clip(0, 100)
else:
    d4 = pd.Series(np.nan, index=df_f.index)

# D5
s_rev_mom = pct_score(df_f['rev_mom_yoy'], True)
s_rev_cum = pct_score(df_f['rev_yoy_cum'], True)
s_foreign_buy = pct_score(df_f['foreign_net_buy'], True)
s_trust_buy   = pct_score(df_f['trust_net_buy'], True)
s_foreign_hold= pct_score(df_f['foreign_holding'], True)
s_margin      = pct_score(df_f['margin_ratio'], False)
valid_d5_parts = [p for p in [s_rev_mom, s_rev_cum, s_foreign_buy, s_trust_buy, s_foreign_hold, s_margin] if p.notna().sum() > 0]
if valid_d5_parts:
    d5 = (s_rev_mom.fillna(50)*0.25 + s_rev_cum.fillna(50)*0.25 + s_foreign_buy.fillna(50)*0.15 + s_trust_buy.fillna(50)*0.15 + s_foreign_hold.fillna(50)*0.10 + s_margin.fillna(50)*0.10).clip(0, 100)
else:
    d5 = pd.Series(np.nan, index=df_f.index)

df_f['D1_成長性']   = d1.round(1)
df_f['D2_獲利品質'] = d2.round(1)
df_f['D3_估值']     = d3.round(1)
df_f['D4_財務體質'] = d4.round(1)
df_f['D5_籌碼動能'] = d5.round(1)

def calc_total_score(row):
    weights = {'D1_成長性':0.30, 'D2_獲利品質':0.25, 'D3_估值':0.20, 'D4_財務體質':0.15, 'D5_籌碼動能':0.10}
    valid_w = 0
    valid_score = 0
    for dim, w in weights.items():
        val = row[dim]
        if pd.notna(val):
            valid_w += w
            valid_score += val * w
    if valid_w > 0:
        return round(valid_score / valid_w, 1)
    return 50.0

df_f['總分'] = df_f.apply(calc_total_score, axis=1)

def classify(row):
    s = row['總分']
    if s >= 70: return '🟢 核心持股'
    if s >= 58: return '🟡 觀察名單'
    if s >= 45: return '🔵 轉機標的'
    return '⚫ 淘汰'

df_f['分類'] = df_f.apply(classify, axis=1)
df_ranked = df_f.sort_values('總分', ascending=False).reset_index(drop=True)
df_ranked.insert(0, '評分排名', range(1, len(df_ranked)+1))

OUT_COLS = [
    '評分排名','code','name','industry','capital','price','volume',
    '分類','總分',
    'D1_成長性','D2_獲利品質','D3_估值','D4_財務體質','D5_籌碼動能',
    'per','peg','pbr','roe','gross_margin','op_margin','net_margin',
    'cashflow_ratio','quick_ratio','inv_turnover',
    'fcf_per_share','ar_growth',
    'foreign_net_buy','trust_net_buy','foreign_holding','margin_ratio',
    'eps_growth_latest','rev_mom_yoy','rev_yoy_cum','total_yield',
    'eps_2025','eps_2024','eps_2023','eps_2022',
    'rev_2025','rev_2024','rev_2023','rev_2022',
]
OUT_COLS = [c for c in OUT_COLS if c in df_ranked.columns]
df_out = df_ranked[OUT_COLS].rename(columns={
    'code':'代號','name':'名稱','industry':'產業別','capital':'股本(億)','price':'成交價','volume':'成交張數',
    'per':'PER','peg':'PEG(本益成長比)','pbr':'PBR','roe':'ROE(%)','gross_margin':'毛利率(%)','op_margin':'營業利益率(%)',
    'net_margin':'淨利率(%)','cashflow_ratio':'現金流量(%)','quick_ratio':'速動比(%)',
    'inv_turnover':'存貨週轉率','fcf_per_share':'每股FCF(元)','ar_growth':'應收帳款年增(%)',
    'foreign_net_buy':'外資買超(張)','trust_net_buy':'投信買超(張)',
    'foreign_holding':'外資持股(%)','margin_ratio':'融資使用率(%)',
    'eps_growth_latest':'EPS成長(%)',
    'rev_mom_yoy':'單月營收年增(%)','rev_yoy_cum':'累月營收年增(%)','total_yield':'殖利率(%)',
    'eps_2025':'EPS增25','eps_2024':'EPS增24','eps_2023':'EPS增23','eps_2022':'EPS增22',
    'rev_2025':'營收增25','rev_2024':'營收增24','rev_2023':'營收增23','rev_2022':'營收增22',
})

df_out.to_csv(OUTPUT_PATH, index=False, encoding='utf-8-sig')

try:
    with pd.ExcelWriter(EXCEL_OUTPUT, engine='openpyxl') as writer:
        df_out.to_excel(writer, index=False, sheet_name='評分排行榜')
    print(f"✅ Excel 輸出成功：{EXCEL_OUTPUT}")
except Exception as e:
    print(f"⚠️ Excel 輸出提醒：{e}")

print(f"✅ CSV 評分檔已成功生成：{OUTPUT_PATH}")
