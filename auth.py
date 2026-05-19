import os
import json
import base64
import re
import secrets

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from crypto_utils import derive_key


DATA_DIR = "data"
USERS_FILE = os.path.join(DATA_DIR, "users.json")


def ensure_data_folder():
    
    os.makedirs(DATA_DIR, exist_ok=True)

    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", encoding="utf-8") as file:
            json.dump({}, file, indent=4)


def load_users():
    
    ensure_data_folder()

    with open(USERS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_users(users):
   
    ensure_data_folder()

    with open(USERS_FILE, "w", encoding="utf-8") as file:
        json.dump(users, file, indent=4)


def safe_username(username):
    
    return re.sub(r"[^a-zA-Z0-9_-]", "_", username)


def hash_password(master_password, salt):
    
    password_bytes = master_password.encode("utf-8")

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=390000,
    )

    return kdf.derive(password_bytes)


def register_user(username, master_password):
    
    username = username.strip()

    if username == "" or master_password == "":
        return False, "Vartotojo vardas ir slaptažodis negali būti tušti."

    users = load_users()

    if username in users:
        return False, "Toks vartotojas jau egzistuoja."

    auth_salt = os.urandom(16)
    encryption_salt = os.urandom(16)

    password_hash = hash_password(master_password, auth_salt)

    file_base_name = safe_username(username)

    users[username] = {
        "password_hash": base64.b64encode(password_hash).decode("utf-8"),
        "auth_salt": base64.b64encode(auth_salt).decode("utf-8"),
        "encryption_salt": base64.b64encode(encryption_salt).decode("utf-8"),
        "data_file": f"{file_base_name}_passwords.csv",
        "encrypted_file": f"{file_base_name}_passwords.csv.enc"
    }

    save_users(users)

    return True, "Vartotojas sėkmingai užregistruotas."


def login_user(username, master_password):
    
    username = username.strip()

    users = load_users()

    if username not in users:
        return False, "Vartotojas nerastas."

    user_data = users[username]

    auth_salt = base64.b64decode(user_data["auth_salt"])
    stored_hash = base64.b64decode(user_data["password_hash"])

    entered_hash = hash_password(master_password, auth_salt)

    if not secrets.compare_digest(stored_hash, entered_hash):
        return False, "Neteisingas slaptažodis."

    encryption_salt = base64.b64decode(user_data["encryption_salt"])
    aes_key = derive_key(master_password, encryption_salt)

    csv_path = os.path.join(DATA_DIR, user_data["data_file"])
    encrypted_path = os.path.join(DATA_DIR, user_data["encrypted_file"])

    login_info = {
        "username": username,
        "key": aes_key,
        "csv_path": csv_path,
        "encrypted_path": encrypted_path
    }

    return True, login_info