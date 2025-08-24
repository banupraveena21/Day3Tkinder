import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import threading
import csv
import time

class SupportTicketApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Customer Support Ticket System")
        self.geometry("600x400")
        self.tickets = []
        self.conn = sqlite3.connect("tickets.db")
        self.create_table()

        self.build_ui()
        self.load_tickets_threaded()

    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                issue TEXT NOT NULL,
                priority TEXT NOT NULL
            )
        """)
        self.conn.commit()

    def build_ui(self):
        # Input Form
        form = tk.LabelFrame(self, text="New Ticket")
        form.pack(fill="x", padx=10, pady=5)

        tk.Label(form, text="Name").grid(row=0, column=0, padx=5, pady=5)
        self.name_entry = tk.Entry(form)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text="Issue").grid(row=1, column=0, padx=5, pady=5)
        self.issue_entry = tk.Entry(form)
        self.issue_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form, text="Priority").grid(row=2, column=0, padx=5, pady=5)
        self.priority_combo = ttk.Combobox(form, values=["Low", "Medium", "High"], state="readonly")
        self.priority_combo.grid(row=2, column=1, padx=5, pady=5)
        self.priority_combo.current(0)

        tk.Button(form, text="Submit Ticket", command=self.submit_ticket).grid(row=3, column=0, columnspan=2, pady=10)

        # Buttons
        button_frame = tk.Frame(self)
        button_frame.pack(pady=5)
        tk.Button(button_frame, text="Export to CSV", command=self.export_csv).pack(side="left", padx=5)
        tk.Button(button_frame, text="Import from CSV", command=self.import_csv).pack(side="left", padx=5)

        # Ticket Table
        self.tree = ttk.Treeview(self, columns=("Name", "Issue", "Priority"), show="headings")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Issue", text="Issue")
        self.tree.heading("Priority", text="Priority")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

    def submit_ticket(self):
        name = self.name_entry.get().strip()
        issue = self.issue_entry.get().strip()
        priority = self.priority_combo.get().strip()

        if not name or not issue or not priority:
            messagebox.showwarning("Validation Error", "All fields are required.")
            return

        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO tickets (name, issue, priority) VALUES (?, ?, ?)", (name, issue, priority))
        self.conn.commit()
        messagebox.showinfo("Success", "Ticket submitted successfully!")

        # Clear form
        self.name_entry.delete(0, 'end')
        self.issue_entry.delete(0, 'end')
        self.priority_combo.current(0)

        self.load_tickets_threaded()

    def load_tickets_threaded(self):
        threading.Thread(target=self._load_tickets, daemon=True).start()

    def _load_tickets(self):
        time.sleep(0.3)  # Simulate load delay
        conn = sqlite3.connect("tickets.db")
        cursor = conn.cursor()
        cursor.execute("SELECT name, issue, priority FROM tickets")
        rows = cursor.fetchall()
        conn.close()

        self.after(0, lambda: self.update_ticket_table(rows))

    def update_ticket_table(self, rows):
        self.tickets = rows
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert("", "end", values=row)

    def export_csv(self):
        if not self.tickets:
            messagebox.showinfo("No Data", "There are no tickets to export.")
            return

        file = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            title="Save Tickets to CSV"
        )
        if not file:
            return

        try:
            with open(file, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Name", "Issue", "Priority"])
                for ticket in self.tickets:
                    writer.writerow(ticket)
            messagebox.showinfo("Exported", "Tickets exported successfully.")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    def import_csv(self):
        file = filedialog.askopenfilename(
            filetypes=[("CSV Files", "*.csv")],
            title="Import Tickets from CSV"
        )
        if not file:
            return

        try:
            with open(file, "r") as f:
                reader = csv.DictReader(f)
                imported = 0
                for row in reader:
                    name = row.get("Name", "").strip()
                    issue = row.get("Issue", "").strip()
                    priority = row.get("Priority", "").strip()
                    if name and issue and priority:
                        cursor = self.conn.cursor()
                        cursor.execute("INSERT INTO tickets (name, issue, priority) VALUES (?, ?, ?)", (name, issue, priority))
                        imported += 1
                self.conn.commit()
            messagebox.showinfo("Import Success", f"Imported {imported} ticket(s).")
            self.load_tickets_threaded()
        except Exception as e:
            messagebox.showerror("Import Error", str(e))


if __name__ == "__main__":
    app = SupportTicketApp()
    app.mainloop()
