from __future__ import annotations

import base64
import hashlib

from Crypto.Cipher import AES


def md5_hex(s: str) -> str:
    return hashlib.md5(s.encode("utf-8")).hexdigest()


def _pkcs7_unpad(data: bytes) -> bytes:
    if not data:
        return data
    padding_len = data[-1]
    if padding_len > len(data):
        return data
    return data[:-padding_len]


def _pkcs7_pad(data: bytes, block_size: int) -> bytes:
    padding_len = block_size - (len(data) % block_size)
    return data + bytes([padding_len] * padding_len)


def decrypt(secret_key: str, encrypted_data: str, nonce: str) -> str:
    cipher_key = md5_hex(secret_key).encode("utf-8")
    data = base64.b64decode(encrypted_data)
    iv = nonce.encode("utf-8")[:16]

    cipher = AES.new(cipher_key, AES.MODE_CBC, iv)
    decrypted = cipher.decrypt(data)
    return _pkcs7_unpad(decrypted).decode("utf-8")


def encrypt_for_test(secret_key: str, plain_text: str, nonce: str) -> str:
    cipher_key = md5_hex(secret_key).encode("utf-8")
    iv = nonce.encode("utf-8")[:16]
    padded = _pkcs7_pad(plain_text.encode("utf-8"), AES.block_size)
    cipher = AES.new(cipher_key, AES.MODE_CBC, iv)
    encrypted = cipher.encrypt(padded)
    return base64.b64encode(encrypted).decode("ascii")
