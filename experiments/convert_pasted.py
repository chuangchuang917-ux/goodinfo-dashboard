import sys, json
sys.stdout.reconfigure(encoding='utf-8')

with open('goodinfo_crawler/raw_pasted_cookies.json', 'r', encoding='utf-8') as f:
    raw = json.load(f)

playwright_cookies = []
for c in raw:
    domain = c['domain']
    cookie = {
        'name': c['name'],
        'value': c['value'],
        'domain': domain,
        'path': c.get('path', '/'),
        'httpOnly': bool(c.get('httpOnly', False)),
        'secure': bool(c.get('secure', False)),
        'sameSite': 'Lax',
    }
    exp = c.get('expirationDate')
    if exp:
        cookie['expires'] = int(exp)
    playwright_cookies.append(cookie)

session_data = {'cookies': playwright_cookies, 'origins': []}
with open('goodinfo_crawler/goodinfo_session.json', 'w', encoding='utf-8') as f:
    json.dump(session_data, f, indent=4, ensure_ascii=False)

print(f'Converted {len(playwright_cookies)} cookies -> goodinfo_session.json')
for c in playwright_cookies:
    name = c['name']
    val = c['value'][:40]
    print(f'  {name} = {val}')
