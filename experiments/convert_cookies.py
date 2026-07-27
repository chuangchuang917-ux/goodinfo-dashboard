import json
import os

def convert():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    raw_path = os.path.join(script_dir, "raw_pasted_cookies.json")
    out_path = os.path.join(script_dir, "goodinfo_session.json")
    
    with open(raw_path, "r", encoding="utf-8") as f:
        raw_cookies = json.load(f)
        
    playwright_cookies = []
    for c in raw_cookies:
        samesite = c.get("sameSite", "Lax")
        if samesite is None or samesite == "no_restriction":
            samesite = "Lax"
        else:
            # Capitalize to match Playwright standards (e.g. Lax, None, Strict)
            samesite = str(samesite).capitalize()
            if samesite not in ["Lax", "Strict", "None"]:
                samesite = "Lax"
            
        cookie = {
            "name": c["name"],
            "value": c["value"],
            "domain": c["domain"],
            "path": c["path"],
            "httpOnly": c.get("httpOnly", False),
            "secure": c.get("secure", False),
            "sameSite": samesite
        }
        
        if "expirationDate" in c and c["expirationDate"] is not None:
            cookie["expires"] = float(c["expirationDate"])
            
        playwright_cookies.append(cookie)
        
    session_data = {"cookies": playwright_cookies, "origins": []}
    
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(session_data, f, indent=4)
        
    print(f"Successfully converted and saved {len(playwright_cookies)} cookies to {out_path}")

if __name__ == "__main__":
    convert()
