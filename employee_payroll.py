
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# Database Connection
conn = sqlite3.connect("payroll.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    basic_salary REAL,
    allowance REAL,
    deduction REAL,
    gross_salary REAL,
    net_salary REAL
)
""")
conn.commit()


# Clear Input Fields
def clear_fields():
    name_entry.delete(0, tk.END)
    dept_entry.delete(0, tk.END)
    basic_entry.delete(0, tk.END)
    allowance_entry.delete(0, tk.END)
    deduction_entry.delete(0, tk.END)


# Add Employee
def add_employee():
    try:
        name = name_entry.get().strip()
        department = dept_entry.get().strip()

        if not name or not department:
            messagebox.showerror(
                "Error", "Please enter employee name and department"
            )
            return

        basic = float(basic_entry.get())
        allowance = float(allowance_entry.get())
        deduction = float(deduction_entry.get())

        if min(basic, allowance, deduction) < 0:
            messagebox.showerror(
                "Error", "Salary values cannot be negative"
            )
            return

        gross = basic + allowance
        net = gross - deduction

        if deduction > gross:
            messagebox.showerror(
                "Error", "Deduction cannot exceed gross salary"
            )
            return

        cursor.execute("""
        INSERT INTO employees
        (name, department, basic_salary, allowance,
         deduction, gross_salary, net_salary)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name, department, basic, allowance,
              deduction, gross, net))

        conn.commit()

        messagebox.showinfo(
            "Success", "Employee added successfully!"
        )

        clear_fields()
        view_employees()

    except ValueError:
        messagebox.showerror(
            "Error", "Please enter valid salary numbers"
        )


# View Employees
def view_employees():
    for item in employee_table.get_children():
        employee_table.delete(item)

    cursor.execute("SELECT * FROM employees")

    for row in cursor.fetchall():
        employee_table.insert("", tk.END, values=row)


# Delete Employee
def delete_employee():
    selected = employee_table.selection()

    if not selected:
        messagebox.showwarning(
            "Warning", "Please select an employee"
        )
        return

    emp_id = employee_table.item(selected[0])["values"][0]

    cursor.execute(
        "DELETE FROM employees WHERE id=?", (emp_id,)
    )
    conn.commit()

    view_employees()

    messagebox.showinfo(
        "Success", "Employee deleted successfully!"
    )


# Search Employee
def search_employee():
    keyword = search_entry.get().strip()

    for item in employee_table.get_children():
        employee_table.delete(item)

    cursor.execute("""
    SELECT * FROM employees
    WHERE name LIKE ? OR department LIKE ?
    """, ('%' + keyword + '%', '%' + keyword + '%'))

    for row in cursor.fetchall():
        employee_table.insert("", tk.END, values=row)


# Main Window
root = tk.Tk()
root.title("Employee Payroll Management System")
root.geometry("1150x650")
root.configure(bg="#eef2f7")

title = tk.Label(
    root,
    text="EMPLOYEE PAYROLL MANAGEMENT SYSTEM",
    font=("Arial", 22, "bold"),
    bg="#eef2f7",
    fg="#183153"
)
title.pack(pady=20)


# Employee Input Form
form = tk.Frame(root, bg="#eef2f7")
form.pack(pady=15)

labels = [
    "Employee Name",
    "Department",
    "Basic Salary",
    "Allowance",
    "Deduction"
]

entries = []

for i, label in enumerate(labels):
    tk.Label(
        form,
        text=label,
        font=("Arial", 10, "bold"),
        bg="#eef2f7"
    ).grid(row=0, column=i, padx=10)

    entry = tk.Entry(form, width=18, font=("Arial", 11))
    entry.grid(row=1, column=i, padx=10, pady=8)

    entries.append(entry)

name_entry, dept_entry, basic_entry, allowance_entry, deduction_entry = entries


# Buttons
button_frame = tk.Frame(root, bg="#eef2f7")
button_frame.pack(pady=15)

tk.Button(
    button_frame,
    text="Add Employee",
    command=add_employee,
    bg="#198754",
    fg="white",
    width=16
).grid(row=0, column=0, padx=8)

tk.Button(
    button_frame,
    text="View Employees",
    command=view_employees,
    bg="#0d6efd",
    fg="white",
    width=16
).grid(row=0, column=1, padx=8)

tk.Button(
    button_frame,
    text="Delete Employee",
    command=delete_employee,
    bg="#dc3545",
    fg="white",
    width=16
).grid(row=0, column=2, padx=8)

tk.Button(
    button_frame,
    text="Clear Fields",
    command=clear_fields,
    bg="#6c757d",
    fg="white",
    width=16
).grid(row=0, column=3, padx=8)


# Search Employee
search_frame = tk.Frame(root, bg="#eef2f7")
search_frame.pack(pady=10)

tk.Label(
    search_frame,
    text="Search Employee:",
    bg="#eef2f7",
    font=("Arial", 11)
).pack(side=tk.LEFT)

search_entry = tk.Entry(search_frame, width=25)
search_entry.pack(side=tk.LEFT, padx=8)

tk.Button(
    search_frame,
    text="Search",
    command=search_employee,
    bg="#183153",
    fg="white"
).pack(side=tk.LEFT)

tk.Button(
    search_frame,
    text="Show All",
    command=view_employees
).pack(side=tk.LEFT, padx=5)


# Employee Records Table
columns = (
    "ID",
    "Name",
    "Department",
    "Basic Salary",
    "Allowance",
    "Deduction",
    "Gross Salary",
    "Net Salary"
)

employee_table = ttk.Treeview(
    root,
    columns=columns,
    show="headings",
    height=12
)

for col in columns:
    employee_table.heading(col, text=col)
    employee_table.column(col, width=135, anchor="center")

employee_table.pack(
    fill=tk.BOTH,
    expand=True,
    padx=20,
    pady=20
)

# Load Existing Records
view_employees()

# Start Application
root.mainloop()

conn.close()
