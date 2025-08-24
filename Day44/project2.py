# Smart contact Entry Widget

import tkinter as tk
from tkinter import messagebox

class ContactField(tk.Frame):
    def __init__(self, master, label_text, **kwargs):
        super().__init__(master, bd=1, relief="flat", padx=2, pady=2)

        self.label = tk.Label(self, text=label_text, width=12, anchor="w")
        self.label.pack(side="left")

        self.var = tk.StringVar()
        self.entry = tk.Entry(self, textvariable=self.var, **kwargs)
        self.entry.pack(side="left", fill="x", expand=True, padx=(5, 0))

        self.clear_btn = tk.Button(self, text="❌", width=2, command=self.clear, relief="flat", bg="white")
        self.clear_btn.pack(side="right", padx=(5, 2))

        # Bindings
        self.bind_events()

    def bind_events(self):
        widgets = [self, self.entry, self.label, self.clear_btn]

        for widget in widgets:
            widget.bind("<Enter>", self.on_hover)
            widget.bind("<Leave>", self.on_leave)

        self.entry.bind("<KeyRelease>", lambda e: self.event_generate("<<FieldChanged>>"))
        self.entry.bind("<Tab>", self.focus_next)
        self.entry.bind("<Control-s>", lambda e: self.event_generate("<<SaveRequested>>"))

    def on_hover(self, event):
        self.config(bg="#e0f0ff")

    def on_leave(self, event):
        self.config(bg="SystemButtonFace")

    def clear(self):
        self.var.set("")
        self.event_generate("<<FieldChanged>>")

    def get(self):
        return self.var.get().strip()

    def focus_next(self, event):
        event.widget.tk_focusNext().focus()
        return "break"

    def focus_set(self):
        self.entry.focus_set()

    def is_valid(self):
        return bool(self.get())


class ContactFormApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Contact Entry")
        self.geometry("400x250")
        self.resizable(False, False)

        # Fields
        self.fields = {}
        for label in ["Name", "Email", "Phone"]:
            field = ContactField(self, label)
            field.pack(fill="x", padx=20, pady=5)
            field.bind("<<FieldChanged>>", self.validate_fields)
            field.bind("<<SaveRequested>>", self.save_contact)
            self.fields[label] = field

        # Save Button
        self.save_button = tk.Button(self, text="Save Contact", command=self.save_contact, state="disabled")
        self.save_button.pack(pady=20)

        # Key binding
        self.bind_all("<Control-s>", self.save_contact)

    def validate_fields(self, event=None):
        all_valid = all(field.is_valid() for field in self.fields.values())
        self.save_button.config(state="normal" if all_valid else "disabled")

    def save_contact(self, event=None):
        if self.save_button["state"] == "disabled":
            return

        data = {label: field.get() for label, field in self.fields.items()}
        messagebox.showinfo("Contact Saved", f"Name: {data['Name']}\nEmail: {data['Email']}\nPhone: {data['Phone']}")
        self.clear_form()

    def clear_form(self):
        for field in self.fields.values():
            field.clear()
        self.validate_fields()


if __name__ == "__main__":
    app = ContactFormApp()
    app.mainloop()
