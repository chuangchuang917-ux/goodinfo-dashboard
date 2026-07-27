import os
import sys
import json
import shutil
import sqlite3
import base64
import subprocess
from ctypes import windll, byref, Structure, POINTER, c_char, c_buffer
from ctypes.wintypes import DWORD

# Windows DPAPI structures
class DATA_BLOB(Structure):
    _fields_ = [("cbData", DWORD), ("pbData", POINTER(c_char))]

def dpapi_decrypt(encrypted_bytes):
    in_blob = DATA_BLOB(len(encrypted_bytes), c_buffer(encrypted_bytes))
    out_blob = DATA_BLOB()
    if windll.crypt32.CryptUnprotectData(byref(in_blob), None, None, None, None, 1, byref(out_blob)):
        decrypted = bytes(out_blob.pbData[:out_blob.cbData])
        return decrypted
    else:
        raise Exception("DPAPI decryption failed")

def get_chrome_key():
    local_state_path = os.path.join(os.environ['USERPROFILE'], r'AppData\Local\Google\Chrome\User Data\Local State')
    if not os.path.exists(local_state_path):
        raise FileNotFoundError("Chrome Local State file not found.")
        
    with open(local_state_path, 'r', encoding='utf-8') as f:
        local_state = json.load(f)
        
    encrypted_key = base64.b64decode(local_state['os_crypt']['encrypted_key'])
    encrypted_key = encrypted_key[5:]
    key = dpapi_decrypt(encrypted_key)
    return key

def decrypt_cookie(encrypted_val, key):
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        prefix = encrypted_val[:3]
        if prefix in [b'v10', b'v11', b'v20']:
            iv = encrypted_val[3:15]
            ciphertext = encrypted_val[15:]
            aesgcm = AESGCM(key)
            decrypted = aesgcm.decrypt(iv, ciphertext, None)
            return decrypted.decode('utf-8', errors='ignore')
    except Exception as e:
        pass
    return None

def copy_chrome_db(src_path, dst_path):
    """Bypasses active Chrome locks using cmd /c copy."""
    cmd = f'cmd /c copy /y "{src_path}" "{dst_path}"'
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=True)

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.dirname(script_dir)
    data_dir = os.path.join(base_dir, "data")
    os.makedirs(data_dir, exist_ok=True)
    session_path = os.path.join(data_dir, "goodinfo_session.json")
    
    try:
        key = get_chrome_key()
        user_data_dir = os.path.join(os.environ['USERPROFILE'], r'AppData\Local\Google\Chrome\User Data')
        
        cookie_files = []
        for root, dirs, files in os.walk(user_data_dir):
            if 'Cookies' in files and (root.endswith('Network') or 'Storage' not in root):
                cookie_files.append(os.path.join(root, 'Cookies'))
                
        print(f"Found {len(cookie_files)} Chrome profile cookies files:")
        for cf in cookie_files:
            print(f"  - {cf}")
            
        target_cookies = []
        chosen_profile = None
        
        for cf in cookie_files:
            temp_db = os.path.join(script_dir, f"temp_cookies_scan_{os.getpid()}.db")
            try:
                copy_chrome_db(cf, temp_db)
                if not os.path.exists(temp_db):
                    continue
                    
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                cursor.execute("SELECT host_key, name, path, expires_utc, is_secure, is_httponly, encrypted_value, samesite FROM cookies WHERE host_key LIKE '%goodinfo.tw%'")
                rows = cursor.fetchall()
                conn.close()
                
                if rows:
                    profile_name = os.path.basename(os.path.dirname(os.path.dirname(cf)))
                    print(f"👉 Found {len(rows)} goodinfo.tw cookies in profile: {profile_name}")
                    
                    for host_key, name, path, expires_utc, is_secure, is_httponly, encrypted_val, samesite in rows:
                        decrypted_val = decrypt_cookie(encrypted_val, key)
                        if decrypted_val:
                            expires = None
                            if expires_utc > 0:
                                expires = (expires_utc / 1000000) - 11644473600
                                
                            samesite_map = {-1: "Lax", 0: "None", 1: "Lax", 2: "Strict"}
                            samesite_str = samesite_map.get(samesite, "Lax")
                            
                            cookie = {
                                "name": name,
                                "value": decrypted_val,
                                "domain": host_key,
                                "path": path,
                                "httpOnly": bool(is_httponly),
                                "secure": bool(is_secure),
                                "sameSite": samesite_str
                            }
                            if expires:
                                cookie["expires"] = expires
                            target_cookies.append(cookie)
                    if target_cookies:
                        chosen_profile = cf
                        break
            except Exception as scan_err:
                print(f"Error scanning {cf}: {scan_err}")
            finally:
                if os.path.exists(temp_db):
                    try: os.remove(temp_db)
                    except Exception: pass
                    
        if not target_cookies:
            print("⚠️ No goodinfo.tw cookies found in any Chrome profile. Please make sure you are logged in to Goodinfo on Chrome.")
            return
            
        session_data = {"cookies": target_cookies, "origins": []}
        with open(session_path, "w", encoding="utf-8") as f:
            json.dump(session_data, f, indent=4)
            
        print(f"\n✅ Success! Decrypted and saved {len(target_cookies)} cookies from profile '{os.path.basename(os.path.dirname(os.path.dirname(chosen_profile)))}' to {session_path}")
        
    except Exception as e:
        print(f"❌ Error extracting Chrome cookies: {e}")

if __name__ == "__main__":
    main()
