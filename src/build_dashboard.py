"""
互動式股票評分儀表板生成器 (v7 - 全欄位別名強健對應 + 防無效欄位當機)
====================================================================
1. 支援所有常見欄位別名 (ROE%, 毛利率%, 3年PEG, 營益率% ➔ 規範欄位)。
2. 自動處理全量/局部/缺項報表，全方位展現評分、指標與單股 Modal。
"""

import sys
import os
import json
import math
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR  = os.path.join(BASE_DIR, '..')
CSV_PATH    = os.path.join(PARENT_DIR, 'stock_scores.csv')
HTML_OUTPUT = os.path.join(PARENT_DIR, 'stock_dashboard.html')

print("📂 讀取評分資料...")
df = pd.read_csv(CSV_PATH, encoding='utf-8-sig')

# 欄位同義詞/別名強健映射
ALIAS_MAP = {
    '3年PEG':           'PEG(本益成長比)',
    'PEG':              'PEG(本益成長比)',
    'ROE%':             'ROE(%)',
    '毛利率%':          '毛利率(%)',
    '營益率%':          '營業利益率(%)',
    '營業利益率%':       '營業利益率(%)',
    '淨利率%':          '淨利率(%)',
    '殖利率%':          '殖利率(%)',
    '速動比%':          '速動比(%)',
    '速動比率%':         '速動比(%)',
    '現金流量%':        '現金流量(%)',
    '外資買超張':        '外資買超(張)',
    '投信買超張':        '投信買超(張)',
    '外資持股%':        '外資持股(%)',
    '融資使用率%':      '融資使用率(%)',
    '每股FCF':          '每股FCF(元)',
    '應收帳款年增%':     '應收帳款年增(%)',
    'EPS成長%':         'EPS成長(%)',
    '單月營收年增%':     '單月營收年增(%)',
    '累月營收年增%':     '累月營收年增(%)',
}

df = df.rename(columns={k: v for k, v in ALIAS_MAP.items() if k in df.columns})
df = df.fillna('')

def clean_cat(x):
    x = str(x)
    if '核心持股' in x: return '核心持股'
    if '觀察名單' in x: return '觀察名單'
    if '轉機標的' in x: return '轉機標的'
    return '淘汰'

if '分類' in df.columns:
    df['分類'] = df['分類'].apply(clean_cat)
else:
    df['分類'] = '觀察名單'

print("📊 計算產業中位數基準...")
industry_stats = {}
num_cols_to_calc = ['ROE(%)', 'PER', 'PBR', 'PEG(本益成長比)', '毛利率(%)', '營業利益率(%)', '淨利率(%)', '殖利率(%)', '現金流量(%)', '每股FCF(元)']

for ind, group in df.groupby(df['產業別'].astype(str)):
    if not ind or ind.strip() == '' or ind in ['nan', 'None']: continue
    ind_stat = {}
    for col in num_cols_to_calc:
        if col in group.columns:
            valid_s = pd.to_numeric(group[col], errors='coerce').dropna()
            if len(valid_s) > 0:
                ind_stat[col] = round(float(valid_s.median()), 2)
            else:
                ind_stat[col] = None
        else:
            ind_stat[col] = None
    industry_stats[ind] = ind_stat

industry_stats_json = json.dumps(industry_stats, ensure_ascii=False)

records = []
for _, row in df.iterrows():
    rec = {}
    for col in df.columns:
        val = row[col]
        if isinstance(val, float):
            rec[col] = None if math.isnan(val) else round(val, 2)
        else:
            rec[col] = val
    records.append(rec)

data_json = json.dumps(records, ensure_ascii=False)
industries = sorted([str(i) for i in df['產業別'].dropna().unique() if str(i).strip() and str(i) not in ['nan','None']])
industries_json = json.dumps(industries, ensure_ascii=False)

print(f"  載入 {len(records)} 筆評分資料，包含 {len(industry_stats)} 個產業統計數據")

html = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>台股五維度選股評分儀表板 (v7 高強健相容版)</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Noto+Sans+TC:wght@400;500;700&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.2.0/dist/chartjs-plugin-datalabels.min.js"></script>
<style>
  :root {{
    --bg-primary:    #0a0e1a;
    --bg-secondary:  #111827;
    --bg-card:       #161d2e;
    --bg-card-hover: #1e2840;
    --border:        rgba(255,255,255,0.07);
    --border-active: rgba(99,179,237,0.4);
    --text-primary:  #f0f4ff;
    --text-secondary:#94a3b8;
    --text-muted:    #4b5675;
    --accent-blue:   #3b82f6;
    --accent-cyan:   #06b6d4;
    --accent-green:  #10b981;
    --accent-yellow: #f59e0b;
    --accent-red:    #ef4444;
    --accent-purple: #8b5cf6;
    --green:  #34d399;
    --yellow: #fbbf24;
    --blue:   #60a5fa;
    --gray:   #6b7280;
    --radius: 16px;
    --radius-sm: 10px;
    --shadow: 0 8px 32px rgba(0,0,0,0.4);
  }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html {{ scroll-behavior:smooth; }}
  body {{
    font-family: 'Inter', 'Noto Sans TC', sans-serif;
    background: var(--bg-primary);
    color: var(--text-primary);
    min-height: 100vh;
    overflow-x: hidden;
  }}

  ::-webkit-scrollbar {{ width:6px; height:6px; }}
  ::-webkit-scrollbar-track {{ background: var(--bg-primary); }}
  ::-webkit-scrollbar-thumb {{ background: #2d3a55; border-radius:4px; }}

  /* Header */
  .header {{
    background: linear-gradient(135deg, #0f1729 0%, #1a2540 50%, #0d1b3e 100%);
    border-bottom: 1px solid var(--border);
    padding: 14px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: sticky;
    top:0;
    z-index:90;
    backdrop-filter: blur(12px);
  }}
  .header-left h1 {{
    font-size: 1.35rem;
    font-weight: 800;
    background: linear-gradient(135deg, #60a5fa, #a78bfa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -0.5px;
  }}
  .header-left p {{ color: var(--text-secondary); font-size:0.78rem; margin-top:2px; }}
  .header-actions {{ display:flex; align-items:center; gap:10px; }}
  .header-badge {{ display:flex; gap:8px; align-items:center; }}
  .badge {{
    padding:4px 12px; border-radius:20px; font-size:0.72rem; font-weight:600; letter-spacing:0.3px;
  }}
  .badge-green  {{ background:rgba(52,211,153,0.15); color:#34d399; border:1px solid rgba(52,211,153,0.3); }}
  .badge-yellow {{ background:rgba(251,191,36,0.15);  color:#fbbf24; border:1px solid rgba(251,191,36,0.3); }}
  .badge-blue   {{ background:rgba(96,165,250,0.15);  color:#60a5fa; border:1px solid rgba(96,165,250,0.3); }}
  .badge-gray   {{ background:rgba(107,114,128,0.15); color:#9ca3af; border:1px solid rgba(107,114,128,0.3); }}

  .btn-crawl {{
    padding: 8px 16px; background: linear-gradient(135deg, #10b981, #059669);
    color: #ffffff; border: none; border-radius: 10px; font-size: 0.82rem;
    font-weight: 700; cursor: pointer; transition: all 0.2s;
    box-shadow: 0 4px 14px rgba(16,185,129,0.35); display: flex; align-items: center; gap: 6px;
  }}
  .btn-crawl:hover {{ transform: translateY(-1px); box-shadow: 0 6px 20px rgba(16,185,129,0.5); }}
  .btn-crawl:disabled {{ opacity: 0.6; cursor: not-allowed; transform: none; }}

  .btn-import {{
    padding: 8px 16px; background: linear-gradient(135deg, #3b82f6, #06b6d4);
    color: #ffffff; border: none; border-radius: 10px; font-size: 0.82rem;
    font-weight: 700; cursor: pointer; transition: all 0.2s;
    box-shadow: 0 4px 14px rgba(59,130,246,0.35); display: flex; align-items: center; gap: 6px;
  }}
  .btn-import:hover {{ transform: translateY(-1px); box-shadow: 0 6px 20px rgba(59,130,246,0.5); }}

  /* Layout */
  .container {{ display:flex; height:calc(100vh - 65px); }}

  /* Sidebar */
  .sidebar {{
    width: 320px;
    min-width: 320px;
    background: var(--bg-secondary);
    border-right: 1px solid var(--border);
    padding: 18px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }}
  .sidebar-section-title {{
    font-size: 0.72rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 1px; color: var(--text-muted); margin-bottom: 8px;
  }}
  .filter-group {{ display:flex; flex-direction:column; gap:6px; }}
  .filter-label {{ font-size:0.8rem; color:var(--text-secondary); display:flex; justify-space-between; align-items:center; }}
  .filter-val   {{ font-weight:700; color:var(--text-primary); }}
  input[type="text"], select {{
    width:100%; padding:9px 12px; background:var(--bg-card); border:1px solid var(--border);
    border-radius:var(--radius-sm); color:var(--text-primary); font-size:0.82rem; outline:none;
    transition: all 0.2s;
  }}
  input[type="text"]:focus, select:focus {{
    border-color: var(--accent-blue); box-shadow: 0 0 0 3px rgba(59,130,246,0.15);
  }}

  input[type="range"] {{
    -webkit-appearance:none; width:100%; height:5px; border-radius:3px;
    background: #1e2840; outline:none; margin: 4px 0;
  }}
  input[type="range"]::-webkit-slider-thumb {{
    -webkit-appearance:none; width:15px; height:15px; border-radius:50%;
    background:var(--accent-blue); cursor:pointer; transition:transform 0.1s;
    box-shadow: 0 0 8px rgba(59,130,246,0.5);
  }}
  input[type="range"]::-webkit-slider-thumb:hover {{ transform:scale(1.2); }}

  .cat-checkboxes {{ display:grid; grid-template-columns:1fr 1fr; gap:6px; }}
  .cat-cb-label {{
    display:flex; align-items:center; gap:6px; padding:6px 10px; background:var(--bg-card);
    border:1px solid var(--border); border-radius:var(--radius-sm); font-size:0.75rem;
    cursor:pointer; transition:all 0.2s; user-select:none;
  }}
  .cat-cb-label:hover {{ background:var(--bg-card-hover); }}
  .cat-cb-label input {{ accent-color:var(--accent-blue); }}

  .weight-card {{
    background: var(--bg-card); border:1px solid var(--border); border-radius:var(--radius-sm);
    padding:10px 12px; display:flex; flex-direction:column; gap:6px;
  }}
  .weight-header {{ display:flex; justify-content:space-between; align-items:center; font-size:0.78rem; }}
  .weight-title {{ display:flex; align-items:center; gap:6px; font-weight:600; }}
  .weight-title input[type="checkbox"] {{ accent-color:var(--accent-blue); }}

  .btn-reset {{
    padding:10px; background:rgba(239,68,68,0.1); border:1px solid rgba(239,68,68,0.25);
    color:#f87171; border-radius:var(--radius-sm); font-size:0.8rem; font-weight:600;
    cursor:pointer; transition:all 0.2s; text-align:center;
  }}
  .btn-reset:hover {{ background:rgba(239,68,68,0.2); }}

  /* Main Content */
  .main-content {{
    flex:1; padding:20px 24px; overflow-y:auto; display:flex; flex-direction:column; gap:20px;
  }}

  /* KPI Cards */
  .kpi-grid {{ display:grid; grid-template-columns:repeat(5, 1fr); gap:12px; }}
  .kpi-card {{
    background:var(--bg-card); border:1px solid var(--border); border-radius:var(--radius-sm);
    padding:14px 16px; display:flex; flex-direction:column; gap:4px; position:relative; overflow:hidden;
  }}
  .kpi-card::before {{
    content:''; position:absolute; top:0; left:0; width:4px; height:100%; background:var(--accent-blue);
  }}
  .kpi-card.kpi-core::before  {{ background:#34d399; }}
  .kpi-card.kpi-watch::before {{ background:#fbbf24; }}
  .kpi-card.kpi-avg::before   {{ background:#a78bfa; }}
  .kpi-card.kpi-top::before   {{ background:#06b6d4; }}
  .kpi-lbl {{ font-size:0.72rem; color:var(--text-secondary); font-weight:500; }}
  .kpi-val {{ font-size:1.4rem; font-weight:800; letter-spacing:-0.5px; }}
  .kpi-sub {{ font-size:0.68rem; color:var(--text-muted); }}

  /* Charts Grid */
  .charts-grid {{ display:grid; grid-template-columns: 1fr 1.2fr 1fr; gap:14px; }}
  .chart-card {{
    background:var(--bg-card); border:1px solid var(--border); border-radius:var(--radius-sm);
    padding:14px; display:flex; flex-direction:column; gap:10px; height:240px;
  }}
  .chart-card-header {{ display:flex; justify-content:space-between; align-items:center; }}
  .chart-card-title {{ font-size:0.8rem; font-weight:700; color:var(--text-primary); }}
  .chart-container {{ flex:1; position:relative; min-height:0; }}

  /* View Tabs */
  .view-tabs {{ display:flex; gap:8px; align-items:center; }}
  .view-tab-btn {{
    padding: 6px 14px; background: rgba(255,255,255,0.04); border: 1px solid var(--border);
    border-radius: 8px; font-size: 0.75rem; font-weight: 600; color: var(--text-secondary);
    cursor: pointer; transition: all 0.2s;
  }}
  .view-tab-btn:hover {{ background: rgba(255,255,255,0.08); color: var(--text-primary); }}
  .view-tab-btn.active {{
    background: rgba(59,130,246,0.18); border-color: rgba(59,130,246,0.5);
    color: #60a5fa; font-weight: 700;
  }}

  /* Main Table Card */
  .card {{
    background:var(--bg-card); border:1px solid var(--border); border-radius:var(--radius-sm);
    padding:16px; display:flex; flex-direction:column; gap:12px;
  }}
  .card-header {{ display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; }}
  .card-title {{ font-size:0.92rem; font-weight:700; display:flex; align-items:center; gap:8px; }}

  /* Table styling */
  .table-wrapper {{ overflow-x:auto; max-height: 540px; }}
  table {{ width:100%; border-collapse:collapse; font-size:0.78rem; text-align:left; }}
  thead th {{
    background: #0f1626; color: var(--text-secondary); font-weight:700; padding:10px 12px;
    border-bottom: 2px solid var(--border); white-space:nowrap; cursor:pointer; user-select:none;
    position:sticky; top:0; z-index:10;
  }}
  thead th:hover {{ color: var(--text-primary); background:#151f36; }}
  thead th.sort-asc::after  {{ content:' ▲'; color:var(--accent-blue); font-size:0.68rem; }}
  thead th.sort-desc::after {{ content:' ▼'; color:var(--accent-blue); font-size:0.68rem; }}
  tbody tr {{ border-bottom: 1px solid var(--border); transition: background 0.15s; cursor:pointer; }}
  tbody tr:hover {{ background: var(--bg-card-hover); }}
  tbody td {{ padding:9px 12px; white-space:nowrap; vertical-align:middle; }}

  .cat-pill {{
    padding:2px 8px; border-radius:12px; font-size:0.7rem; font-weight:600; display:inline-block;
  }}
  .cat-核心持股 {{ background:rgba(52,211,153,0.15); color:#34d399; border:1px solid rgba(52,211,153,0.3); }}
  .cat-觀察名單 {{ background:rgba(251,191,36,0.15); color:#fbbf24; border:1px solid rgba(251,191,36,0.3); }}
  .cat-轉機標的 {{ background:rgba(96,165,250,0.15); color:#60a5fa; border:1px solid rgba(96,165,250,0.3); }}
  .cat-淘汰     {{ background:rgba(107,114,128,0.15); color:#9ca3af; border:1px solid rgba(107,114,128,0.3); }}

  .score-bar-wrap {{ display:flex; align-items:center; gap:8px; width:95px; }}
  .score-bar-bg   {{ flex:1; height:6px; background:#1e2840; border-radius:3px; overflow:hidden; }}
  .score-bar      {{ height:100%; border-radius:3px; transition:width 0.3s ease; }}
  .score-num      {{ font-weight:700; font-size:0.75rem; min-width:28px; text-align:right; }}

  .pos  {{ color:#34d399; font-weight:600; }}
  .neg  {{ color:#f87171; font-weight:600; }}
  .neut {{ color:#94a3b8; }}

  .pagination {{ display:flex; justify-content:space-between; align-items:center; padding-top:10px; font-size:0.78rem; }}
  .page-btn {{
    padding:5px 12px; background:var(--bg-secondary); border:1px solid var(--border);
    color:var(--text-primary); border-radius:var(--radius-sm); cursor:pointer; font-size:0.78rem;
  }}
  .page-btn:disabled {{ opacity:0.3; cursor:not-allowed; }}
  .page-btn.active   {{ background:var(--accent-blue); border-color:var(--accent-blue); font-weight:700; }}
  .page-info {{ color:var(--text-secondary); }}

  /* Modal */
  .modal-backdrop {{
    position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
    background: rgba(6, 9, 18, 0.85); backdrop-filter: blur(16px);
    z-index: 1000; display: flex; align-items: center; justify-content: center;
    padding: 20px; opacity: 0; pointer-events: none; transition: opacity 0.25s ease;
  }}
  .modal-backdrop.active {{ opacity: 1; pointer-events: auto; }}
  
  .modal-content {{
    background: linear-gradient(145deg, #121929 0%, #172136 100%);
    border: 1px solid rgba(255,255,255,0.12);
    box-shadow: 0 24px 64px rgba(0,0,0,0.6), 0 0 32px rgba(59,130,246,0.15);
    border-radius: 20px; width: 100%; max-width: 960px; max-height: 90vh;
    display: flex; flex-direction: column; overflow: hidden;
    transform: scale(0.95); transition: transform 0.25s ease;
  }}
  .modal-backdrop.active .modal-content {{ transform: scale(1); }}

  .modal-header {{
    padding: 20px 24px; border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between;
    background: rgba(15, 23, 41, 0.6);
  }}
  .modal-title-area {{ display: flex; align-items: center; gap: 16px; }}
  .modal-stock-title {{ display: flex; align-items: baseline; gap: 10px; }}
  .stock-name-lg {{ font-size: 1.5rem; font-weight: 800; color: #fff; }}
  .stock-code-lg {{ font-size: 1rem; color: var(--accent-cyan); font-weight: 600; font-family: monospace; }}
  .modal-score-badge {{
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    background: linear-gradient(135deg, rgba(59,130,246,0.2), rgba(167,139,250,0.2));
    border: 1px solid rgba(167,139,250,0.4); padding: 4px 14px; border-radius: 12px;
  }}
  .score-val {{ font-size: 1.3rem; font-weight: 800; color: #a78bfa; }}
  .score-lbl {{ font-size: 0.65rem; color: var(--text-secondary); text-transform: uppercase; }}

  .modal-nav-btns {{ display: flex; align-items: center; gap: 10px; }}
  .modal-btn {{
    padding: 7px 14px; background: var(--bg-card); border: 1px solid var(--border);
    color: var(--text-primary); border-radius: 10px; font-size: 0.8rem; font-weight: 600;
    cursor: pointer; transition: all 0.2s; display: flex; align-items: center; gap: 6px;
  }}
  .modal-btn:hover {{ background: var(--bg-card-hover); border-color: var(--accent-blue); }}
  .modal-close-btn {{
    width: 34px; height: 34px; border-radius: 50%; background: rgba(255,255,255,0.05);
    border: 1px solid var(--border); color: var(--text-secondary); font-size: 1.1rem;
    display: flex; align-items: center; justify-content: center; cursor: pointer; transition: all 0.2s;
  }}
  .modal-close-btn:hover {{ background: rgba(239,68,68,0.2); color: #ef4444; border-color: rgba(239,68,68,0.4); }}

  .modal-body {{ padding: 24px; overflow-y: auto; display: flex; flex-direction: column; gap: 20px; }}
  .modal-grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
  .modal-section-card {{
    background: rgba(22, 29, 46, 0.7); border: 1px solid var(--border);
    border-radius: 14px; padding: 16px; display: flex; flex-direction: column; gap: 12px;
  }}
  .modal-section-card h4 {{
    font-size: 0.85rem; font-weight: 700; color: var(--text-primary);
    display: flex; align-items: center; gap: 8px; margin-bottom: 2px;
  }}

  .diag-tags-container {{ display: flex; flex-wrap: wrap; gap: 8px; }}
  .diag-tag {{
    padding: 5px 12px; border-radius: 8px; font-size: 0.75rem; font-weight: 600;
    display: inline-flex; align-items: center; gap: 6px;
  }}
  .diag-pos {{ background: rgba(52,211,153,0.12); color: #34d399; border: 1px solid rgba(52,211,153,0.25); }}
  .diag-neg {{ background: rgba(239,68,68,0.12); color: #f87171; border: 1px solid rgba(239,68,68,0.25); }}
  .diag-neut {{ background: rgba(148,163,184,0.12); color: #94a3b8; border: 1px solid rgba(148,163,184,0.25); }}
  .diag-highlight {{ background: rgba(251,191,36,0.15); color: #fbbf24; border: 1px solid rgba(251,191,36,0.3); font-weight: 700; }}

  .ext-links-container {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
  .ext-link-btn {{
    padding: 8px 12px; background: rgba(255,255,255,0.03); border: 1px solid var(--border);
    border-radius: 8px; color: var(--text-primary); font-size: 0.78rem; text-decoration: none;
    font-weight: 500; display: flex; align-items: center; gap: 8px; transition: all 0.2s;
  }}
  .ext-link-btn:hover {{ background: rgba(59,130,246,0.15); border-color: rgba(59,130,246,0.4); color: #60a5fa; }}

  .compare-cards-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
  .cmp-card {{
    background: rgba(15, 22, 38, 0.6); border: 1px solid var(--border); border-radius: 10px;
    padding: 10px 12px; display: flex; flex-direction: column; gap: 4px;
  }}
  .cmp-name {{ font-size: 0.72rem; color: var(--text-secondary); }}
  .cmp-vals {{ display: flex; justify-content: space-between; align-items: baseline; margin-top: 2px; }}
  .cmp-stock {{ font-size: 0.95rem; font-weight: 800; color: #fff; }}
  .cmp-ind {{ font-size: 0.72rem; color: var(--text-muted); }}
  .cmp-diff {{ font-size: 0.72rem; font-weight: 700; margin-top: 2px; display: flex; align-items: center; gap: 4px; }}

  .indicator-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }}
  .ind-item {{
    background: rgba(15, 22, 38, 0.5); padding: 8px 10px; border-radius: 8px;
    display: flex; flex-direction: column; gap: 2px; border: 1px solid rgba(255,255,255,0.03);
  }}
  .ind-lbl {{ font-size: 0.68rem; color: var(--text-secondary); }}
  .ind-val {{ font-size: 0.85rem; font-weight: 700; color: var(--text-primary); }}
</style>
</head>
<body>

<div class="header">
  <div class="header-left">
    <h1>台股五維度選股評分儀表板</h1>
    <p>Goodinfo 自動化數據 ➔ 五維度加權模型 ➔ 含成交價、成交張數與 3年PEG本益成長比</p>
  </div>
  <div class="header-actions">
    <div class="header-badge" id="headerBadges"></div>
    <button class="btn-crawl" id="btnCrawl" onclick="triggerOnlineCrawl()">
      <span id="crawlIcon">⚡</span> <span id="crawlText">一鍵線上自動爬蟲</span>
    </button>
    <button class="btn-import" onclick="document.getElementById('csvFileInput').click()">
      <span>📁</span> 匯入 CSV / Report.xls
    </button>
    <input type="file" id="csvFileInput" accept=".csv,.xls,.xlsx,.html" style="display:none;" onchange="handleFileImport(event)">
  </div>
</div>

<div class="container">
  <!-- SIDEBAR -->
  <div class="sidebar">
    <div class="sidebar-section-title">🔍 條件篩選器</div>

    <div class="filter-group">
      <div class="filter-label">股票代號 / 名稱</div>
      <input type="text" id="searchInput" placeholder="搜尋代號或名稱..." oninput="onFilterChange()">
    </div>

    <div class="filter-group">
      <div class="filter-label">產業類別</div>
      <select id="industrySelect" onchange="onFilterChange()">
        <option value="">全部產業</option>
      </select>
    </div>

    <div class="filter-group">
      <div class="filter-label">分類過濾</div>
      <div class="cat-checkboxes" id="catFilters">
        <label class="cat-cb-label"><input type="checkbox" value="核心持股" checked onchange="onFilterChange()">🟢 核心持股</label>
        <label class="cat-cb-label"><input type="checkbox" value="觀察名單" checked onchange="onFilterChange()">🟡 觀察名單</label>
        <label class="cat-cb-label"><input type="checkbox" value="轉機標的" checked onchange="onFilterChange()">🔵 轉機標的</label>
        <label class="cat-cb-label"><input type="checkbox" value="淘汰" checked onchange="onFilterChange()">⚫ 淘汰標的</label>
      </div>
    </div>

    <div class="filter-group">
      <div class="filter-label">最低總分限制 <span class="filter-val" id="minScoreVal">0</span>分</div>
      <input type="range" id="minScore" min="0" max="100" value="0" oninput="onRangeInput(this, 'minScoreVal'); onFilterChange()">
    </div>

    <div class="filter-group">
      <div class="filter-label">本益比上限 (PER) <span class="filter-val" id="maxPerVal">不限</span></div>
      <input type="range" id="maxPer" min="0" max="500" value="500" oninput="onRangeInput(this, 'maxPerVal'); onFilterChange()">
    </div>

    <div class="filter-group">
      <div class="filter-label">最低 ROE (%) <span class="filter-val" id="minRoeVal">不限</span></div>
      <input type="range" id="minRoe" min="-100" max="50" value="-100" oninput="onRangeInput(this, 'minRoeVal'); onFilterChange()">
    </div>

    <div class="sidebar-section-title" style="margin-top:8px;">📈 長期成長持續性</div>
    <div class="filter-group">
      <label class="cat-cb-label" style="grid-column: span 2;">
        <input type="checkbox" id="filterRevGrowth3Y" onchange="onFilterChange()">
        ⚡ 近 3 年營收持續正年增 (23~25)
      </label>
      <label class="cat-cb-label" style="grid-column: span 2; margin-top:4px;">
        <input type="checkbox" id="filterEpsGrowth3Y" onchange="onFilterChange()">
        ✨ 近 3 年 EPS 持續正年增 (23~25)
      </label>
      <label class="cat-cb-label" style="grid-column: span 2; margin-top:4px;">
        <input type="checkbox" id="filterRevGrowth" onchange="onFilterChange()">
        🚀 近 4 年營收持續正年增 (22~25)
      </label>
      <label class="cat-cb-label" style="grid-column: span 2; margin-top:4px;">
        <input type="checkbox" id="filterEpsGrowth" onchange="onFilterChange()">
        🔥 近 4 年 EPS 持續正年增 (22~25)
      </label>
    </div>

    <div class="sidebar-section-title" style="margin-top:8px;">⚙️ 五維度權重重算 (即時加權)</div>
    <div class="filter-group" id="weightControls">
      <div class="weight-card">
        <div class="weight-header">
          <label class="weight-title"><input type="checkbox" id="w1_enable" checked onchange="onWeightToggle('w1')"> D1 成長性</label>
          <span class="filter-val" id="w1_num">30%</span>
        </div>
        <input type="range" id="w1_val" min="0" max="100" value="30" oninput="onWeightChange()">
      </div>
      <div class="weight-card">
        <div class="weight-header">
          <label class="weight-title"><input type="checkbox" id="w2_enable" checked onchange="onWeightToggle('w2')"> D2 獲利品質</label>
          <span class="filter-val" id="w2_num">25%</span>
        </div>
        <input type="range" id="w2_val" min="0" max="100" value="25" oninput="onWeightChange()">
      </div>
      <div class="weight-card">
        <div class="weight-header">
          <label class="weight-title"><input type="checkbox" id="w3_enable" checked onchange="onWeightToggle('w3')"> D3 估值</label>
          <span class="filter-val" id="w3_num">20%</span>
        </div>
        <input type="range" id="w3_val" min="0" max="100" value="20" oninput="onWeightChange()">
      </div>
      <div class="weight-card">
        <div class="weight-header">
          <label class="weight-title"><input type="checkbox" id="w4_enable" checked onchange="onWeightToggle('w4')"> D4 財務體質</label>
          <span class="filter-val" id="w4_num">15%</span>
        </div>
        <input type="range" id="w4_val" min="0" max="100" value="15" oninput="onWeightChange()">
      </div>
      <div class="weight-card">
        <div class="weight-header">
          <label class="weight-title"><input type="checkbox" id="w5_enable" checked onchange="onWeightToggle('w5')"> D5 籌碼動能</label>
          <span class="filter-val" id="w5_num">10%</span>
        </div>
        <input type="range" id="w5_val" min="0" max="100" value="10" oninput="onWeightChange()">
      </div>
    </div>

    <button class="btn-reset" onclick="resetFilters()">↺ 重置所有條件與權重</button>
  </div>

  <!-- MAIN CONTENT -->
  <div class="main-content" id="mainContent">
    <!-- KPI CARDS -->
    <div class="kpi-grid">
      <div class="kpi-card">
        <span class="kpi-lbl">符合條件個股</span>
        <span class="kpi-val" id="kpiTotal">0</span>
        <span class="kpi-sub">檔個股數據</span>
      </div>
      <div class="kpi-card kpi-core">
        <span class="kpi-lbl">核心持股 (🟢)</span>
        <span class="kpi-val" id="kpiCore">0</span>
        <span class="kpi-sub">高分優質標的</span>
      </div>
      <div class="kpi-card kpi-watch">
        <span class="kpi-lbl">觀察名單 (🟡)</span>
        <span class="kpi-val" id="kpiWatch">0</span>
        <span class="kpi-sub">中高潛力標的</span>
      </div>
      <div class="kpi-card kpi-avg">
        <span class="kpi-lbl">平均總分數</span>
        <span class="kpi-val" id="kpiAvg">-</span>
        <span class="kpi-sub">當前篩選均分</span>
      </div>
      <div class="kpi-card kpi-top">
        <span class="kpi-lbl">Top10 最熱門產業</span>
        <span class="kpi-val" id="kpiTopSector" style="font-size:1.1rem;margin-top:4px;">-</span>
        <span class="kpi-sub">龍頭股集中度</span>
      </div>
    </div>

    <!-- CHARTS GRID -->
    <div class="charts-grid">
      <div class="chart-card">
        <div class="chart-card-header">
          <span class="chart-card-title">📊 四大分類比例</span>
        </div>
        <div class="chart-container"><canvas id="catChart"></canvas></div>
      </div>
      <div class="chart-card">
        <div class="chart-card-header">
          <span class="chart-card-title">🏢 熱門產業 Top 10</span>
        </div>
        <div class="chart-container"><canvas id="industryChart"></canvas></div>
      </div>
      <div class="chart-card">
        <div class="chart-card-header">
          <span class="chart-card-title">🎯 總分分布直方圖</span>
        </div>
        <div class="chart-container"><canvas id="histChart"></canvas></div>
      </div>
    </div>

    <!-- SCATTER & RADAR GRID -->
    <div style="display:grid; grid-template-columns: 1.8fr 1fr; gap:14px;">
      <div class="chart-card" style="height:280px;">
        <div class="chart-card-header">
          <span class="chart-card-title">🫧 散佈圖 (X軸:獲利品質 vs Y軸:成長性) — 點擊氣泡彈出個股 Modal</span>
        </div>
        <div class="chart-container"><canvas id="scatterChart"></canvas></div>
      </div>
      <div class="chart-card" style="height:280px;">
        <div class="chart-card-header">
          <span class="chart-card-title">🕸️ 五維度雷達圖 (<span id="radarTitle">前10名均值</span>)</span>
        </div>
        <div class="chart-container"><canvas id="radarChart"></canvas></div>
      </div>
    </div>

    <!-- MAIN TABLE CARD -->
    <div class="card">
      <div class="card-header">
        <div class="card-title">
          <span>📋 選股排行榜</span>
          <span style="font-size:0.75rem; color:var(--text-secondary); font-weight:400;">(共 <span id="tableCount">0</span> 檔標的)</span>
        </div>
        
        <div class="view-tabs">
          <button class="view-tab-btn active" id="vt-all" onclick="switchTableView('all')">🌐 完整全覽數據</button>
          <button class="view-tab-btn" id="vt-valuation" onclick="switchTableView('valuation')">💰 股價/成交量/PER/PEG Focus</button>
          <button class="view-tab-btn" id="vt-growth" onclick="switchTableView('growth')">🚀 成長性與 3年PEG Focus</button>
          <button class="view-tab-btn" id="vt-scores" onclick="switchTableView('scores')">🏆 五維度評分 Focus</button>
        </div>
      </div>

      <div class="table-wrapper">
        <table>
          <thead id="tableHead"></thead>
          <tbody id="tableBody"></tbody>
        </table>
      </div>

      <div class="pagination" id="pagination"></div>
    </div>
  </div>
</div>

<!-- GLASS MODAL -->
<div id="stockModal" class="modal-backdrop" onclick="if(event.target===this) closeModal()">
  <div class="modal-content">
    <div class="modal-header">
      <div class="modal-title-area">
        <div class="modal-stock-title">
          <span id="modalStockName" class="stock-name-lg">--</span>
          <span id="modalStockCode" class="stock-code-lg">--</span>
          <span id="modalStockCat" class="badge">--</span>
          <span id="modalStockInd" class="badge badge-gray" style="font-size:0.7rem;">--</span>
        </div>
        <div class="modal-score-badge">
          <span id="modalStockScore" class="score-val">0.0</span>
          <span class="score-lbl">加權總分</span>
        </div>
      </div>

      <div class="modal-nav-btns">
        <button class="modal-btn" onclick="prevStock()">⬅️ 上一檔</button>
        <span id="modalNavInfo" style="font-size:0.75rem; color:var(--text-secondary); font-weight:600;">1 / 100</span>
        <button class="modal-btn" onclick="nextStock()">下一檔 ➡️</button>
        <button class="modal-close-btn" onclick="closeModal()">✕</button>
      </div>
    </div>

    <div class="modal-body">
      <div class="modal-grid-2">
        <div class="modal-section-card">
          <h4>🏷️ 五維度強弱與 PEG 診斷標籤</h4>
          <div id="modalDiagnostics" class="diag-tags-container"></div>
        </div>
        <div class="modal-section-card">
          <h4>🔗 外部研究工具庫 (一鍵跳轉)</h4>
          <div id="modalExternalLinks" class="ext-links-container"></div>
        </div>
      </div>

      <div class="modal-section-card">
        <h4>📈 近 4 年成長趨勢 (2022 - 2025 年增率 %)</h4>
        <div style="height:240px; position:relative;">
          <canvas id="modalTrendChart"></canvas>
        </div>
      </div>

      <div class="modal-section-card">
        <h4>⚖️ 同業基準對比 (含 3年PEG本益成長比中位數對標)</h4>
        <div id="modalIndustryCompare" class="compare-cards-grid"></div>
      </div>

      <div class="modal-section-card">
        <h4>📋 完整財務、股價與籌碼指標清單</h4>
        <div id="modalIndicatorGrid" class="indicator-grid"></div>
      </div>
    </div>
  </div>
</div>

<script>
let RAW_DATA = {data_json};
let INDUSTRIES = {industries_json};
let INDUSTRY_STATS = {industry_stats_json};

let filteredData = [...RAW_DATA];
let currentPage = 1;
const pageSize = 30;
let sortCol = '總分';
let sortDir = 'desc';
let activeViewMode = 'all';

let catChartInst = null;
let industryChartInst = null;
let histChartInst = null;
let scatterChartInst = null;
let radarChartInst = null;
let modalTrendChartInst = null;

let currentModalIndex = 0;
let debounceTimer = null;
let statusPollInterval = null;

const API_BASE = 'http://localhost:8000';

const ALIAS_MAP = {{
  '3年PEG':           'PEG(本益成長比)',
  'PEG':              'PEG(本益成長比)',
  'ROE%':             'ROE(%)',
  '毛利率%':          '毛利率(%)',
  '營益率%':          '營業利益率(%)',
  '營業利益率%':       '營業利益率(%)',
  '淨利率%':          '淨利率(%)',
  '殖利率%':          '殖利率(%)',
  '速動比%':          '速動比(%)',
  '速動比率%':         '速動比(%)',
  '現金流量%':        '現金流量(%)',
  '外資買超張':        '外資買超(張)',
  '投信買超張':        '投信買超(張)',
  '外資持股%':        '外資持股(%)',
  '融資使用率%':      '融資使用率(%)',
  '每股FCF':          '每股FCF(元)',
  '應收帳款年增%':     '應收帳款年增(%)',
  'EPS成長%':         'EPS成長(%)',
  '單月營收年增%':     '單月營收年增(%)',
  '累月營收年增%':     '累月營收年增(%)'
}};

function rebuildIndustryDropdown() {{
  const indSelect = document.getElementById('industrySelect');
  const currVal = indSelect.value;
  indSelect.innerHTML = '<option value="">全部產業</option>';
  INDUSTRIES.forEach(ind => {{
    const opt = document.createElement('option');
    opt.value = ind;
    opt.textContent = ind;
    indSelect.appendChild(opt);
  }});
  indSelect.value = currVal;
}}

rebuildIndustryDropdown();

document.addEventListener('keydown', (e) => {{
  const modal = document.getElementById('stockModal');
  if (modal && modal.classList.contains('active')) {{
    if (e.key === 'ArrowLeft') prevStock();
    if (e.key === 'ArrowRight') nextStock();
    if (e.key === 'Escape') closeModal();
  }}
}});

async function triggerOnlineCrawl() {{
  const btn = document.getElementById('btnCrawl');
  const icon = document.getElementById('crawlIcon');
  const text = document.getElementById('crawlText');

  btn.disabled = true;
  icon.textContent = '⏳';
  text.textContent = '啟動爬蟲中...';

  try {{
    const res = await fetch(API_BASE + '/api/crawl', {{ method: 'POST' }});
    if (!res.ok) throw new Error('伺服器未回應');
    const data = await res.json();
    if (data.status === 'busy') alert('⚠️ 爬蟲已在執行中，請稍候...');
    startStatusPolling();
  }} catch (err) {{
    alert('💡 自動爬蟲服務器尚未啟動。\\n請在終端機執行：python goodinfo_crawler/run_server.py');
    btn.disabled = false;
    icon.textContent = '⚡';
    text.textContent = '一鍵線上自動爬蟲';
  }}
}}

function startStatusPolling() {{
  if (statusPollInterval) clearInterval(statusPollInterval);
  statusPollInterval = setInterval(async () => {{
    try {{
      const res = await fetch(API_BASE + '/api/crawl_status');
      const data = await res.json();
      const btn = document.getElementById('btnCrawl');
      const text = document.getElementById('crawlText');
      const icon = document.getElementById('crawlIcon');

      text.textContent = data.message || '爬取中...';
      if (!data.is_crawling) {{
        clearInterval(statusPollInterval);
        btn.disabled = false;
        icon.textContent = '⚡';
        text.textContent = '一鍵線上自動爬蟲';
        await reloadDataFromServer();
      }}
    }} catch (e) {{
      clearInterval(statusPollInterval);
    }}
  }}, 1500);
}}

async function reloadDataFromServer() {{
  try {{
    const res = await fetch(API_BASE + '/stock_scores.csv?t=' + Date.now());
    if (res.ok) {{
      const text = await res.text();
      const parsedRecords = parseCSVText(text);
      if (parsedRecords.length > 0) {{
        RAW_DATA = parsedRecords;
        rebuildIndustryStats();
        rebuildIndustryDropdown();
        recalculateScores();
        applyFilters();
        alert(`🎉 最新爬蟲數據載入成功！共刷新 ${{parsedRecords.length}} 檔標的`);
      }}
    }}
  }} catch (e) {{
    console.error("重新載入檔案失敗:", e);
  }}
}}

function handleFileImport(event) {{
  const file = event.target.files[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = function(e) {{
    try {{
      const text = e.target.result;
      let parsedRecords = [];

      if (text.includes('<table') || text.includes('<tr')) {{
        parsedRecords = parseHTMLTableReport(text);
      }} else {{
        parsedRecords = parseCSVText(text);
      }}

      if (!parsedRecords || parsedRecords.length === 0) {{
        alert('❌ 匯入失敗：未找到有效的個股數據 (請確認上傳了 CSV 評分檔或 Goodinfo Report.xls 原始報表)');
        return;
      }}

      if (!parsedRecords[0]['D1_成長性']) {{
        computeFiveDimensions(parsedRecords);
      }}

      RAW_DATA = parsedRecords;
      rebuildIndustryStats();
      rebuildIndustryDropdown();
      recalculateScores();
      applyFilters();

      alert(`✅ 成功匯入 ${{parsedRecords.length}} 筆最新個股報表 (${{file.name}})！已完成數據對齊與評分重算。`);
    }} catch (err) {{
      console.error(err);
      alert('❌ 匯入檔案發生錯誤：' + err.message);
    }}
  }};
  reader.readAsText(file, 'utf-8');
}}

function parseHTMLTableReport(htmlText) {{
  const parser = new DOMParser();
  const doc = parser.parseFromString(htmlText, 'text/html');
  const table = doc.querySelector('table#tblStockList') || doc.querySelector('table');
  if (!table) return null;

  const rows = Array.from(table.querySelectorAll('tr'));
  if (rows.length < 2) return null;

  const rawHeaders = Array.from(rows[0].querySelectorAll('th, td')).map(c => c.textContent.replace(/\\s+/g, '').trim());

  const GOODINFO_MAP = {{
    '排名':                              '評分排名',
    '代號':                              '代號',
    '名稱':                              '名稱',
    '產業別':                            '產業別',
    '股本(億)':                          '股本(億)',
    '成交':                              '成交價',
    '成交價':                            '成交價',
    '成交張數':                          '成交張數',
    '最新單季毛利率(%)':                 '毛利率(%)',
    '最新單季每股盈餘(元)':              'latest_eps',
    '最新單期年均價現金殖利率':          '殖利率(%)',
    'PER':                               'PER',
    'PBR':                               'PBR',
    '最新單季ROE(%)':                    'ROE(%)',
    '最新單季淨利率(%)':                 '淨利率(%)',
    '最新單季年估現金流量(%)':           '現金流量(%)',
    '最新單季營益率(%)':                 '營業利益率(%)',
    '最新單季每股自由金流(元)':          '每股FCF(元)',
    '最新季度速動資產對流動負債(%)':     '速動比(%)',
    '最新單季存貨週轉率':                '存貨週轉率',
    '最新季度應收帳款年增(%)':           '應收帳款年增(%)',
    '外資買賣超張數':                    '外資買超(張)',
    '投信買賣超張數':                    '投信買超(張)',
    '外資持股(%)':                       '外資持股(%)',
    '融資使用(%)':                       '融資使用率(%)',
    '成交價合計殖利率':                  '殖利率(%)',
    '累月營收年增(%)':                   '累月營收年增(%)',
    '最新單季營收季增(%)':               '營收季增(%)',
    '單月營收年增(%)':                   '單月營收年增(%)',
    '最新年度每股盈餘增減(%)':           'EPS成長(%)',
    '2025年度每股盈餘增減(%)':           'EPS增25',
    '2024年度每股盈餘增減(%)':           'EPS增24',
    '2023年度每股盈餘增減(%)':           'EPS增23',
    '2022年度每股盈餘增減(%)':           'EPS增22',
    '2025年度營收增減(%)':               '營收增25',
    '2024年度營收增減(%)':               '營收增24',
    '2023年度營收增減(%)':               '營收增23',
    '2022年度營收增減(%)':               '營收增22'
  }};

  const headers = rawHeaders.map(h => GOODINFO_MAP[h] || ALIAS_MAP[h] || h);
  const records = [];
  const EXCLUDE_ETF = ['ETF','正2','反1','槓桿','反向','成分股'];

  for (let i = 1; i < rows.length; i++) {{
    const cells = Array.from(rows[i].querySelectorAll('th, td'));
    if (cells.length !== rawHeaders.length) continue;

    const rec = {{}};
    headers.forEach((h, idx) => {{
      let val = cells[idx].textContent.replace(/\\s+/g, '').replace(/\\+/g, '').replace(/,/g, '').trim();
      if (val === '-' || val === '' || val === 'N/A') {{
        rec[h] = '';
      }} else if (!isNaN(val)) {{
        rec[h] = parseFloat(val);
      }} else {{
        rec[h] = val;
      }}
    }});

    const name = String(rec['名稱'] || '');
    if (EXCLUDE_ETF.some(kw => name.includes(kw))) continue;

    records.push(rec);
  }}
  return records;
}}

function computeFiveDimensions(records) {{
  if (records.length === 0) return;

  function getVals(key) {{
    return records.map(r => parseFloat(r[key])).filter(v => !isNaN(v)).sort((a,b) => a - b);
  }}

  function getScore(vals, v, higherIsBetter) {{
    if (isNaN(v) || vals.length === 0) return 50;
    let less = 0;
    vals.forEach(x => {{ if (x < v) less++; }});
    let pct = (less + 1) / vals.length;
    if (!higherIsBetter) pct = 1 - pct;
    return Math.min(100, Math.max(0, Math.round(pct * 1000) / 10));
  }}

  const roeVals = getVals('ROE(%)');
  const grossVals = getVals('毛利率(%)');
  const opVals = getVals('營業利益率(%)');
  const netVals = getVals('淨利率(%)');
  const cfVals = getVals('現金流量(%)');
  const fcfVals = getVals('每股FCF(元)');
  const perVals = getVals('PER');
  const pbrVals = getVals('PBR');
  const divVals = getVals('殖利率(%)');
  const pegVals = getVals('PEG(本益成長比)');
  const quickVals = getVals('速動比(%)');
  const invVals = getVals('存貨週轉率');
  const arVals = getVals('應收帳款年增(%)');
  const revMomVals = getVals('單月營收年增(%)');
  const revCumVals = getVals('累月營收年增(%)');
  const foreignBuyVals = getVals('外資買超(張)');
  const trustBuyVals = getVals('投信買超(張)');
  const foreignHoldVals = getVals('外資持股(%)');
  const marginVals = getVals('融資使用率(%)');
  const epsLatestVals = getVals('EPS成長(%)');

  records.forEach(r => {{
    const per = parseFloat(r['PER']);
    const epsGrowthCols = ['EPS增25','EPS增24','EPS增23'].map(k => parseFloat(r[k])).filter(v => !isNaN(v));
    const avgGrowth = epsGrowthCols.length > 0 ? (epsGrowthCols.reduce((a,b)=>a+b,0)/epsGrowthCols.length) : parseFloat(r['EPS成長(%)']);
    if (!isNaN(per) && !isNaN(avgGrowth) && avgGrowth > 0 && per > 0) {{
      r['PEG(本益成長比)'] = Math.round((per / avgGrowth) * 100) / 100;
    }}

    const epsYrs = ['EPS增25','EPS增24','EPS增23','EPS增22'].map(k => parseFloat(r[k])).filter(v => !isNaN(v));
    const revYrs = ['營收增25','營收增24','營收增23','營收增22'].map(k => parseFloat(r[k])).filter(v => !isNaN(v));
    const epsPos = epsYrs.filter(v => v > 0).length;
    const revPos = revYrs.filter(v => v > 0).length;
    const epsCon = epsYrs.length > 0 ? (epsPos / epsYrs.length) * 100 : 50;
    const revCon = revYrs.length > 0 ? (revPos / revYrs.length) * 100 : 50;
    const combinedCon = epsCon * 0.6 + revCon * 0.4;

    const sEpsLatest = getScore(epsLatestVals, parseFloat(r['EPS成長(%)']), true);
    const accel = (parseFloat(r['EPS增25']) || 0) - (parseFloat(r['EPS增24']) || 0);
    const sAccel = Math.min(100, Math.max(0, 50 + accel * 0.5));
    r['D1_成長性'] = Math.round((combinedCon * 0.5 + sEpsLatest * 0.3 + sAccel * 0.2) * 10) / 10;

    const sRoe = getScore(roeVals, parseFloat(r['ROE(%)']), true);
    const sGross = getScore(grossVals, parseFloat(r['毛利率(%)']), true);
    const sOp = getScore(opVals, parseFloat(r['營業利益率(%)']), true);
    const sNet = getScore(netVals, parseFloat(r['淨利率(%)']), true);
    const sCf = getScore(cfVals, parseFloat(r['現金流量(%)']), true);
    const sFcf = getScore(fcfVals, parseFloat(r['每股FCF(元)']), true);
    r['D2_獲利品質'] = Math.round((sRoe*0.25 + sGross*0.20 + sOp*0.20 + sNet*0.15 + sCf*0.10 + sFcf*0.10) * 10) / 10;

    const sPer = getScore(perVals, parseFloat(r['PER']), false);
    const sPeg = getScore(pegVals, parseFloat(r['PEG(本益成長比)']), false);
    const sPbr = getScore(pbrVals, parseFloat(r['PBR']), false);
    const sDiv = getScore(divVals, parseFloat(r['殖利率(%)']), true);
    r['D3_估值'] = Math.round((sPer*0.30 + sPeg*0.30 + sPbr*0.20 + sDiv*0.20) * 10) / 10;

    const sQuick = getScore(quickVals, parseFloat(r['速動比(%)']), true);
    const sInv = getScore(invVals, parseFloat(r['存貨週轉率']), true);
    const sAr = getScore(arVals, parseFloat(r['應收帳款年增(%)']), false);
    r['D4_財務體質'] = Math.round((sQuick*0.35 + sInv*0.30 + sAr*0.20 + sFcf*0.15) * 10) / 10;

    const sRevMom = getScore(revMomVals, parseFloat(r['單月營收年增(%)']), true);
    const sRevCum = getScore(revCumVals, parseFloat(r['累月營收年增(%)']), true);
    const sForeignBuy = getScore(foreignBuyVals, parseFloat(r['外資買超(張)']), true);
    const sTrustBuy = getScore(trustBuyVals, parseFloat(r['投信買超(張)']), true);
    const sForeignHold = getScore(foreignHoldVals, parseFloat(r['外資持股(%)']), true);
    const sMargin = getScore(marginVals, parseFloat(r['融資使用率(%)']), false);
    r['D5_籌碼動能'] = Math.round((sRevMom*0.25 + sRevCum*0.25 + sForeignBuy*0.15 + sTrustBuy*0.15 + sForeignHold*0.10 + sMargin*0.10) * 10) / 10;
  }});
}}

function parseCSVText(text) {{
  text = text.replace(/^\uFEFF/, '');
  const lines = text.split(/\\r?\\n/).filter(line => line.trim() !== '');
  if (lines.length < 2) return [];

  function parseLine(line) {{
    const result = [];
    let start = 0;
    let inQuotes = false;
    for (let i = 0; i < line.length; i++) {{
      const c = line[i];
      if (c === '"') inQuotes = !inQuotes;
      else if (c === ',' && !inQuotes) {{
        let field = line.substring(start, i).trim();
        if (field.startsWith('"') && field.endsWith('"')) field = field.substring(1, field.length-1).replace(/""/g, '"');
        result.push(field);
        start = i + 1;
      }}
    }}
    let lastField = line.substring(start).trim();
    if (lastField.startsWith('"') && lastField.endsWith('"')) lastField = lastField.substring(1, lastField.length-1).replace(/""/g, '"');
    result.push(lastField);
    return result;
  }}

  let headers = parseLine(lines[0]);
  headers = headers.map(h => ALIAS_MAP[h] || h);
  const records = [];

  for (let i = 1; i < lines.length; i++) {{
    const values = parseLine(lines[i]);
    if (values.length < 2) continue;
    const rec = {{}};
    headers.forEach((h, idx) => {{
      let val = values[idx];
      if (val === undefined || val === '') {{
        rec[h] = '';
      }} else if (!isNaN(val) && val !== '') {{
        rec[h] = parseFloat(val);
      }} else {{
        rec[h] = val;
      }}
    }});

    if (rec['分類']) {{
      const cat = String(rec['分類']);
      if (cat.includes('核心持股')) rec['分類'] = '核心持股';
      else if (cat.includes('觀察名單')) rec['分類'] = '觀察名單';
      else if (cat.includes('轉機標的')) rec['分類'] = '轉機標的';
      else rec['分類'] = '淘汰';
    }}

    records.push(rec);
  }}
  return records;
}}

function rebuildIndustryStats() {{
  INDUSTRIES = Array.from(new Set(RAW_DATA.map(d => d['產業別']).filter(Boolean))).sort();
  INDUSTRY_STATS = {{}};

  const numCols = ['ROE(%)', 'PER', 'PBR', 'PEG(本益成長比)', '毛利率(%)', '營業利益率(%)', '淨利率(%)', '殖利率(%)', '現金流量(%)', '每股FCF(元)'];
  INDUSTRIES.forEach(ind => {{
    const group = RAW_DATA.filter(d => d['產業別'] === ind);
    const indStat = {{}};
    numCols.forEach(col => {{
      const vals = group.map(d => parseFloat(d[col])).filter(v => !isNaN(v));
      if (vals.length > 0) {{
        vals.sort((a,b)=>a-b);
        const mid = Math.floor(vals.length / 2);
        indStat[col] = vals.length % 2 !== 0 ? vals[mid] : roundNum((vals[mid-1]+vals[mid])/2);
      }} else {{
        indStat[col] = null;
      }}
    }});
    INDUSTRY_STATS[ind] = indStat;
  }});
}}

function roundNum(val) {{ return Math.round(val * 100) / 100; }}

recalculateScores();
applyFilters();

function onRangeInput(input, valId) {{
  let text = input.value;
  if (input.id === 'maxPer' && parseFloat(input.value) >= 500) text = '不限';
  if (input.id === 'minRoe' && parseFloat(input.value) <= -100) text = '不限';
  document.getElementById(valId).textContent = text;
  updateRangeStyle(input);
}}

function updateRangeStyle(input) {{
  const min = input.min || 0;
  const max = input.max || 100;
  const pct = ((input.value - min) / (max - min)) * 100;
  input.style.background = `linear-gradient(to right, #3b82f6 0%, #3b82f6 ${{pct}}%, #1e2840 ${{pct}}%, #1e2840 100%)`;
}}

['minScore','maxPer','minRoe','w1_val','w2_val','w3_val','w4_val','w5_val'].forEach(id => {{
  const el = document.getElementById(id);
  if (el) updateRangeStyle(el);
}});

function onWeightToggle(wId) {{
  const enable = document.getElementById(`${{wId}}_enable`);
  const slider = document.getElementById(`${{wId}}_val`);
  slider.disabled = !enable.checked;
  slider.style.opacity = enable.checked ? '1' : '0.4';
  onWeightChange();
}}

function onWeightChange() {{
  updateWeightDisplay();
  if (debounceTimer) clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {{
    recalculateScores();
    applyFilters();
  }}, 150);
}}

function updateWeightDisplay() {{
  ['w1','w2','w3','w4','w5'].forEach(id => {{
    const enable = document.getElementById(`${{id}}_enable`).checked;
    const val = document.getElementById(`${{id}}_val`).value;
    document.getElementById(`${{id}}_num`).textContent = enable ? val + '%' : '關閉';
  }});
}}

function recalculateScores() {{
  const w1_on = document.getElementById('w1_enable').checked;
  const w2_on = document.getElementById('w2_enable').checked;
  const w3_on = document.getElementById('w3_enable').checked;
  const w4_on = document.getElementById('w4_enable').checked;
  const w5_on = document.getElementById('w5_enable').checked;

  const w1 = w1_on ? parseFloat(document.getElementById('w1_val').value) : 0;
  const w2 = w2_on ? parseFloat(document.getElementById('w2_val').value) : 0;
  const w3 = w3_on ? parseFloat(document.getElementById('w3_val').value) : 0;
  const w4 = w4_on ? parseFloat(document.getElementById('w4_val').value) : 0;
  const w5 = w5_on ? parseFloat(document.getElementById('w5_val').value) : 0;

  const totalW = w1 + w2 + w3 + w4 + w5;

  RAW_DATA.forEach(d => {{
    if (totalW === 0) {{
      d['總分'] = 0;
    }} else {{
      const d1 = parseFloat(d['D1_成長性']);
      const d2 = parseFloat(d['D2_獲利品質']);
      const d3 = parseFloat(d['D3_估值']);
      const d4 = parseFloat(d['D4_財務體質']);
      const d5 = parseFloat(d['D5_籌碼動能']);

      let validScore = 0;
      let validWeight = 0;
      if (!isNaN(d1)) {{ validScore += d1 * w1; validWeight += w1; }}
      if (!isNaN(d2)) {{ validScore += d2 * w2; validWeight += w2; }}
      if (!isNaN(d3)) {{ validScore += d3 * w3; validWeight += w3; }}
      if (!isNaN(d4)) {{ validScore += d4 * w4; validWeight += w4; }}
      if (!isNaN(d5)) {{ validScore += d5 * w5; validWeight += w5; }}

      if (validWeight > 0) {{
        d['總分'] = Math.round((validScore / validWeight) * 10) / 10;
      }} else {{
        d['總分'] = 50.0;
      }}
    }}

    const s = d['總分'];
    if (s >= 70) d['分類'] = '核心持股';
    else if (s >= 58) d['分類'] = '觀察名單';
    else if (s >= 45) d['分類'] = '轉機標的';
    else d['分類'] = '淘汰';
  }});

  const sorted = [...RAW_DATA].sort((a,b) => (b['總分']||0) - (a['總分']||0));
  sorted.forEach((d, idx) => {{ d['評分排名'] = idx + 1; }});
}}

function onFilterChange() {{
  applyFilters();
}}

function applyFilters() {{
  const search = document.getElementById('searchInput').value.trim().toLowerCase();
  const ind = document.getElementById('industrySelect').value;
  const minScore = parseFloat(document.getElementById('minScore').value) || 0;
  const maxPer   = parseFloat(document.getElementById('maxPer').value);
  const minRoe   = parseFloat(document.getElementById('minRoe').value);

  const filterRev3 = document.getElementById('filterRevGrowth3Y').checked;
  const filterEps3 = document.getElementById('filterEpsGrowth3Y').checked;
  const filterRev4 = document.getElementById('filterRevGrowth').checked;
  const filterEps4 = document.getElementById('filterEpsGrowth').checked;

  const checkedCats = Array.from(document.querySelectorAll('#catFilters input:checked')).map(cb => cb.value);

  filteredData = RAW_DATA.filter(d => {{
    if (search && !String(d['代號']).toLowerCase().includes(search) && !String(d['名稱']).toLowerCase().includes(search)) return false;
    if (ind && d['產業別'] !== ind) return false;
    if (!checkedCats.includes(d['分類'])) return false;
    if ((d['總分'] || 0) < minScore) return false;
    if (maxPer < 500 && d['PER'] && parseFloat(d['PER']) > maxPer) return false;
    if (minRoe > -100 && (parseFloat(d['ROE(%)']) || -999) < minRoe) return false;

    if (filterRev3) {{
      if ((parseFloat(d['營收增23'])||0) <= 0 || (parseFloat(d['營收增24'])||0) <= 0 || (parseFloat(d['營收增25'])||0) <= 0) return false;
    }}
    if (filterEps3) {{
      if ((parseFloat(d['EPS增23'])||0) <= 0 || (parseFloat(d['EPS增24'])||0) <= 0 || (parseFloat(d['EPS增25'])||0) <= 0) return false;
    }}
    if (filterRev4) {{
      if ((parseFloat(d['營收增22'])||0) <= 0 || (parseFloat(d['營收增23'])||0) <= 0 || (parseFloat(d['營收增24'])||0) <= 0 || (parseFloat(d['營收增25'])||0) <= 0) return false;
    }}
    if (filterEps4) {{
      if ((parseFloat(d['EPS增22'])||0) <= 0 || (parseFloat(d['EPS增23'])||0) <= 0 || (parseFloat(d['EPS增24'])||0) <= 0 || (parseFloat(d['EPS增25'])||0) <= 0) return false;
    }}
    return true;
  }});

  filteredData.sort((a, b) => {{
    let va = a[sortCol], vb = b[sortCol];
    if (va == null || va === '') va = -999999;
    if (vb == null || vb === '') vb = -999999;
    if (typeof va === 'number' && typeof vb === 'number') {{
      return sortDir === 'desc' ? vb - va : va - vb;
    }}
    return sortDir === 'desc' ? String(vb).localeCompare(String(va)) : String(va).localeCompare(String(vb));
  }});

  currentPage = 1;
  updateKPIs();
  updateCounts();
  renderTable();
  renderCharts();
}}

function updateCounts() {{
  ['核心持股','觀察名單','轉機標的','淘汰'].forEach(cat => {{
    const el = document.getElementById('cnt-' + cat);
    if (el) el.textContent = RAW_DATA.filter(d => d['分類'] === cat).length;
  }});
}}

function updateKPIs() {{
  document.getElementById('kpiTotal').textContent = filteredData.length;
  document.getElementById('kpiCore').textContent  = filteredData.filter(d => d['分類'] === '核心持股').length;
  document.getElementById('kpiWatch').textContent = filteredData.filter(d => d['分類'] === '觀察名單').length;
  const scores = filteredData.map(d => d['總分']).filter(s => s != null);
  document.getElementById('kpiAvg').textContent = scores.length ? (scores.reduce((a,b)=>a+b,0)/scores.length).toFixed(1) : '-';

  const top10 = filteredData.slice(0, 10);
  const sectorCounts = {{}};
  top10.forEach(d => {{ if(d['產業別']) sectorCounts[d['產業別']] = (sectorCounts[d['產業別']] || 0) + 1; }});
  const topSector = Object.entries(sectorCounts).sort((a,b) => b[1]-a[1])[0];
  document.getElementById('kpiTopSector').textContent = (topSector && topSector[0]) ? topSector[0].replace('業','') : '-';

  const hb = document.getElementById('headerBadges');
  hb.innerHTML = `
    <span class="badge badge-green">核心 ${{filteredData.filter(d=>d['分類']==='核心持股').length}} 檔</span>
    <span class="badge badge-yellow">觀察 ${{filteredData.filter(d=>d['分類']==='觀察名單').length}} 檔</span>
    <span class="badge badge-blue">轉機 ${{filteredData.filter(d=>d['分類']==='轉機標的').length}} 檔</span>
    <span class="badge badge-gray">淘汰 ${{filteredData.filter(d=>d['分類']==='淘汰').length}} 檔</span>
  `;
}}

function switchTableView(mode) {{
  activeViewMode = mode;
  document.querySelectorAll('.view-tab-btn').forEach(btn => btn.classList.remove('active'));
  document.getElementById('vt-' + mode).classList.add('active');
  renderTable();
}}

function getTableColumns() {{
  if (activeViewMode === 'growth') {{
    return [
      {{ key:'評分排名', label:'排名' }}, {{ key:'代號', label:'代號' }}, {{ key:'名稱', label:'名稱' }},
      {{ key:'產業別', label:'產業' }}, {{ key:'成交價', label:'成交價(元)' }}, {{ key:'分類', label:'分類' }}, {{ key:'總分', label:'總分' }},
      {{ key:'PEG(本益成長比)', label:'3年PEG' }}, {{ key:'EPS成長(%)', label:'EPS成長%' }},
      {{ key:'單月營收年增(%)', label:'單月營收年增%' }}, {{ key:'累月營收年增(%)', label:'累月營收年增%' }},
      {{ key:'EPS增25', label:'2025 EPS增%' }}, {{ key:'EPS增24', label:'2024 EPS增%' }}, {{ key:'EPS增23', label:'2023 EPS增%' }},
      {{ key:'D1_成長性', label:'D1成長分' }}
    ];
  }} else if (activeViewMode === 'valuation') {{
    return [
      {{ key:'評分排名', label:'排名' }}, {{ key:'代號', label:'代號' }}, {{ key:'名稱', label:'名稱' }},
      {{ key:'產業別', label:'產業' }}, {{ key:'成交價', label:'成交價(元)' }}, {{ key:'成交張數', label:'成交張數' }},
      {{ key:'分類', label:'分類' }}, {{ key:'總分', label:'總分' }},
      {{ key:'PER', label:'本益比 (PER)' }}, {{ key:'PEG(本益成長比)', label:'PEG (本益成長比)' }},
      {{ key:'PBR', label:'股價淨值比' }}, {{ key:'殖利率(%)', label:'現金殖利率%' }},
      {{ key:'毛利率(%)', label:'毛利率%' }}, {{ key:'營業利益率(%)', label:'營益率%' }}, {{ key:'ROE(%)', label:'ROE%' }},
      {{ key:'D3_估值', label:'D3估值分' }}
    ];
  }} else if (activeViewMode === 'scores') {{
    return [
      {{ key:'評分排名', label:'排名' }}, {{ key:'代號', label:'代號' }}, {{ key:'名稱', label:'名稱' }},
      {{ key:'產業別', label:'產業' }}, {{ key:'成交價', label:'成交價(元)' }}, {{ key:'分類', label:'分類' }}, {{ key:'總分', label:'總分' }},
      {{ key:'D1_成長性', label:'D1成長' }}, {{ key:'D2_獲利品質', label:'D2品質' }},
      {{ key:'D3_估值', label:'D3估值' }}, {{ key:'D4_財務體質', label:'D4體質' }}, {{ key:'D5_籌碼動能', label:'D5籌碼' }},
      {{ key:'PER', label:'PER' }}, {{ key:'PEG(本益成長比)', label:'PEG' }}, {{ key:'殖利率(%)', label:'殖利率%' }}
    ];
  }}
  
  return [
    {{ key:'評分排名', label:'排名' }}, {{ key:'代號', label:'代號' }}, {{ key:'名稱', label:'名稱' }},
    {{ key:'產業別', label:'產業' }}, {{ key:'成交價', label:'成交價(元)' }}, {{ key:'成交張數', label:'成交張數' }},
    {{ key:'分類', label:'分類' }}, {{ key:'總分', label:'總分' }},
    {{ key:'PER', label:'本益比' }}, {{ key:'PEG(本益成長比)', label:'3年PEG' }}, {{ key:'殖利率(%)', label:'殖利率%' }},
    {{ key:'毛利率(%)', label:'毛利率%' }}, {{ key:'營業利益率(%)', label:'營益率%' }}, {{ key:'ROE(%)', label:'ROE%' }},
    {{ key:'EPS成長(%)', label:'EPS成長%' }}, {{ key:'單月營收年增(%)', label:'單月營收年增%' }},
    {{ key:'EPS增25', label:'2025 EPS增%' }}, {{ key:'營收增25', label:'2025 營收增%' }},
    {{ key:'D1_成長性', label:'D1成長' }}, {{ key:'D2_獲利品質', label:'D2品質' }}, {{ key:'D3_估值', label:'D3估值' }},
    {{ key:'D4_財務體質', label:'D4體質' }}, {{ key:'D5_籌碼動能', label:'D5籌碼' }}
  ];
}}

function sortTable(col) {{
  if (sortCol === col) sortDir = sortDir === 'desc' ? 'asc' : 'desc';
  else {{ sortCol = col; sortDir = 'desc'; }}
  applyFilters();
}}

function renderTable() {{
  const columns = getTableColumns();
  const thead = document.getElementById('tableHead');
  thead.innerHTML = `
    <tr>
      ${{columns.map(c => `
        <th onclick="sortTable('${{c.key}}')" data-col="${{c.key}}" class="${{sortCol===c.key ? (sortDir==='desc'?'sort-desc':'sort-asc') : ''}}">
          ${{c.label}}
        </th>
      `).join('')}}
    </tr>
  `;

  const tbody = document.getElementById('tableBody');
  const page = filteredData;
  document.getElementById('tableCount').textContent = filteredData.length;

  const scoreBarCols = ['總分','D1_成長性','D2_獲利品質','D3_估值','D4_財務體質','D5_籌碼動能'];
  const posnegCols = ['EPS成長(%)','單月營收年增(%)','累月營收年增(%)','應收帳款年增(%)','外資買超(張)','投信買超(張)','EPS增25','EPS增24','EPS增23','EPS增22','營收增25','營收增24','營收增23','營收增22'];

  tbody.innerHTML = page.map((d, i) => {{
    const globalIdx = i;
    return `
    <tr onclick="openModal(${{globalIdx}})">
      ${{columns.map(colDef => {{
        const col = colDef.key;
        const val = d[col];
        if (col === '分類') return `<td><span class="cat-pill cat-${{String(val).replace('🟢 ','').replace('🟡 ','').replace('🔵 ','').replace('⚫ ','')}}">${{val}}</span></td>`;
        if (col === '成交價') return `<td style="font-weight:700; color:#fff;">${{val != null && val !== '' ? val : '-'}}</td>`;
        if (col === '成交張數') return `<td style="color:#94a3b8;">${{val != null && val !== '' ? Number(val).toLocaleString() : '-'}}</td>`;
        if (col === 'PEG(本益成長比)') {{
          const num = parseFloat(val);
          if (!isNaN(num) && num > 0) {{
            const cls = num <= 0.75 ? 'pos' : num <= 1.25 ? 'neut' : 'neg';
            return `<td class="${{cls}}" style="font-weight:700;">${{num.toFixed(2)}}</td>`;
          }}
          return `<td class="neut">-</td>`;
        }}
        if (scoreBarCols.includes(col)) {{
          const num = parseFloat(val) || 0;
          const color = num >= 75 ? '#34d399' : num >= 60 ? '#fbbf24' : num >= 45 ? '#60a5fa' : '#6b7280';
          return `<td><div class="score-bar-wrap"><div class="score-bar-bg"><div class="score-bar" style="width:${{num}}%;background:${{color}}"></div></div><span class="score-num">${{num}}</span></div></td>`;
        }}
        if (posnegCols.includes(col)) {{
          const num = parseFloat(val) || 0;
          const cls = num > 0 ? 'pos' : num < 0 ? 'neg' : 'neut';
          const sign = num > 0 ? '+' : '';
          return `<td class="${{cls}}">${{sign}}${{val ?? '-'}}</td>`;
        }}
        return `<td>${{val ?? '-'}}</td>`;
      }}).join('')}}
    </tr>
    `;
  }}).join('');

  renderPagination();
}}

function renderPagination() {{
  const pg = document.getElementById('pagination');
  if (pg) {{
    pg.innerHTML = `<span class="page-info" style="font-size:0.85rem; font-weight:600; color:#34d399;">✨ 已為您全量顯示所有 ${{filteredData.length}} 檔個股排行榜 (免分頁)</span>`;
  }}
}}

function goPage(p) {{
  currentPage = p;
  renderTable();
  document.getElementById('mainContent').scrollTo({{ top: document.querySelector('.card:last-child').offsetTop - 100, behavior: 'smooth' }});
}}

// CHARTS
if (typeof Chart !== 'undefined') {{
  Chart.defaults.color = '#94a3b8';
  Chart.defaults.font.family = "'Inter', 'Noto Sans TC', sans-serif";
}}

function destroyChart(inst) {{ if (inst) inst.destroy(); }}

function renderCharts() {{
  if (typeof Chart === 'undefined') return;
  renderCatChart();
  renderIndustryChart();
  renderHistChart();
  renderScatterChart();
  renderRadarChart(null, '前10名均值', null);
}}

function renderCatChart() {{
  if (typeof Chart === 'undefined') return;
  destroyChart(catChartInst);
  const cats = ['核心持股','觀察名單','轉機標的','淘汰'];
  const counts = cats.map(c => filteredData.filter(d => d['分類'] === c).length);
  catChartInst = new Chart(document.getElementById('catChart'), {{
    type: 'doughnut',
    data: {{
      labels: cats,
      datasets: [{{ data: counts,
        backgroundColor: ['rgba(52,211,153,0.8)','rgba(251,191,36,0.8)','rgba(96,165,250,0.8)','rgba(107,114,128,0.5)'],
        borderColor: ['#34d399','#fbbf24','#60a5fa','#6b7280'],
        borderWidth: 2, hoverOffset: 8,
      }}]
    }},
    options: {{
      responsive:true, maintainAspectRatio:false, cutout:'65%',
      plugins: {{
        legend: {{ position:'right', labels:{{ boxWidth:10, padding:12, font:{{size:11}} }} }},
        tooltip: {{ callbacks: {{ label: ctx => ` ${{ctx.label}}: ${{ctx.parsed}} 檔` }} }}
      }}
    }}
  }});
}}

function renderIndustryChart() {{
  if (typeof Chart === 'undefined') return;
  destroyChart(industryChartInst);
  const indMap = {{}};
  filteredData.forEach(d => {{ if(d['產業別']) indMap[d['產業別']] = (indMap[d['產業別']] || 0) + 1; }});
  const sorted = Object.entries(indMap).sort((a,b)=>b[1]-a[1]).slice(0,10);
  industryChartInst = new Chart(document.getElementById('industryChart'), {{
    type:'bar',
    data:{{
      labels: sorted.map(s=>s[0]),
      datasets:[{{ data:sorted.map(s=>s[1]),
        backgroundColor:'rgba(99,179,237,0.6)', borderColor:'#63b3ed', borderWidth:1, borderRadius:4,
      }}]
    }},
    options:{{
      indexAxis:'y', responsive:true, maintainAspectRatio:false,
      plugins:{{ legend:{{display:false}}, tooltip:{{ callbacks:{{ label: ctx=>`${{ctx.parsed.x}} 檔` }} }} }},
      scales:{{
        x:{{ grid:{{color:'rgba(255,255,255,0.04)'}}, ticks:{{font:{{size:10}}}}}},
        y:{{ grid:{{display:false}}, ticks:{{font:{{size:10}}}}}}
      }}
    }}
  }});
}}

function renderHistChart() {{
  if (typeof Chart === 'undefined') return;
  destroyChart(histChartInst);
  const bins = Array.from({{length:10}},(_,i) => i*10);
  const counts = bins.map(b => filteredData.filter(d => (d['總分']||0) >= b && (d['總分']||0) < b+10).length);
  const colors = bins.map(b => b >= 70?'rgba(52,211,153,0.7)':b>=58?'rgba(251,191,36,0.7)':'rgba(96,165,250,0.5)');
  histChartInst = new Chart(document.getElementById('histChart'), {{
    type:'bar',
    data:{{
      labels:bins.map(b=>`${{b}}-${{b+10}}`),
      datasets:[{{ data:counts, backgroundColor:colors, borderRadius:4 }}]
    }},
    options:{{
      responsive:true, maintainAspectRatio:false,
      plugins:{{ legend:{{display:false}} }},
      scales:{{
        x:{{ grid:{{display:false}}, ticks:{{font:{{size:9}}}}}},
        y:{{ grid:{{color:'rgba(255,255,255,0.04)'}}, ticks:{{font:{{size:9}}}}}}
      }}
    }}
  }});
}}

function renderScatterChart() {{
  if (typeof Chart === 'undefined') return;
  destroyChart(scatterChartInst);
  const catColors = {{
    '核心持股': 'rgba(52,211,153,0.8)',
    '觀察名單': 'rgba(251,191,36,0.7)',
    '轉機標的':  'rgba(96,165,250,0.6)',
    '淘汰':     'rgba(107,114,128,0.4)',
  }};
  const catBorder = {{ '核心持股':'#34d399','觀察名單':'#fbbf24','轉機標的':'#60a5fa','淘汰':'#6b7280' }};
  const cats = ['核心持股','觀察名單','轉機標的','淘汰'];
  const datasets = cats.map(cat => {{
    const pts = filteredData.filter(d => d['分類']===cat && d['D2_獲利品質']!=null && d['D1_成長性']!=null).map(d => ({{
      x: parseFloat(d['D2_獲利品質'])||0, y: parseFloat(d['D1_成長性'])||0,
      r: Math.max(3, Math.min(10, (parseFloat(d['總分'])||0)/15)),
      label: d['名稱'], code: d['代號'],
      d1: d['D1_成長性'], d2: d['D2_獲利品質'], d3: d['D3_估值'], d4: d['D4_財務體質'], d5: d['D5_籌碼動能']
    }}));
    return {{ label: cat, data: pts, backgroundColor:catColors[cat], borderColor:catBorder[cat], borderWidth:1.5 }};
  }});
  scatterChartInst = new Chart(document.getElementById('scatterChart'), {{
    type:'bubble',
    data:{{ datasets }},
    options:{{
      responsive:true, maintainAspectRatio:false,
      plugins:{{
        legend:{{ labels:{{boxWidth:10, padding:10, font:{{size:10}}}} }},
        tooltip:{{ callbacks:{{ label: ctx => `${{ctx.raw.code}} ${{ctx.raw.label}} | D1:${{ctx.raw.d1}} D2:${{ctx.raw.d2}} (點擊開彈窗)` }} }}
      }},
      scales:{{
        x:{{ title:{{display:true,text:'D2 獲利品質',font:{{size:10}}}}, grid:{{color:'rgba(255,255,255,0.04)'}}, min:0, max:100 }},
        y:{{ title:{{display:true,text:'D1 成長性',font:{{size:10}}}},   grid:{{color:'rgba(255,255,255,0.04)'}}, min:0, max:100 }}
      }},
      onClick: (evt, elements) => {{
        if (elements.length > 0) {{
          const el = elements[0];
          const ds = scatterChartInst.data.datasets[el.datasetIndex];
          const pt = ds.data[el.index];
          openModalByCode(pt.code);
        }}
      }}
    }}
  }});
}}

function renderRadarChart(code, name, d1, d2, d3, d4, d5) {{
  if (typeof Chart === 'undefined') return;
  destroyChart(radarChartInst);
  document.getElementById('radarTitle').textContent = name || '前10名均值';

  let vals;
  if (d1 != null) {{
    vals = [d1, d2, d3, d4, d5];
  }} else {{
    const top10 = filteredData.slice(0, 10);
    vals = [
      avg(top10, 'D1_成長性'), avg(top10, 'D2_獲利品質'),
      avg(top10, 'D3_估值'),   avg(top10, 'D4_財務體質'), avg(top10, 'D5_籌碼動能')
    ];
  }}

  radarChartInst = new Chart(document.getElementById('radarChart'), {{
    type:'radar',
    data:{{
      labels:['成長性(30%)','獲利品質(25%)','估值(20%)','財務體質(15%)','籌碼動能(10%)'],
      datasets:[{{
        label: name || '前10名均值',
        data: vals,
        backgroundColor:'rgba(167,139,250,0.2)',
        borderColor:'#a78bfa', borderWidth:2,
        pointBackgroundColor:'#a78bfa', pointRadius:4,
      }}]
    }},
    options:{{
      responsive:true, maintainAspectRatio:false,
      scales:{{ r:{{
        min:0, max:100, ticks:{{stepSize:25, font:{{size:9}}}},
        grid:{{color:'rgba(255,255,255,0.08)'}},
        pointLabels:{{font:{{size:10}}}},
        angleLines:{{color:'rgba(255,255,255,0.06)'}},
      }}}},
      plugins:{{ legend:{{display:false}} }}
    }}
  }});
}}

function avg(arr, key) {{
  const vals = arr.map(d => parseFloat(d[key])).filter(v => !isNaN(v));
  return vals.length ? Math.round(vals.reduce((a,b)=>a+b,0)/vals.length*10)/10 : 0;
}}

/* ── MODAL FUNCTIONS ── */
function openModalByCode(code) {{
  const idx = filteredData.findIndex(d => String(d['代號']) === String(code));
  if (idx !== -1) openModal(idx);
}}

function openModal(idx) {{
  if (idx < 0 || idx >= filteredData.length) return;
  currentModalIndex = idx;
  const d = filteredData[idx];

  renderRadarChart(d['代號'], d['名稱'], d['D1_成長性']||0, d['D2_獲利品質']||0, d['D3_估值']||0, d['D4_財務體質']||0, d['D5_籌碼動能']||0);

  document.getElementById('modalStockName').textContent = d['名稱'] || '--';
  document.getElementById('modalStockCode').textContent = (d['代號'] ? d['代號'] + '.TW' : '--');
  document.getElementById('modalStockScore').textContent = d['總分'] != null ? d['總分'] : '--';
  
  const cat = d['分類'] || '淘汰';
  const catBadge = document.getElementById('modalStockCat');
  catBadge.textContent = cat;
  catBadge.className = 'badge ' + (cat==='核心持股'?'badge-green':cat==='觀察名單'?'badge-yellow':cat==='轉機標的'?'badge-blue':'badge-gray');
  
  document.getElementById('modalStockInd').textContent = (d['產業別'] || '全產業') + (d['成交價'] ? ` | 股價: $${{d['成交價']}}` : '');
  document.getElementById('modalNavInfo').textContent = `${{idx + 1}} / ${{filteredData.length}}`;

  renderModalDiagnostics(d);
  renderExternalLinks(d['代號'], d['名稱']);
  renderModalTrendChart(d);
  renderIndustryCompare(d);
  renderIndicatorGrid(d);

  const modal = document.getElementById('stockModal');
  modal.classList.add('active');
}}

function closeModal() {{
  const modal = document.getElementById('stockModal');
  modal.classList.remove('active');
}}

function prevStock() {{
  if (currentModalIndex > 0) openModal(currentModalIndex - 1);
}}

function nextStock() {{
  if (currentModalIndex < filteredData.length - 1) openModal(currentModalIndex + 1);
}}

function renderModalDiagnostics(d) {{
  const container = document.getElementById('modalDiagnostics');
  let tags = [];

  const d1 = parseFloat(d['D1_成長性'])||0;
  const d2 = parseFloat(d['D2_獲利品質'])||0;
  const d3 = parseFloat(d['D3_估值'])||0;
  const d4 = parseFloat(d['D4_財務體質'])||0;
  const d5 = parseFloat(d['D5_籌碼動能'])||0;
  const peg = parseFloat(d['PEG(本益成長比)']);

  if (!isNaN(peg) && peg > 0) {{
    if (peg <= 0.75) tags.push({{ text: `🔥 3年PEG極具吸引力 (PEG: ${{peg}})`, type: 'highlight' }});
    else if (peg <= 1.25) tags.push({{ text: `🟢 3年PEG估值合理 (PEG: ${{peg}})`, type: 'pos' }});
    else if (peg > 1.5) tags.push({{ text: `🔴 3年PEG估值偏高 (PEG: ${{peg}})`, type: 'neg' }});
  }}

  if (d1 >= 70) tags.push({{ text: '🟢 成長暴發力強 (D1: ' + d1 + ')', type: 'pos' }});
  else if (d1 < 45) tags.push({{ text: '⚠️ 成長動能受限 (D1: ' + d1 + ')', type: 'neg' }});

  if (d2 >= 70) tags.push({{ text: '🟢 獲利品質優異 (D2: ' + d2 + ')', type: 'pos' }});
  else if (d2 < 50) tags.push({{ text: '⚠️ 獲利結構脆弱 (D2: ' + d2 + ')', type: 'neg' }});

  if (d3 >= 70) tags.push({{ text: '🟢 估值具吸引力 (D3: ' + d3 + ')', type: 'pos' }});
  else if (d3 < 40) tags.push({{ text: '🔴 股價估值偏高 (D3: ' + d3 + ')', type: 'neg' }});

  if (d4 >= 70) tags.push({{ text: '🟢 財務結構穩健 (D4: ' + d4 + ')', type: 'pos' }});
  else if (d4 < 50) tags.push({{ text: '⚠️ 現金流/償債風險 (D4: ' + d4 + ')', type: 'neg' }});

  if (d5 >= 65) tags.push({{ text: '🟢 法人籌碼集結 (D5: ' + d5 + ')', type: 'pos' }});

  if (d['EPS增22'] > 0 && d['EPS增23'] > 0 && d['EPS增24'] > 0 && d['EPS增25'] > 0) {{
    tags.push({{ text: '🔥 近 4 年 EPS 連續正成長', type: 'highlight' }});
  }}
  if (d['營收增22'] > 0 && d['營收增23'] > 0 && d['營收增24'] > 0 && d['營收增25'] > 0) {{
    tags.push({{ text: '🚀 近 4 年營收連續正成長', type: 'highlight' }});
  }}

  if (tags.length === 0) {{
    tags.push({{ text: 'ℹ️ 綜合指標維持中立評價', type: 'neut' }});
  }}

  container.innerHTML = tags.map(t => `<span class="diag-tag diag-${{t.type}}">${{t.text}}</span>`).join('');
}}

function renderExternalLinks(code, name) {{
  const container = document.getElementById('modalExternalLinks');
  const links = [
    {{ title: 'Goodinfo 股市', url: `https://goodinfo.tw/tw/StockDetail.asp?STOCK_ID=${{code}}`, icon: '📊' }},
    {{ title: 'Yahoo 股市', url: `https://tw.stock.yahoo.com/quote/${{code}}.TW`, icon: '📈' }},
    {{ title: '財報狗研報', url: `https://statementdog.com/analysis/tpe/${{code}}`, icon: '🐶' }},
    {{ title: 'CMoney 討論區', url: `https://www.cmoney.tw/forum/stock/${{code}}`, icon: '💡' }}
  ];
  container.innerHTML = links.map(l => `
    <a href="${{l.url}}" target="_blank" rel="noopener noreferrer" class="ext-link-btn">
      <span>${{l.icon}}</span> ${{l.title}}
    </a>
  `).join('');
}}

function renderModalTrendChart(d) {{
  if (typeof Chart === 'undefined') return;
  destroyChart(modalTrendChartInst);
  const labels = ['2022年', '2023年', '2024年', '2025年'];
  const epsData = [parseFloat(d['EPS增22'])||0, parseFloat(d['EPS增23'])||0, parseFloat(d['EPS增24'])||0, parseFloat(d['EPS增25'])||0];
  const revData = [parseFloat(d['營收增22'])||0, parseFloat(d['營收增23'])||0, parseFloat(d['營收增24'])||0, parseFloat(d['營收增25'])||0];

  const ctx = document.getElementById('modalTrendChart').getContext('2d');
  modalTrendChartInst = new Chart(ctx, {{
    type: 'bar',
    data: {{
      labels: labels,
      datasets: [
        {{
          label: 'EPS 成長率 (%)',
          data: epsData,
          backgroundColor: 'rgba(96,165,250,0.6)',
          borderColor: '#60a5fa',
          borderWidth: 1.5,
          borderRadius: 4,
          yAxisID: 'y'
        }},
        {{
          label: '營收年增率 (%)',
          data: revData,
          type: 'line',
          borderColor: '#34d399',
          backgroundColor: 'rgba(52,211,153,0.1)',
          borderWidth: 2.5,
          pointRadius: 4,
          pointBackgroundColor: '#34d399',
          fill: true,
          tension: 0.3,
          yAxisID: 'y'
        }}
      ]
    }},
    options: {{
      responsive: true,
      maintainAspectRatio: false,
      interaction: {{ mode: 'index', intersect: false }},
      plugins: {{
        legend: {{ labels: {{ color: '#f0f4ff', font: {{ size: 11 }} }} }},
        tooltip: {{ callbacks: {{ label: ctx => ` ${{ctx.dataset.label}}: ${{ctx.parsed.y > 0 ? '+' : ''}}${{ctx.parsed.y}}%` }} }}
      }},
      scales: {{
        x: {{ grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: '#94a3b8' }} }},
        y: {{ grid: {{ color: 'rgba(255,255,255,0.05)' }}, ticks: {{ color: '#94a3b8', callback: v => v + '%' }} }}
      }}
    }}
  }});
}}

function renderIndustryCompare(d) {{
  const container = document.getElementById('modalIndustryCompare');
  const ind = d['產業別'];
  const indData = INDUSTRY_STATS[ind] || {{}};

  const metrics = [
    {{ key: 'PEG(本益成長比)', name: '3年PEG (本益成長比)', unit: '', higherBetter: false }},
    {{ key: 'ROE(%)', name: 'ROE (淨值報酬率)', unit: '%', higherBetter: true }},
    {{ key: 'PER', name: '本益比 (PER)', unit: '倍', higherBetter: false }},
    {{ key: 'PBR', name: '股價淨值比 (PBR)', unit: '倍', higherBetter: false }},
    {{ key: '毛利率(%)', name: '毛利率', unit: '%', higherBetter: true }},
    {{ key: '殖利率(%)', name: '現金殖利率', unit: '%', higherBetter: true }}
  ];

  let html = '';
  metrics.forEach(m => {{
    const val = d[m.key];
    const indVal = indData[m.key];
    if (val != null && val !== '' && indVal != null) {{
      const numVal = parseFloat(val);
      const diff = Math.round((numVal - indVal) * 100) / 100;
      const isGood = m.higherBetter ? diff >= 0 : diff <= 0;
      const cls = isGood ? 'pos' : 'neg';
      const icon = isGood ? '🟢' : '🔴';
      const sign = diff > 0 ? '+' : '';
      html += `
        <div class="cmp-card">
          <div class="cmp-name">${{m.name}}</div>
          <div class="cmp-vals">
            <span class="cmp-stock">${{numVal}}${{m.unit}}</span>
            <span class="cmp-ind">同業中位 ${{indVal}}${{m.unit}}</span>
          </div>
          <div class="cmp-diff ${{cls}}">${{icon}} ${{sign}}${{diff}}${{m.unit}}</div>
        </div>
      `;
    }}
  }});
  container.innerHTML = html || '<div class="no-data">無同業對比數據 (可於左側上傳全量數據庫)</div>';
}}

function renderIndicatorGrid(d) {{
  const container = document.getElementById('modalIndicatorGrid');
  const fields = [
    {{ label: '成交價', val: d['成交價'], unit: '元' }},
    {{ label: '成交張數', val: d['成交張數'], unit: '張' }},
    {{ label: '3年PEG', val: d['PEG(本益成長比)'], unit: '' }},
    {{ label: 'PER', val: d['PER'], unit: '倍' }},
    {{ label: 'PBR', val: d['PBR'], unit: '倍' }},
    {{ label: 'ROE', val: d['ROE(%)'], unit: '%' }},
    {{ label: '毛利率', val: d['毛利率(%)'], unit: '%' }},
    {{ label: '營業利益率', val: d['營業利益率(%)'], unit: '%' }},
    {{ label: '淨利率', val: d['淨利率(%)'], unit: '%' }},
    {{ label: '速動比率', val: d['速動比(%)'], unit: '%' }},
    {{ label: '現金流量比', val: d['現金流量(%)'], unit: '%' }},
    {{ label: '存貨週轉率', val: d['存貨週轉率'], unit: '次' }},
    {{ label: '每股FCF', val: d['每股FCF(元)'], unit: '元' }},
    {{ label: '應收帳款年增', val: d['應收帳款年增(%)'], unit: '%' }},
    {{ label: '外資買超', val: d['外資買超(張)'], unit: '張' }},
    {{ label: '投信買超', val: d['投信買超(張)'], unit: '張' }},
    {{ label: '外資持股比', val: d['外資持股(%)'], unit: '%' }},
    {{ label: '殖利率', val: d['殖利率(%)'], unit: '%' }}
  ];
  container.innerHTML = fields.map(f => `
    <div class="ind-item">
      <span class="ind-lbl">${{f.label}}</span>
      <span class="ind-val">${{f.val != null && f.val !== '' ? f.val + f.unit : '-'}}</span>
    </div>
  `).join('');
}}

function resetFilters() {{
  document.getElementById('searchInput').value = '';
  document.getElementById('industrySelect').value = '';
  document.getElementById('minScore').value = 0;
  document.getElementById('maxPer').value = 500;
  document.getElementById('minRoe').value = -100;
  document.getElementById('minScoreVal').textContent = '0';
  document.getElementById('maxPerVal').textContent = '不限';
  document.getElementById('minRoeVal').textContent = '不限';
  ['minScore','maxPer','minRoe'].forEach(id => updateRangeStyle(document.getElementById(id)));
  
  document.getElementById('filterRevGrowth3Y').checked = false;
  document.getElementById('filterEpsGrowth3Y').checked = false;
  document.getElementById('filterRevGrowth').checked = false;
  document.getElementById('filterEpsGrowth').checked = false;

  const defaultWeights = {{ w1: 30, w2: 25, w3: 20, w4: 15, w5: 10 }};
  Object.entries(defaultWeights).forEach(([id, val]) => {{
    const enable = document.getElementById(`${{id}}_enable`);
    const slider = document.getElementById(`${{id}}_val`);
    enable.checked = true;
    slider.disabled = false;
    slider.value = val;
    updateRangeStyle(slider);
  }});
  updateWeightDisplay();

  document.querySelectorAll('#catFilters input').forEach(cb => {{
    cb.checked = true;
  }});
  
  recalculateScores();
  applyFilters();
}}
</script>
</body>
</html>
"""

INDEX_OUTPUT = os.path.join(PARENT_DIR, 'index.html')
with open(HTML_OUTPUT, 'w', encoding='utf-8') as f:
    f.write(html)

with open(INDEX_OUTPUT, 'w', encoding='utf-8') as f:
    f.write(html)

print(f"✅ 儀表板 v7 已成功生成：{HTML_OUTPUT} 及 {INDEX_OUTPUT}")
