# Login + Password Toggle Widget

import tkinter as tk
from tkinter import messagebox
import time
import threading

class PasswordEntry(tk.Frame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master)
        self.show_password = False

        self.entry = tk.Entry(self, show="*", **kwargs)
        self.entry.pack(side="left", fill="x", expand=True)

        # Eye icon using unicode
        self.eye_icon = tk.Label(self, text="👁️", cursor="hand2", fg="gray")
        self.eye_icon.pack(side="right", padx=5)

        # Bind events
        self.eye_icon.bind("<Button-1>", self.toggle_password)
        self.eye_icon.bind("<Enter>", lambda e: self.eye_icon.config(fg="black"))
        self.eye_icon.bind("<Leave>", lambda e: self.eye_icon.config(fg="gray"))

    def toggle_password(self, event=None):
        self.show_password = not self.show_password
        self.entry.config(show="" if self.show_password else "*")

    def get(self):
        return self.entry.get()

    def bind(self, sequence=None, func=None, add=None):
        self.entry.bind(sequence, func, add)

    def config(self, **kwargs):
        self.entry.config(**kwargs)

    def delete(self, first, last=None):
        self.entry.delete(first, last)

    def insert(self, index, string):
        self.entry.insert(index, string)

    def focus_set(self):
        self.entry.focus_set()

class LoginApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Secure Login")
        self.geometry("300x180")
        self.resizable(False, False)

        # Username Label + Entry
        tk.Label(self, text="Username:").pack(pady=(10, 0))
        self.username_entry = tk.Entry(self)
        self.username_entry.pack(padx=20, fill="x")

        # Password Label + Entry with Eye Toggle
        tk.Label(self, text="Password:").pack(pady=(10, 0))
        self.password_entry = PasswordEntry(self)
        self.password_entry.pack(padx=20, fill="x")

        # Login Button
        self.login_button = tk.Button(self, text="Login", state="disabled", command=self.login)
        self.login_button.pack(pady=15)

        # Bind events for validation
        self.username_entry.bind("<KeyRelease>", self.validate_inputs)
        self.password_entry.bind("<KeyRelease>", self.validate_inputs)
        self.bind("<Return>", lambda e: self.login())

    def validate_inputs(self, event=None):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if username and password:
            self.login_button.config(state="normal")
        else:
            self.login_button.config(state="disabled")

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        # Dummy check: Username must be "admin" and password "pass123"
        if username == "admin" and password == "pass123":
            messagebox.showinfo("Success", "Login Successful!")
        else:
            messagebox.showerror("Failed", "Incorrect username or password!")
            self.disable_widgets()
            threading.Thread(target=self.reenable_after_delay).start()

    def disable_widgets(self):
        self.username_entry.config(state="disabled")
        self.password_entry.config(state="disabled")
        self.login_button.config(state="disabled")

    def reenable_after_delay(self):
        time.sleep(5)
        self.username_entry.config(state="normal")
        self.password_entry.config(state="normal")
        self.username_entry.delete(0, 'end')
        self.password_entry.delete(0, 'end')
        self.validate_inputs()  # Re-check for enabling login button

if __name__ == "__main__":
    app = LoginApp()
    app.mainloop()
