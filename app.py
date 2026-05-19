import tkinter as tk
from tkinter import messagebox
import secrets
import string

from auth import register_user, login_user
from storage import (
    ensure_user_file,
    encrypt_user_file,
    add_password_entry,
    search_password_entry,
    reveal_password,
    update_password_entry,
    delete_password_entry
)


class PasswordManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AES slaptažodžių tvarkyklė")
        self.root.geometry("650x520")
        self.root.resizable(False, False)

        self.current_user = None
        self.current_key = None
        self.csv_path = None
        self.encrypted_path = None
        self.last_revealed_password = ""

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.show_login_screen()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login_screen(self):
        self.clear_window()

        frame = tk.Frame(self.root, padx=30, pady=30)
        frame.pack(expand=True)

        title_label = tk.Label(
            frame,
            text="Slaptažodžių tvarkyklė",
            font=("Arial", 20, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=2, pady=20)

        tk.Label(frame, text="Vartotojo vardas:").grid(row=1, column=0, sticky="e", pady=5)
        self.username_entry = tk.Entry(frame, width=30)
        self.username_entry.grid(row=1, column=1, pady=5)

        tk.Label(frame, text="Pagrindinis slaptažodis:").grid(row=2, column=0, sticky="e", pady=5)
        self.master_password_entry = tk.Entry(frame, width=30, show="*")
        self.master_password_entry.grid(row=2, column=1, pady=5)

        login_button = tk.Button(
            frame,
            text="Prisijungti",
            width=18,
            command=self.handle_login
        )
        login_button.grid(row=3, column=0, pady=20)

        register_button = tk.Button(
            frame,
            text="Registruotis",
            width=18,
            command=self.handle_register
        )
        register_button.grid(row=3, column=1, pady=20)

        info_label = tk.Label(
            frame,
            text="Pirmą kartą naudodamas programą pasirink vartotojo vardą ir slaptažodį, tada spausk „Registruotis“.",
            wraplength=480,
            fg="gray"
        )
        info_label.grid(row=4, column=0, columnspan=2, pady=10)

    def handle_register(self):
        username = self.username_entry.get()
        master_password = self.master_password_entry.get()

        success, message = register_user(username, master_password)

        if success:
            messagebox.showinfo("Registracija", message)
        else:
            messagebox.showerror("Klaida", message)

    def handle_login(self):
        username = self.username_entry.get()
        master_password = self.master_password_entry.get()

        success, result = login_user(username, master_password)

        if not success:
            messagebox.showerror("Klaida", result)
            return

        self.current_user = result["username"]
        self.current_key = result["key"]
        self.csv_path = result["csv_path"]
        self.encrypted_path = result["encrypted_path"]

        try:
            ensure_user_file(self.csv_path, self.encrypted_path, self.current_key)
        except Exception:
            messagebox.showerror(
                "Klaida",
                "Nepavyko iššifruoti vartotojo failo. Patikrinkite slaptažodį arba duomenų failą."
            )
            return

        self.show_main_screen()

    def show_main_screen(self):
        self.clear_window()

        main_frame = tk.Frame(self.root, padx=20, pady=15)
        main_frame.pack(fill="both", expand=True)

        header_frame = tk.Frame(main_frame)
        header_frame.pack(fill="x")

        tk.Label(
            header_frame,
            text=f"Prisijungęs vartotojas: {self.current_user}",
            font=("Arial", 12, "bold")
        ).pack(side="left")

        tk.Button(
            header_frame,
            text="Atsijungti",
            command=self.logout
        ).pack(side="right")

        form_frame = tk.LabelFrame(main_frame, text="Slaptažodžio įrašas", padx=15, pady=15)
        form_frame.pack(fill="x", pady=15)

        tk.Label(form_frame, text="Pavadinimas:").grid(row=0, column=0, sticky="e", pady=5)
        self.title_entry = tk.Entry(form_frame, width=45)
        self.title_entry.grid(row=0, column=1, pady=5)

        tk.Label(form_frame, text="Slaptažodis:").grid(row=1, column=0, sticky="e", pady=5)
        self.password_entry = tk.Entry(form_frame, width=45, show="*")
        self.password_entry.grid(row=1, column=1, pady=5)

        generate_button = tk.Button(
            form_frame,
            text="Generuoti",
            command=self.generate_password
        )
        generate_button.grid(row=1, column=2, padx=5)

        tk.Label(form_frame, text="URL / programa:").grid(row=2, column=0, sticky="e", pady=5)
        self.url_entry = tk.Entry(form_frame, width=45)
        self.url_entry.grid(row=2, column=1, pady=5)

        tk.Label(form_frame, text="Pastabos:").grid(row=3, column=0, sticky="e", pady=5)
        self.notes_entry = tk.Entry(form_frame, width=45)
        self.notes_entry.grid(row=3, column=1, pady=5)

        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="Pridėti", width=14, command=self.add_entry).grid(row=0, column=0, padx=4, pady=4)
        tk.Button(button_frame, text="Ieškoti", width=14, command=self.search_entry).grid(row=0, column=1, padx=4, pady=4)
        tk.Button(button_frame, text="Rodyti slaptažodį", width=16, command=self.show_password).grid(row=0, column=2, padx=4, pady=4)
        tk.Button(button_frame, text="Kopijuoti", width=14, command=self.copy_password).grid(row=0, column=3, padx=4, pady=4)

        tk.Button(button_frame, text="Atnaujinti", width=14, command=self.update_entry).grid(row=1, column=0, padx=4, pady=4)
        tk.Button(button_frame, text="Ištrinti", width=14, command=self.delete_entry).grid(row=1, column=1, padx=4, pady=4)
        tk.Button(button_frame, text="Išvalyti laukus", width=16, command=self.clear_form).grid(row=1, column=2, padx=4, pady=4)

        result_frame = tk.LabelFrame(main_frame, text="Rezultatas", padx=15, pady=15)
        result_frame.pack(fill="both", expand=True, pady=10)

        self.result_label = tk.Label(
            result_frame,
            text="Čia bus rodoma paieškos arba veiksmo informacija.",
            justify="left",
            anchor="nw",
            wraplength=560
        )
        self.result_label.pack(fill="both", expand=True)

    def get_form_data(self):
        return {
            "title": self.title_entry.get(),
            "password": self.password_entry.get(),
            "url": self.url_entry.get(),
            "notes": self.notes_entry.get()
        }

    def clear_form(self):
        self.title_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.url_entry.delete(0, tk.END)
        self.notes_entry.delete(0, tk.END)
        self.password_entry.config(show="*")
        self.last_revealed_password = ""
        self.result_label.config(text="Laukai išvalyti.")

    def add_entry(self):
        data = self.get_form_data()

        success, message = add_password_entry(
            self.csv_path,
            self.current_key,
            data["title"],
            data["password"],
            data["url"],
            data["notes"]
        )

        if success:
            self.result_label.config(text=message)
            messagebox.showinfo("Sėkmingai", message)
            self.clear_form()
        else:
            messagebox.showerror("Klaida", message)

    def search_entry(self):
        title = self.title_entry.get()

        success, result = search_password_entry(self.csv_path, title)

        if not success:
            messagebox.showerror("Klaida", result)
            return

        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, result["title"])

        self.url_entry.delete(0, tk.END)
        self.url_entry.insert(0, result["url"])

        self.notes_entry.delete(0, tk.END)
        self.notes_entry.insert(0, result["notes"])

        self.password_entry.delete(0, tk.END)
        self.password_entry.config(show="*")
        self.last_revealed_password = ""

        self.result_label.config(
            text=(
                f"Įrašas rastas.\n\n"
                f"Pavadinimas: {result['title']}\n"
                f"URL / programa: {result['url']}\n"
                f"Pastabos: {result['notes']}\n\n"
                f"Slaptažodis nerodomas. Norėdamas jį pamatyti, spausk „Rodyti slaptažodį“."
            )
        )

    def show_password(self):
        title = self.title_entry.get()

        success, result = reveal_password(self.csv_path, self.current_key, title)

        if not success:
            messagebox.showerror("Klaida", result)
            return

        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, result)
        self.password_entry.config(show="")
        self.last_revealed_password = result

        self.result_label.config(
            text="Slaptažodis parodytas tik vartotojui pareikalavus."
        )

    def copy_password(self):
        if self.last_revealed_password == "":
            title = self.title_entry.get()
            success, result = reveal_password(self.csv_path, self.current_key, title)

            if not success:
                messagebox.showerror("Klaida", "Pirmiausia surask įrašą arba įvesk pavadinimą.")
                return

            self.last_revealed_password = result

        self.root.clipboard_clear()
        self.root.clipboard_append(self.last_revealed_password)

        messagebox.showinfo("Kopijavimas", "Slaptažodis nukopijuotas į iškarpinę.")

    def update_entry(self):
        data = self.get_form_data()

        success, message = update_password_entry(
            self.csv_path,
            self.current_key,
            data["title"],
            data["password"],
            data["url"],
            data["notes"]
        )

        if success:
            self.result_label.config(text=message)
            messagebox.showinfo("Sėkmingai", message)
            self.password_entry.config(show="*")
            self.last_revealed_password = ""
        else:
            messagebox.showerror("Klaida", message)

    def delete_entry(self):
        title = self.title_entry.get()

        confirm = messagebox.askyesno(
            "Patvirtinimas",
            f"Ar tikrai nori ištrinti įrašą „{title}“?"
        )

        if not confirm:
            return

        success, message = delete_password_entry(self.csv_path, title)

        if success:
            self.result_label.config(text=message)
            messagebox.showinfo("Sėkmingai", message)
            self.clear_form()
        else:
            messagebox.showerror("Klaida", message)

    def generate_password(self):
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
        generated_password = "".join(secrets.choice(alphabet) for _ in range(16))

        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, generated_password)
        self.password_entry.config(show="")

        self.last_revealed_password = generated_password
        self.result_label.config(text="Sugeneruotas atsitiktinis 16 simbolių slaptažodis.")

    def logout(self):
        if self.current_user is not None:
            encrypt_user_file(self.csv_path, self.encrypted_path, self.current_key)

        self.current_user = None
        self.current_key = None
        self.csv_path = None
        self.encrypted_path = None
        self.last_revealed_password = ""

        self.show_login_screen()

    def on_close(self):
        if self.current_user is not None:
            encrypt_user_file(self.csv_path, self.encrypted_path, self.current_key)

        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordManagerApp(root)
    root.mainloop()