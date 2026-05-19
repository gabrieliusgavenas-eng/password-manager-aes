import os
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


def generate_salt():
    
    return os.urandom(16)


def derive_key(master_password, salt):
    
    password_bytes = master_password.encode("utf-8")

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,              # 32 baitai = 256 bitai, tinka AES-256
        salt=salt,
        iterations=390000,
    )

    return kdf.derive(password_bytes)


def encrypt_text(plain_text, key):
    
    if plain_text is None:
        plain_text = ""

    aesgcm = AESGCM(key)
    nonce = os.urandom(12)

    encrypted_data = aesgcm.encrypt(
        nonce,
        plain_text.encode("utf-8"),
        None
    )

    result = nonce + encrypted_data
    return base64.b64encode(result).decode("utf-8")


def decrypt_text(encrypted_text, key):
    
    if encrypted_text is None or encrypted_text == "":
        return ""

    raw_data = base64.b64decode(encrypted_text.encode("utf-8"))

    nonce = raw_data[:12]
    encrypted_data = raw_data[12:]

    aesgcm = AESGCM(key)
    decrypted_data = aesgcm.decrypt(nonce, encrypted_data, None)

    return decrypted_data.decode("utf-8")


def encrypt_file(input_file_path, output_file_path, key):
   
    if not os.path.exists(input_file_path):
        return

    with open(input_file_path, "rb") as file:
        plain_data = file.read()

    aesgcm = AESGCM(key)
    nonce = os.urandom(12)

    encrypted_data = aesgcm.encrypt(nonce, plain_data, None)

    with open(output_file_path, "wb") as file:
        file.write(nonce + encrypted_data)


def decrypt_file(input_file_path, output_file_path, key):
   
    if not os.path.exists(input_file_path):
        return

    with open(input_file_path, "rb") as file:
        raw_data = file.read()

    nonce = raw_data[:12]
    encrypted_data = raw_data[12:]

    aesgcm = AESGCM(key)
    plain_data = aesgcm.decrypt(nonce, encrypted_data, None)

    with open(output_file_path, "wb") as file:
        file.write(plain_data)