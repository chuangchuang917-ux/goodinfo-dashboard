import sys, os, time
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright

session_path = 'goodinfo_crawler/goodinfo_session.json'
setting_url = 'https://goodinfo.tw/tw/PersonalSetting.asp?RPT_CAT=MY_FIELD'
extra = ['負債', '年度最高', '近期最高', '年高', '負債比']

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(storage_state=session_path, user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64)')
    page = ctx.new_page()
    page.on('dialog', lambda d: d.accept())
    page.goto(setting_url, wait_until='domcontentloaded', timeout=60000)
    time.sleep(5)
    try:
        page.locator("td:has-text('陳喬泓選股')").first.click(force=True)
        time.sleep(3)
    except Exception as e:
        print(f'group click: {e}')

    for term in extra:
        print(f'\n=== [{term}] ===')
        try:
            page.locator('#btnFieldSearchItem').click(force=True)
            time.sleep(0.5)
            page.locator('#edtSearchMyFields').fill(term)
            page.locator("button:has-text('搜尋')").click(force=True)
            time.sleep(2.5)
            btns = page.locator('#txtFieldSearchList button').all()
            for b in btns[:10]:
                print(f'  [btn] {b.inner_text().strip()}')
            opts = page.locator('#txtFieldSearchList option').all()
            shown = 0
            for o in opts:
                t = o.inner_text().strip()
                v = o.get_attribute('value') or ''
                if t and '選項' not in t and '═' not in t and '─' not in t:
                    print(f'  [opt] {t} => {v[:70]}')
                    shown += 1
                    if shown >= 8:
                        break
        except Exception as e:
            print(f'  Error: {e}')
    browser.close()
