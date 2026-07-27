import os
import sys
import json
import shutil
import sqlite3
import base64
from ctypes import windll, byref, Structure, POINTER, c_char, c_buffer
from ctypes.wintypes import DWORD
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class DATA_BLOB(Structure):
    _fields_ = [("cbData", DWORD), ("pbData", POINTER(c_char))]

def dpapi_decrypt(encrypted_bytes):
    in_blob = DATA_BLOB(len(encrypted_bytes), c_buffer(encrypted_bytes))
    out_blob = DATA_BLOB()
    if windll.crypt32.CryptUnprotectData(byref(in_blob), None, None, None, None, 1, byref(out_blob)):
        return bytes(out_blob.pbData[:out_blob.cbData])
    else:
        raise Exception("DPAPI failed")

def main():
    try:
        local_state_path = os.path.join(os.environ['USERPROFILE'], r'AppData\Local\Google\Chrome\User Data\Local State')
        with open(local_state_path, 'r', encoding='utf-8') as f:
            local_state = json.load(f)
        encrypted_key = base64.b64decode(local_state['os_crypt']['encrypted_key'])
        encrypted_key = encrypted_key[5:]
        key = dpapi_decrypt(encrypted_key)
        print(f"Key length: {len(key)} bytes (expected 32)")
        
        # Open cookies
        chrome_cookies_path = os.path.join(os.environ['USERPROFILE'], r'AppData\Local\Google\Chrome\User Data\Default\Network\Cookies')
        temp_db = "temp_cookies_debug"
        shutil.copyfile(chrome_cookies_path, temp_db)
        
        conn = sqlite3.connect(temp_db)
        cursor = conn.cursor()
        cursor.execute("SELECT name, encrypted_value FROM cookies WHERE host_key LIKE '%goodinfo.tw%' LIMIT 3")
        rows = cursor.fetchall()
        for name, enc_val in rows:
            print(f"Cookie: {name}, encrypted length: {len(enc_val)} bytes")
            prefix = enc_val[:3]
            print(f"  Prefix: {prefix}")
            if prefix in [b'v10', b'v11']:
                iv = enc_val[3:15]
                ciphertext = enc_val[15:]
                print(f"  IV length: {len(iv)}, Ciphertext length: {len(ciphertext)}")
                try:
                    aesgcm = AESGCM(key)
                    decrypted = aesgcm.decrypt(iv, ciphertext, None)
                    print(f"  Decrypted successfully: {decrypted.decode('utf-8')[:15]}...")
                except Exception as e:
                    print(f"  Decryption failed: {type(e).__name__} - {e}")
            else:
                print("  Invalid prefix")
        conn.close()
        os.remove(temp_db)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
