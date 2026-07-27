import os
import sys
import json

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

cookies_input = [
    {
        "domain": ".goodinfo.tw",
        "expirationDate": 1819423966.766898,
        "hostOnly": False,
        "httpOnly": False,
        "name": "_ga",
        "path": "/",
        "sameSite": "Lax",
        "secure": False,
        "storeId": None,
        "value": "GA1.1.1111279064.1784388955"
    },
    {
        "domain": "goodinfo.tw",
        "expirationDate": 1785468764,
        "hostOnly": True,
        "httpOnly": False,
        "name": "SCREEN_HEIGHT",
        "path": "/",
        "sameSite": "Lax",
        "secure": False,
        "storeId": None,
        "value": "849"
    },
    {
        "domain": "goodinfo.tw",
        "expirationDate": 1816395298,
        "hostOnly": True,
        "httpOnly": False,
        "name": "TW_STOCK_BROWSE_LIST",
        "path": "/",
        "sameSite": "Lax",
        "secure": False,
        "storeId": None,
        "value": "3555%7C2451"
    },
    {
        "domain": "goodinfo.tw",
        "expirationDate": 1784864265,
        "hostOnly": True,
        "httpOnly": False,
        "name": "Anymind_Vignette",
        "path": "/",
        "sameSite": "Lax",
        "secure": False,
        "storeId": None,
        "value": "0%7C-1"
    },
    {
        "domain": ".goodinfo.tw",
        "expirationDate": 1819423966.766462,
        "hostOnly": False,
        "httpOnly": False,
        "name": "_ga_0LP5MLQS7E",
        "path": "/",
        "sameSite": "Lax",
        "secure": False,
        "storeId": None,
        "value": "GS2.1.s1784863966$o4$g0$t1784863966$j60$l0$h0"
    },
    {
        "domain": "goodinfo.tw",
        "expirationDate": 1816399962.735995,
        "hostOnly": True,
        "httpOnly": False,
        "name": "CLIENT%5FID",
        "path": "/",
        "sameSite": "Lax",
        "secure": False,
        "storeId": None,
        "value": "20260718233550750%5F172%2E68%2E106%2E133"
    },
    {
        "domain": "goodinfo.tw",
        "expirationDate": 1816399970,
        "hostOnly": True,
        "httpOnly": False,
        "name": "CLIENT_KEY",
        "path": "/",
        "sameSite": "Lax",
        "secure": False,
        "storeId": None,
        "value": "4.8%7C38146.6729029883%7C47035.5617918771%7C-480%7C46227.48113542824%7C46227.42761716435%7C16%7C36.17875008378178"
    },
    {
        "domain": "goodinfo.tw",
        "expirationDate": 1785468764,
        "hostOnly": True,
        "httpOnly": False,
        "name": "IS_TOUCH_DEVICE",
        "path": "/",
        "sameSite": "Lax",
        "secure": False,
        "storeId": None,
        "value": "F"
    },
    {
        "domain": "goodinfo.tw",
        "expirationDate": 1815924956.170845,
        "hostOnly": True,
        "httpOnly": False,
        "name": "LOGIN",
        "path": "/",
        "sameSite": "Lax",
        "secure": False,
        "storeId": None,
        "value": "EMAIL=chuangkun69%40gmail%2Ecom&USER%5FNM=Kun+Chuang&ACCOUNT%5FID=105671155355167020374&ACCOUNT%5FVENDOR=Google&NO%5FEXPIRE=T"
    },
    {
        "domain": "goodinfo.tw",
        "expirationDate": 1785468764,
        "hostOnly": True,
        "httpOnly": False,
        "name": "SCREEN_WIDTH",
        "path": "/",
        "sameSite": "Lax",
        "secure": False,
        "storeId": None,
        "value": "1358"
    },
    {
        "domain": "goodinfo.tw",
        "expirationDate": 1785468764,
        "hostOnly": True,
        "httpOnly": False,
        "name": "WIN_INNER_WIDTH",
        "path": "/",
        "sameSite": "Lax",
        "secure": False,
        "storeId": None,
        "value": "1358"
    }
]

playwright_cookies = []
for c in cookies_input:
    cookie_entry = {
        "name": c["name"],
        "value": c["value"],
        "domain": c["domain"],
        "path": c["path"],
        "expires": c["expirationDate"],
        "httpOnly": c["httpOnly"],
        "secure": c["secure"],
        "sameSite": "Lax"
    }
    playwright_cookies.append(cookie_entry)

script_dir = os.path.dirname(os.path.abspath(__file__))
session_path = os.path.join(script_dir, "goodinfo_session.json")

session_data = {
    "cookies": playwright_cookies,
    "origins": []
}

with open(session_path, "w", encoding="utf-8") as f:
    json.dump(session_data, f, indent=4)

print(f"✅ 已成功將 11 個登入 Cookie 轉譯寫入至 {session_path}")
