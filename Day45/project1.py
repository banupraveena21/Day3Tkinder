# Personal Task Manager

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import threading
import json
import os
import time

class TaskManagerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Personal Task Manager")
        self.geometry("500x400")
        self.conn = sqlite3.connect("tasks.db")
        self.create_table()

        self.status_var = tk.StringVar(value="Welcome!")
        self.tasks = []

        # UI
        self.build_ui()

        # Load tasks in background
        self.load_tasks_threaded()

    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT NOT NULL
            )
        """)
        self.conn.commit()

    def build_ui(self):
        frame = tk.Frame(self)
        frame.pack(padx=10, pady=10, fill="both", expand=True)

        self.task_entry = tk.Entry(frame)
        self.task_entry.pack(fill="x", padx=5, pady=5)
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        button_frame = tk.Frame(frame)
        button_frame.pack(fill="x")

        tk.Button(button_frame, text="Add Task", command=self.add_task).pack(side="left", padx=2)
        tk.Button(button_frame, text="Edit Task", command=self.edit_task).pack(side="left", padx=2)
        tk.Button(button_frame, text="Delete Task", command=self.delete_task).pack(side="left", padx=2)
        tk.Button(button_frame, text="Export", command=self.export_tasks).pack(side="right", padx=2)
        tk.Button(button_frame, text="Import", command=self.import_tasks).pack(side="right", padx=2)

        self.task_listbox = tk.Listbox(frame)
        self.task_listbox.pack(fill="both", expand=True, padx=5, pady=5)

        self.status_bar = tk.Label(self, textvariable=self.status_var, anchor="w", relief="sunken")
        self.status_bar.pack(fill="x", side="bottom")

    def set_status(self, text):
        self.status_var.set(text)

    def add_task(self):
        task = self.task_entry.get().strip()
        if task:
            cursor = self.conn.cursor()
            cursor.execute("INSERT INTO tasks (task) VALUES (?)", (task,))
            self.conn.commit()
            self.task_entry.delete(0, 'end')
            self.set_status("Task added.")
            self.load_tasks_threaded()
        else:
            messagebox.showwarning("Input Error", "Task cannot be empty.")

    def edit_task(self):
        selected = self.task_listbox.curselection()
        if not selected:
            messagebox.showinfo("Edit Task", "Select a task to edit.")
            return

        index = selected[0]
        task_id, old_text = self.tasks[index]

        new_text = self.task_entry.get().strip()
        if new_text:
            cursor = self.conn.cursor()
            cursor.execute("UPDATE tasks SET task = ? WHERE id = ?", (new_text, task_id))
            self.conn.commit()
            self.set_status("Task updated.")
            self.task_entry.delete(0, 'end')
            self.load_tasks_threaded()
        else:
            messagebox.showwarning("Input Error", "New task text cannot be empty.")

    def delete_task(self):
        selected = self.task_listbox.curselection()
        if not selected:
            messagebox.showinfo("Delete Task", "Select a task to delete.")
            return

        index = selected[0]
        task_id, _ = self.tasks[index]

        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()
        self.set_status("Task deleted.")
        self.load_tasks_threaded()

    def load_tasks_threaded(self):
        threading.Thread(target=self._load_tasks, daemon=True).start()

    def _load_tasks(self):
        self.set_status("Loading tasks...")
        time.sleep(0.3)  # Simulate delay

    # Create a new SQLite connection inside the thread
        conn = sqlite3.connect("tasks.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id, task FROM tasks")
        rows = cursor.fetchall()
        conn.close()

    # Pass rows back to main thread safely
        self.after(0, lambda: self.update_tasks(rows))


    def update_tasks(self, rows):
        self.tasks = rows
        self.refresh_task_list()


    def refresh_task_list(self):
        self.task_listbox.delete(0, 'end')
        for _, task in self.tasks:
            self.task_listbox.insert('end', task)
        self.set_status(f"{len(self.tasks)} task(s) loaded.")

    def export_tasks(self):
        if not self.tasks:
            messagebox.showinfo("Export", "No tasks to export.")
            return

        file_path = filedialog.asksaveasfilename(
            title="Export Tasks",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt")]
        )

        if not file_path:
            return

        data = [task for _, task in self.tasks]
        try:
            if file_path.endswith(".json"):
                with open(file_path, "w") as f:
                    json.dump(data, f, indent=4)
            elif file_path.endswith(".txt"):
                with open(file_path, "w") as f:
                    f.write("\n".join(data))
            self.set_status("Tasks exported.")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    def import_tasks(self):
        file_path = filedialog.askopenfilename(
            title="Import Tasks",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt")]
        )

        if not file_path:
            return

        try:
            if file_path.endswith(".json"):
                with open(file_path, "r") as f:
                    tasks = json.load(f)
            elif file_path.endswith(".txt"):
                with open(file_path, "r") as f:
                    tasks = f.read().splitlines()

            cursor = self.conn.cursor()
            for task in tasks:
                if task.strip():
                    cursor.execute("INSERT INTO tasks (task) VALUES (?)", (task.strip(),))
            self.conn.commit()
            self.set_status(f"Imported {len(tasks)} tasks.")
            self.load_tasks_threaded()
        except Exception as e:
            messagebox.showerror("Import Error", str(e))

if __name__ == "__main__":
    app = TaskManagerApp()
    app.mainloop()
