import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

# --- Database Setup ---
conn = sqlite3.connect('expenses.db')
c = conn.cursor()
c.execute('''
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    amount REAL NOT NULL,
    date TEXT NOT NULL,
    note TEXT
)
''')
conn.commit()

# --- Functions ---
def add_expense():
    category = category_var.get()
    amount = amount_entry.get()
    date_str = date_entry.get()
    note = note_entry.get()

    if not category:
        messagebox.showerror("Input Error", "Please select a category")
        return
    try:
        amount_val = float(amount)
        if amount_val <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Input Error", "Enter a valid positive amount")
        return
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        messagebox.showerror("Input Error", "Date must be in YYYY-MM-DD format")
        return

    c.execute('INSERT INTO expenses (category, amount, date, note) VALUES (?, ?, ?, ?)',
              (category, amount_val, date_str, note))
    conn.commit()
    messagebox.showinfo("Success", "Expense added successfully")
    clear_inputs()
    load_expenses()

def load_expenses():
    for row in tree.get_children():
        tree.delete(row)
    c.execute('SELECT id, category, amount, date, note FROM expenses ORDER BY date DESC')
    rows = c.fetchall()
    total = 0
    for row in rows:
        tree.insert('', 'end', iid=row[0], values=row[1:])
        total += row[2]
    total_label.config(text=f"Total Expenses: ₹ {total:.2f}")

def delete_expense():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select an expense to delete")
        return
    expense_id = selected[0]
    c.execute('DELETE FROM expenses WHERE id=?', (expense_id,))
    conn.commit()
    load_expenses()
    messagebox.showinfo("Deleted", "Expense deleted successfully")

def clear_inputs():
    category_var.set('')
    amount_entry.delete(0, tk.END)
    date_entry.delete(0, tk.END)
    note_entry.delete(0, tk.END)

# --- GUI Setup ---
root = tk.Tk()
root.title("💰 Personal Expense Tracker")
root.geometry("700x600")
root.config(bg="#1484d9")
root.resizable(False, False)

# --- Treeview Style ---
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview",
                background="#f3f3f3ff",
                foreground="#2c3e50",
                rowheight=28,
                fieldbackground="#f6f7f6",
                bordercolor="#d1d8e0",
                borderwidth=1)
style.map('Treeview', background=[('selected', '#85c1e9')])

# --- Title Label ---
title_label = tk.Label(root, text="Personal Expense Tracker", font=("Helvetica", 18, "bold"),
                       bg="#1ABC9C", fg="white", pady=12)
title_label.pack(fill='x')

# --- Input Frame ---
input_frame = tk.LabelFrame(root, text="Add New Expense", bg="#F9F0F0", fg="#2C3E50",
                            padx=15, pady=15, font=("Helvetica", 12, "bold"))
input_frame.pack(fill='x', padx=10, pady=10)

# Input Fields with colored backgrounds
tk.Label(input_frame, text="Category:", bg="#000204", font=("Helvetica", 10, "bold")).grid(row=0, column=0, sticky='w', pady=5)
category_var = tk.StringVar()
category_combo = ttk.Combobox(input_frame, textvariable=category_var, state="readonly", width=25)
category_combo['values'] = ['Food', 'Transport', 'Bills', 'Entertainment', 'Shopping', 'Others']
category_combo.grid(row=0, column=1, sticky='ew', padx=5, pady=5)

tk.Label(input_frame, text="Amount (₹):", bg="#051010", font=("Helvetica", 10, "bold")).grid(row=1, column=0, sticky='w', pady=5)
amount_entry = tk.Entry(input_frame, bg="#0d0e0e")
amount_entry.grid(row=1, column=1, sticky='ew', padx=5, pady=5)

tk.Label(input_frame, text="Date (YYYY-MM-DD):", bg="#050606", font=("Helvetica", 10, "bold")).grid(row=2, column=0, sticky='w', pady=5)
date_entry = tk.Entry(input_frame, bg="#161306")
date_entry.grid(row=2, column=1, sticky='ew', padx=5, pady=5)
date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))

tk.Label(input_frame, text="Note:", bg="#0b0c0e", font=("Helvetica", 10, "bold")).grid(row=3, column=0, sticky='w', pady=5)
note_entry = tk.Entry(input_frame, bg="#030101")
note_entry.grid(row=3, column=1, sticky='ew', padx=5, pady=5)

input_frame.columnconfigure(1, weight=1)

# --- Button Frame ---
btn_frame = tk.Frame(input_frame, bg="#068df5")
btn_frame.grid(row=4, column=0, columnspan=2, pady=12)

# Hover effects
def on_enter(e): e.widget.config(bg=e.widget.hover_color)
def on_leave(e): e.widget.config(bg=e.widget.default_color)

def create_button(parent, text, color, hover, command):
    btn = tk.Button(parent, text=text, bg=color, fg="white", font=("Helvetica", 11, "bold"),
                    activebackground=hover, activeforeground="white", padx=12, pady=6,
                    relief="raised", bd=3, command=command)
    btn.default_color = color
    btn.hover_color = hover
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    btn.pack(side='left', padx=8)
    return btn

# Colorful Buttons
add_btn = create_button(btn_frame, "➕ Add Expense", "#13E46A", "#089141", add_expense)
clear_btn = create_button(btn_frame, "🧹 Clear Fields", "#8A0FBF", "#750E9E", clear_inputs)
delete_btn = create_button(btn_frame, "❌ Delete Selected", "#E12510", "#D61904", delete_expense)

# --- Expense List Frame ---
list_frame = tk.LabelFrame(root, text="Expense Records", bg="#fffdfd", fg="#2C3E50",
                           padx=10, pady=10, font=("Helvetica", 12, "bold"))
list_frame.pack(fill='both', expand=True, padx=10, pady=10)

cols = ('Category', 'Amount (₹)', 'Date', 'Note')
tree = ttk.Treeview(list_frame, columns=cols, show='headings')
for col in cols:
    tree.heading(col, text=col)
    tree.column(col, anchor='center', width=140)
tree.pack(fill='both', expand=True, padx=5, pady=5)

# --- Total Label ---
total_label = tk.Label(root, text="Total Expenses: ₹ 0.00", bg="#1ABC9C",
                       fg="white", font=("Helvetica", 13, "bold"), pady=10)
total_label.pack(fill='x', pady=5)

# --- Load Initial Data ---
load_expenses()

root.mainloop()

# Close DB connection
conn.close()
