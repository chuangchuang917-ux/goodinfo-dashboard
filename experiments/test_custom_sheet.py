import os, sys, time
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=['--disable-blink-features=AutomationControlled'])
    session = 'goodinfo_crawler/goodinfo_session.json'
    context = browser.new_context(storage_state=session)
    page = context.new_page()
    
    url = 'https://goodinfo.tw/tw/StockList.asp'
    print('Navigating to:', url)
    page.goto(url, wait_until='domcontentloaded', timeout=30000)
    page.wait_for_selector('select#selSHEET', timeout=15000)
    
    print('Selecting 自訂欄位_陳喬泓選股...')
    page.locator('select#selSHEET').select_option(value='自訂欄位_陳喬泓選股')
    time.sleep(4)
    
    headers = page.eval_on_selector_all('table#tblStockList thead th', 'ths => ths.map(t => t.innerText.trim())')
    print('Headers count after selecting selSHEET:', len(headers))
    print('Headers:', headers[:15])
    
    print('Selecting 全部顯示...')
    page.locator('select#selRANK').select_option(label='全部顯示')
    time.sleep(8)
    
    rows_cnt = page.eval_on_selector_all('table#tblStockList tbody tr', 'trs => trs.length')
    print('Total rows count loaded:', rows_cnt)
    
    # Download XLS
    with page.expect_download(timeout=30000) as download_info:
        page.locator('select.sel_opt_black').last.select_option(label='匯出XLS')
    download = download_info.value
    download.save_as('Report.xls')
    print('✅ Downloaded Report.xls size:', os.path.getsize('Report.xls'))
    
    browser.close()
