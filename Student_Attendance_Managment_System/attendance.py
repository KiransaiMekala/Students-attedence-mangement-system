from datetime import date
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

try:
  cursor.execute(
      "SELECT id, student_id, attendance_date, status FROM attendance LIMIT 1"
  )
except sqlite3.OperationalError:
  cursor.execute("DROP TABLE IF EXISTS attendance")
  conn.commit()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        attendance_date TEXT,
        status TEXT,
        FOREIGN KEY(student_id) REFERENCES students(id)
    )
""")
conn.commit()

# ---------------- MAIN WINDOW ---------------- #

attendance = tk.Tk()
attendance.title("Attendance Management")
attendance.geometry("1100x650")
attendance.configure(bg="#EAF2F8")
attendance.resizable(False, False)

# ---------------- FUNCTIONS ---------------- #


def load_students():
  cursor.execute("SELECT id, name FROM students")
  rows = cursor.fetchall()
  student_list = [f"{row[0]} - {row[1]}" for row in rows]
  student_combo["values"] = student_list
  if student_list:
    student_combo.current(0)
  else:
    student_combo.set("")


def mark_attendance():
  if student_combo.get() == "":
    messagebox.showerror(
        "Error",
        "Please select a student. (Make sure students are added in Student"
        " Management first)",
    )
    return

  student_id = student_combo.get().split(" - ")[0]
  attendance_date = date_entry.get()
  status = status_combo.get()

  try:
    cursor.execute(
        """
            INSERT INTO attendance (student_id, attendance_date, status)
            VALUES (?, ?, ?)
        """,
        (student_id, attendance_date, status),
    )
    conn.commit()
    messagebox.showinfo("Success", "Attendance marked successfully.")
    load_attendance()
  except Exception as e:
    messagebox.showerror("Database Error", str(e))


def load_attendance():
  tree.delete(*tree.get_children())
  cursor.execute("""
        SELECT attendance.id, students.name, attendance.attendance_date, attendance.status
        FROM attendance
        INNER JOIN students ON attendance.student_id = students.id
        ORDER BY attendance.id DESC
    """)
  for row in cursor.fetchall():
    tree.insert("", tk.END, values=row)


def back_dashboard():
  attendance.destroy()
  os.execl(sys.executable, sys.executable, "dashboard.py")


# ---------------- TITLE ---------------- #

title = tk.Label(
    attendance,
    text="Attendance Management",
    font=("Arial", 22, "bold"),
    bg="#EAF2F8",
    fg="#154360",
)
title.pack(pady=15)

# ---------------- LEFT FRAME ---------------- #

left_frame = tk.LabelFrame(
    attendance, text="Mark Attendance", font=("Arial", 12, "bold"), padx=15, pady=15
)
left_frame.place(x=20, y=70, width=350, height=540)

# Student
tk.Label(left_frame, text="Student").grid(row=0, column=0, pady=10, sticky="w")
student_combo = ttk.Combobox(left_frame, width=28, state="readonly")
student_combo.grid(row=0, column=1)

# Date
tk.Label(left_frame, text="Date").grid(row=1, column=0, pady=10, sticky="w")
date_entry = tk.Entry(left_frame, width=30)
date_entry.grid(row=1, column=1)
date_entry.insert(0, str(date.today()))

# Status
tk.Label(left_frame, text="Status").grid(row=2, column=0, pady=10, sticky="w")
status_combo = ttk.Combobox(
    left_frame, values=["Present", "Absent"], state="readonly", width=28
)
status_combo.grid(row=2, column=1)
status_combo.current(0)

# Mark Button
tk.Button(
    left_frame,
    text="Mark Attendance",
    width=20,
    bg="green",
    fg="white",
    command=mark_attendance,
).grid(row=3, column=0, columnspan=2, pady=20)

# Back Button
tk.Button(
    left_frame,
    text="← Back",
    font=("Arial", 11, "bold"),
    width=20,
    bg="#D4AC0D",
    fg="white",
    relief="flat",
    cursor="hand2",
    command=back_dashboard,
).grid(row=4, column=0, columnspan=2, pady=10)

# ---------------- RIGHT FRAME ---------------- #

right_frame = tk.LabelFrame(
    attendance, text="Attendance Records", font=("Arial", 12, "bold")
)
right_frame.place(x=390, y=70, width=690, height=540)

columns = ("ID", "Student", "Date", "Status")
tree = ttk.Treeview(right_frame, columns=columns, show="headings", height=22)

for col in columns:
  tree.heading(col, text=col)
  tree.column(col, width=160)

tree.pack(fill="both", expand=True, padx=10, pady=10)

load_students()
load_attendance()

attendance.mainloop()