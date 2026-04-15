import tkinter as tk
from tkinter import messagebox, ttk, simpledialog, filedialog
import sqlite3
import re
import csv
import os

# --- DATABASE SETUP ---
def init_db():
    conn = sqlite3.connect("feedback.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            comment TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

    # Default admin password file
    if not os.path.exists("admin_config.txt"):
        with open("admin_config.txt", "w") as f:
            f.write("admin123")

# --- EMAIL VALIDATION ---
def is_valid_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email)

# --- SUBMIT FEEDBACK ---
def submit_feedback():
    name = name_var.get()
    email = email_var.get()
    comment = comment_box.get("1.0", tk.END).strip()

    if not name or not email or not comment:
        messagebox.showerror("Error", "All fields are required.")
        return

    if not is_valid_email(email):
        messagebox.showerror("Error", "Invalid email format.")
        return

    conn = sqlite3.connect("feedback.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO feedback (name, email, comment) VALUES (?, ?, ?)", (name, email, comment))
    conn.commit()
    conn.close()

    messagebox.showinfo("Success", "Feedback submitted successfully!")
    name_var.set("")
    email_var.set("")
    comment_box.delete("1.0", tk.END)

# --- EXPORT TO CSV ---
def export_csv():
    file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
    if not file_path:
        return

    conn = sqlite3.connect("feedback.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM feedback")
    rows = cursor.fetchall()
    conn.close()

    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Name", "Email", "Comment"])
        writer.writerows(rows)

    messagebox.showinfo("Exported", f"Feedback exported to {file_path}")

# --- DELETE FEEDBACK ---
def delete_feedback(tree):
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "No feedback selected.")
        return
    for item in selected:
        item_id = tree.item(item)['values'][0]
        conn = sqlite3.connect("feedback.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM feedback WHERE id = ?", (item_id,))
        conn.commit()
        conn.close()
        tree.delete(item)
    messagebox.showinfo("Deleted", "Selected feedback deleted.")

# --- EDIT FEEDBACK ---
def edit_feedback(tree):
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "No feedback selected.")
        return

    item = tree.item(selected[0])
    item_id, name, email, comment = item['values']

    new_name = simpledialog.askstring("Edit Name", "Enter new name:", initialvalue=name)
    new_email = simpledialog.askstring("Edit Email", "Enter new email:", initialvalue=email)
    new_comment = simpledialog.askstring("Edit Comment", "Enter new comment:", initialvalue=comment)

    if new_name and new_email and new_comment and is_valid_email(new_email):
        conn = sqlite3.connect("feedback.db")
        cursor = conn.cursor()
        cursor.execute("UPDATE feedback SET name=?, email=?, comment=? WHERE id=?", (new_name, new_email, new_comment, item_id))
        conn.commit()
        conn.close()
        tree.item(selected[0], values=(item_id, new_name, new_email, new_comment))
        messagebox.showinfo("Updated", "Feedback updated successfully.")
    else:
        messagebox.showerror("Error", "Invalid input or cancelled.")

# --- ADMIN PANEL ---
def view_feedback():
    admin_window = tk.Toplevel(root)
    admin_window.title("Admin - Feedback Viewer")
    admin_window.geometry("700x500")

    tree = ttk.Treeview(admin_window, columns=("ID", "Name", "Email", "Comment"), show='headings')
    tree.heading("ID", text="ID")
    tree.heading("Name", text="Name")
    tree.heading("Email", text="Email")
    tree.heading("Comment", text="Comment")
    tree.pack(fill=tk.BOTH, expand=True, pady=10)

    conn = sqlite3.connect("feedback.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM feedback")
    rows = cursor.fetchall()
    for row in rows:
        tree.insert("", tk.END, values=row)
    conn.close()

    button_frame = tk.Frame(admin_window)
    button_frame.pack(pady=10)

    tk.Button(button_frame, text="Delete Selected", command=lambda: delete_feedback(tree), width=15).pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="Edit Selected", command=lambda: edit_feedback(tree), width=15).pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="Export to CSV", command=export_csv, width=15).pack(side=tk.LEFT, padx=5)
    tk.Button(button_frame, text="Change Password", command=change_admin_password, width=15).pack(side=tk.LEFT, padx=5)

# --- PASSWORD CHANGE ---
def change_admin_password():
    current_password = simpledialog.askstring("Change Password", "Enter current password:", show='*')
    with open("admin_config.txt", "r") as f:
        stored_password = f.read().strip()
    if current_password != stored_password:
        messagebox.showerror("Error", "Incorrect current password.")
        return
    new_password = simpledialog.askstring("New Password", "Enter new password:", show='*')
    if new_password:
        with open("admin_config.txt", "w") as f:
            f.write(new_password)
        messagebox.showinfo("Success", "Password updated.")

# --- ADMIN LOGIN ---
def admin_login():
    password = admin_password_var.get()
    with open("admin_config.txt", "r") as f:
        stored_password = f.read().strip()
    if password == stored_password:
        login_window.destroy()
        view_feedback()
    else:
        messagebox.showerror("Error", "Invalid password.")

# --- OPEN LOGIN WINDOW ---
def open_admin():
    global login_window, admin_password_var
    login_window = tk.Toplevel(root)
    login_window.title("Admin Login")
    login_window.geometry("300x150")
    admin_password_var = tk.StringVar()

    tk.Label(login_window, text="Enter Admin Password:").pack(pady=10)
    tk.Entry(login_window, textvariable=admin_password_var, show="*").pack()
    tk.Button(login_window, text="Login", command=admin_login).pack(pady=10)

# --- OPEN USER WINDOW ---
def open_user():
    user_window = tk.Toplevel(root)
    user_window.title("Submit Feedback")
    user_window.geometry("400x400")

    global name_var, email_var, comment_box
    name_var = tk.StringVar()
    email_var = tk.StringVar()

    tk.Label(user_window, text="Name:").pack(pady=5)
    tk.Entry(user_window, textvariable=name_var).pack(pady=5, fill='x', padx=10)

    tk.Label(user_window, text="Email:").pack(pady=5)
    tk.Entry(user_window, textvariable=email_var).pack(pady=5, fill='x', padx=10)

    tk.Label(user_window, text="Feedback:").pack(pady=5)
    comment_box = tk.Text(user_window, height=5, width=40)
    comment_box.pack(pady=5, padx=10)

    tk.Button(user_window, text="Submit Feedback", command=submit_feedback).pack(pady=10)

# --- MAIN WINDOW ---
init_db()
root = tk.Tk()
root.title("Customer Feedback Management System")
root.geometry("400x250")

tk.Label(root, text="Welcome to Feedback System", font=("Arial", 14)).pack(pady=15)
tk.Button(root, text="User - Submit Feedback", command=open_user, width=25).pack(pady=10)
tk.Button(root, text="Admin - View Feedback", command=open_admin, width=25).pack(pady=10)

root.mainloop()