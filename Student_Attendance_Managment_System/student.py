import os
import sqlite3
import sys
import tkinter as tk
from tkinter import messagebox, ttk

# ---------------- DATABASE ---------------- #

if not os.path.exists("database"):
  os.makedirs("database")

conn = sqlite3.connect("database/attendance.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        roll_no TEXT,
        department TEXT,
        year TEXT,
        mobile TEXT
    )
""")
conn.commit()

# ---------------- WINDOW ---------------- #

student = tk.Tk()
student.title("Student Management")
student.geometry("1200x700")
student.configure(bg="#EAF2F8")
student.resizable(False, False)

# ---------------- FUNCTIONS ---------------- #


def clear_fields():
  for item in tree.selection():
    tree.selection_remove(item)

  name_entry.delete(0, tk.END)
  roll_entry.delete(0, tk.END)
  dept_entry.delete(0, tk.END)
  year_entry.delete(0, tk.END)
  mobile_entry.delete(0, tk.END)
  if hasattr(student, "selected_id"):
    student.selected_id = None


def load_students():
  tree.delete(*tree.get_children())
  cursor.execute("SELECT * FROM students ORDER BY id")
  rows = cursor.fetchall()
  for row in rows:
    tree.insert("", tk.END, values=row)


def add_student():
  if (
      name_entry.get() == ""
      or roll_entry.get() == ""
      or dept_entry.get() == ""
      or year_entry.get() == ""
      or mobile_entry.get() == ""
  ):
    messagebox.showerror("Error", "Please fill all fields.")
    return

  try:
    cursor.execute(
        """
            INSERT INTO students (name, roll_no, department, year, mobile)
            VALUES (?,?,?,?,?)
        """,
        (
            name_entry.get(),
            roll_entry.get(),
            dept_entry.get(),
            year_entry.get(),
            mobile_entry.get(),
        ),
    )
    conn.commit()
    messagebox.showinfo("Success", "Student added successfully.")
    clear_fields()
    load_students()
  except Exception as e:
    messagebox.showerror("Database Error", str(e))


def select_student(event):
  selected_items = tree.selection()
  if not selected_items:
    return

  values = tree.item(selected_items[0])["values"]

  name_entry.delete(0, tk.END)
  name_entry.insert(0, values[1])

  roll_entry.delete(0, tk.END)
  roll_entry.insert(0, values[2])

  dept_entry.delete(0, tk.END)
  dept_entry.insert(0, values[3])

  year_entry.delete(0, tk.END)
  year_entry.insert(0, values[4])

  mobile_entry.delete(0, tk.END)
  mobile_entry.insert(0, values[5])

  student.selected_id = values[0]


def update_student():
  if not hasattr(student, "selected_id") or student.selected_id is None:
    messagebox.showerror("Error", "Please select a student from the table first.")
    return

  try:
    cursor.execute(
        """
            UPDATE students
            SET name=?, roll_no=?, department=?, year=?, mobile=?
            WHERE id=?
        """,
        (
            name_entry.get(),
            roll_entry.get(),
            dept_entry.get(),
            year_entry.get(),
            mobile_entry.get(),
            student.selected_id,
        ),
    )
    conn.commit()
    messagebox.showinfo("Success", "Student updated successfully.")
    clear_fields()
    load_students()
  except Exception as e:
    messagebox.showerror("Database Error", str(e))


def delete_student():
  if not hasattr(student, "selected_id") or student.selected_id is None:
    messagebox.showerror("Error", "Please select a student from the table first.")
    return

  cursor.execute("DELETE FROM students WHERE id=?", (student.selected_id,))
  conn.commit()
  messagebox.showinfo("Success", "Student deleted successfully.")
  clear_fields()
  load_students()


def back_to_dashboard():
  student.destroy()
  os.execl(sys.executable, sys.executable, "dashboard.py")


# ---------------- TITLE & UI ---------------- #

title = tk.Label(
    student,
    text="Student Management System",
    font=("Arial", 22, "bold"),
    bg="#EAF2F8",
    fg="#154360",
)
title.pack(pady=15)

left_frame = tk.LabelFrame(
    student, text="Student Details", font=("Arial", 12, "bold"), padx=15, pady=15
)
left_frame.place(x=20, y=70, width=320, height=580)

# Form fields
tk.Label(left_frame, text="Name").grid(row=0, column=0, pady=10, sticky="w")
name_entry = tk.Entry(left_frame, width=25)
name_entry.grid(row=0, column=1)

tk.Label(left_frame, text="Roll No").grid(row=1, column=0, pady=10, sticky="w")
roll_entry = tk.Entry(left_frame, width=25)
roll_entry.grid(row=1, column=1)

tk.Label(left_frame, text="Department").grid(
    row=2, column=0, pady=10, sticky="w"
)
dept_entry = tk.Entry(left_frame, width=25)
dept_entry.grid(row=2, column=1)

tk.Label(left_frame, text="Year").grid(row=3, column=0, pady=10, sticky="w")
year_entry = tk.Entry(left_frame, width=25)
year_entry.grid(row=3, column=1)

tk.Label(left_frame, text="Mobile").grid(row=4, column=0, pady=10, sticky="w")
mobile_entry = tk.Entry(left_frame, width=25)
mobile_entry.grid(row=4, column=1)

# Action Buttons
tk.Button(
    left_frame,
    text="Add Student",
    width=15,
    bg="green",
    fg="white",
    command=add_student,
).grid(row=5, column=0, pady=15)

tk.Button(
    left_frame,
    text="Update",
    width=15,
    bg="blue",
    fg="white",
    command=update_student,
).grid(row=5, column=1)

tk.Button(
    left_frame,
    text="Delete",
    width=15,
    bg="red",
    fg="white",
    command=delete_student,
).grid(row=6, column=0, pady=10)

tk.Button(left_frame, text="Clear", width=15, command=clear_fields).grid(
    row=6, column=1
)

# Back Button
tk.Button(
    left_frame,
    text="← Back",
    font=("Arial", 11, "bold"),
    width=15,
    bg="#D4AC0D",
    fg="white",
    relief="flat",
    cursor="hand2",
    command=back_to_dashboard,
).grid(row=7, column=0, columnspan=2, pady=15)

# ---------------- SEARCH & TABLE ---------------- #


def search_student():
  keyword = search_entry.get().strip()
  tree.delete(*tree.get_children())
  if keyword == "":
    load_students()
    return

  cursor.execute(
      """
        SELECT * FROM students
        WHERE name LIKE ? OR roll_no LIKE ? OR department LIKE ? OR year LIKE ?
    """,
      (
          "%" + keyword + "%",
          "%" + keyword + "%",
          "%" + keyword + "%",
          "%" + keyword + "%",
      ),
  )
  for row in cursor.fetchall():
    tree.insert("", tk.END, values=row)


right_frame = tk.LabelFrame(
    student, text="Student Records", font=("Arial", 12, "bold")
)
right_frame.place(x=360, y=70, width=820, height=580)

tk.Label(right_frame, text="Search").grid(row=0, column=0, padx=10, pady=10)
search_entry = tk.Entry(right_frame, width=30)
search_entry.grid(row=0, column=1)
tk.Button(right_frame, text="Search", command=search_student).grid(
    row=0, column=2, padx=10
)

columns = ("ID", "Name", "Roll No", "Department", "Year", "Mobile")
tree = ttk.Treeview(right_frame, columns=columns, show="headings", height=22)

for col in columns:
  tree.heading(col, text=col)
  tree.column(col, width=120)

tree.grid(row=1, column=0, columnspan=3, sticky="nsew", padx=10, pady=10)
tree.bind("<<TreeviewSelect>>", select_student)

load_students()
student.mainloop()