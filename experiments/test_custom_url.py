import os, sys, time
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--disable-blink-features=AutomationControlled'])
    session = 'goodinfo_crawler/goodinfo_session.json'
    context = browser.new_context(storage_state=session)
    page = context.new_page()
    
    url = 'https://goodinfo.tw/tw/StockList.asp?MARKET_CAT=%E8%87%AA%E8%A8%82%E6%AC%84%E4%BD%8D&INDUSTRY_CAT=%E8%87%AA%E8%A8%82%E6%AC%84%E4%BD%8D_%E9%99%B3%E5%96%ac%E6%B3%93%E9%81%B8%E8%82%A1%40%40%E8%87%AA%E8%A8%82%E6%AC%84%E4%BD%8D%40%40%E8%87%AA%E8%A8%82%E6%AC%84%E4%BD%8D_%E9%99%B3%E5%96%ac%E6%B3%93%E9%81%B8%E8%82%A1'
    print('Navigating to custom column URL...')
    page.goto(url, wait_until='domcontentloaded', timeout=30000)
    time.sleep(3)
    
    headers = page.eval_on_selector_all('table#tblStockList thead th', 'ths => ths.map(t => t.innerText.replace(/\\s+/g, ""))')
    print('Custom URL Headers count:', len(headers))
    print('Headers sample:', headers[:15])
    browser.close()
