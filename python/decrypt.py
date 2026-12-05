import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import json

CSHARP_HEADER = bytes([
    0, 1, 0, 0, 0, 255, 255, 255, 255, 1, 0, 0, 0, 0, 0, 0, 0, 6, 1, 0, 0, 0
])
AES_KEY = b"UKu52ePUBwetZ9wNX88o54dnfKRu0T1l"

def remove_header(data):
    body = data[len(CSHARP_HEADER):-1]

    length_count = 0
    for i in range(5):
        length_count += 1
        if (body[i] & 0x80) == 0:
            break

    return body[length_count:]

def decode_silksong_save(path):
    with open(path, "rb") as f:
        data = f.read()

    b64_bytes = remove_header(data)
    encrypted = base64.b64decode(b64_bytes)

    cipher = AES.new(AES_KEY, AES.MODE_ECB)
    decrypted = unpad(cipher.decrypt(encrypted), AES.block_size)

    return json.loads(decrypted.decode("utf-8"))