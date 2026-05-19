import os
import csv

from crypto_utils import encrypt_text, decrypt_text, encrypt_file, decrypt_file


FIELD_TITLE = "Pavadinimas"
FIELD_PASSWORD = "Uzsifruotas_slaptazodis"
FIELD_URL = "URL"
FIELD_NOTES = "Pastabos"

CSV_FIELDS = [FIELD_TITLE, FIELD_PASSWORD, FIELD_URL, FIELD_NOTES]


def ensure_user_file(csv_path, encrypted_path, key):
   
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)

    if os.path.exists(encrypted_path):
        decrypt_file(encrypted_path, csv_path, key)

    if not os.path.exists(csv_path):
        with open(csv_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
            writer.writeheader()


def encrypt_user_file(csv_path, encrypted_path, key):
    
    if os.path.exists(csv_path):
        encrypt_file(csv_path, encrypted_path, key)
        os.remove(csv_path)


def load_entries(csv_path):
    
    if not os.path.exists(csv_path):
        return []

    with open(csv_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)


def save_entries(csv_path, entries):
    
    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(entries)


def add_password_entry(csv_path, key, title, password, url, notes):
    
    title = title.strip()

    if title == "" or password == "":
        return False, "Pavadinimas ir slaptažodis negali būti tušti."

    entries = load_entries(csv_path)

    for entry in entries:
        if entry[FIELD_TITLE].lower() == title.lower():
            return False, "Įrašas su tokiu pavadinimu jau egzistuoja."

    encrypted_password = encrypt_text(password, key)

    new_entry = {
        FIELD_TITLE: title,
        FIELD_PASSWORD: encrypted_password,
        FIELD_URL: url.strip(),
        FIELD_NOTES: notes.strip()
    }

    entries.append(new_entry)
    save_entries(csv_path, entries)

    return True, "Slaptažodžio įrašas pridėtas."


def search_password_entry(csv_path, title):
    
    title = title.strip()

    entries = load_entries(csv_path)

    for entry in entries:
        if entry[FIELD_TITLE].lower() == title.lower():
            return True, {
                "title": entry[FIELD_TITLE],
                "url": entry[FIELD_URL],
                "notes": entry[FIELD_NOTES],
                "encrypted_password": entry[FIELD_PASSWORD]
            }

    return False, "Įrašas nerastas."


def reveal_password(csv_path, key, title):
    
    success, result = search_password_entry(csv_path, title)

    if not success:
        return False, "Įrašas nerastas."

    decrypted_password = decrypt_text(result["encrypted_password"], key)

    return True, decrypted_password


def update_password_entry(csv_path, key, title, new_password, new_url, new_notes):
    
    title = title.strip()

    if title == "" or new_password == "":
        return False, "Pavadinimas ir naujas slaptažodis negali būti tušti."

    entries = load_entries(csv_path)

    for entry in entries:
        if entry[FIELD_TITLE].lower() == title.lower():
            entry[FIELD_PASSWORD] = encrypt_text(new_password, key)
            entry[FIELD_URL] = new_url.strip()
            entry[FIELD_NOTES] = new_notes.strip()

            save_entries(csv_path, entries)
            return True, "Įrašas atnaujintas."

    return False, "Įrašas nerastas."


def delete_password_entry(csv_path, title):
   
    title = title.strip()

    entries = load_entries(csv_path)

    new_entries = [
        entry for entry in entries
        if entry[FIELD_TITLE].lower() != title.lower()
    ]

    if len(new_entries) == len(entries):
        return False, "Įrašas nerastas."

    save_entries(csv_path, new_entries)

    return True, "Įrašas ištrintas."