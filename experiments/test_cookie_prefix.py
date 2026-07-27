import os, sys, subprocess, sqlite3, base64
from ctypes import windll, byref, Structure, POINTER, c_char, c_buffer
from ctypes.wintypes import DWORD

class DATA_BLOB(Structure):
    _fields_ = [('cbData', DWORD), ('pbData', POINTER(c_char))]

def dpapi_decrypt(encrypted_bytes):
    in_blob = DATA_BLOB(len(encrypted_bytes), c_buffer(encrypted_bytes))
    out_blob = DATA_BLOB()
    if windll.crypt32.CryptUnprotectData(byref(in_blob), None, None, None, None, 1, byref(out_blob)):
        return bytes(out_blob.pbData[:out_blob.cbData])
    return None

cf = os.path.join(os.environ['USERPROFILE'], r'AppData\Local\Google\Chrome\User Data\Profile 1\Network\Cookies')
temp = 'temp_db.db'
subprocess.run(f'cmd /c copy /y "{cf}" "{temp}"', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=True)

if os.path.exists(temp):
    conn = sqlite3.connect(temp)
    cursor = conn.cursor()
    cursor.execute("SELECT name, encrypted_value FROM cookies WHERE host_key LIKE '%goodinfo.tw%'")
    rows = cursor.fetchall()
    print('Found cookies count:', len(rows))
    for name, val in rows:
        print('  Cookie:', name, 'Prefix:', val[:10])
    conn.close()
    if os.path.exists(temp):
        os.remove(temp)
