import calendar
import csv
from datetime import date, timedelta
import os
import sqlite3
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from nav_helper import add_back_button

# ---------------- DATABASE CONNECTION ---------------- #

DB_PATH = "database/attendance.db"


def get_db_connection():
  if not os.path.exists("database"):
    os.makedirs("database")
  return sqlite3.connect(DB_PATH)


# ---------------- MAIN WINDOW ---------------- #

report_win = tk.Tk()
report_win.title("Individual Student Attendance Report")
report_win.geometry("1100x650")
report_win.configure(bg="#EAF2F8")
report_win.resizable(False, False)

# ---------------- TOP NAVIGATION BAR ---------------- #

back_btn = add_back_button(report_win, "dashboard", text="← Back to Dashboard")
back_btn.place(x=20, y=20)

# ---------------- TITLE ---------------- #

title = tk.Label(
    report_win,
    text="Student Monthly Attendance Report",
    font=("Arial", 22, "bold"),
    bg="#EAF2F8",
    fg="#154360",
)
title.pack(pady=15)

# ---------------- FILTERS FRAME ---------------- #

filter_frame = tk.LabelFrame(
    report_win,
    text="Report Filters",
    font=("Arial", 11, "bold"),
    bg="#EAF2F8",
    padx=15,
    pady=10,
)
filter_frame.pack(fill="x", padx=20, pady=10)

# 1. Select Student Dropdown
tk.Label(
    filter_frame, text="Select Student:", bg="#EAF2F8", font=("Arial", 10, "bold")
).grid(row=0, column=0, padx=5, pady=5, sticky="w")

student_combo = ttk.Combobox(filter_frame, width=30, state="readonly")
student_combo.grid(row=0, column=1, padx=5, pady=5)

# 2. Select Month Dropdown
tk.Label(
    filter_frame, text="Select Month:", bg="#EAF2F8", font=("Arial", 10, "bold")
).grid(row=0, column=2, padx=10, pady=5, sticky="w")

months_list = [
    "All / Last 1 Month",
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]

month_combo = ttk.Combobox(
    filter_frame, values=months_list, width=18, state="readonly"
)
month_combo.grid(row=0, column=3, padx=5, pady=5)
month_combo.current(0)  # Default to "All / Last 1 Month"


def load_students_into_dropdown():
  conn = get_db_connection()
  cursor = conn.cursor()
  cursor.execute("SELECT id, roll_no, name FROM students ORDER BY name ASC")
  rows = cursor.fetchall()
  conn.close()

  students = [f"{row[0]} - {row[1]} ({row[2]})" for row in rows]
  student_combo["values"] = students


# Load students list into dropdown immediately
load_students_into_dropdown()

# ---------------- GENERATE REPORT LOGIC ---------------- #


def generate_report():
  tree.delete(*tree.get_children())
  selected_student = student_combo.get()

  if not selected_student:
    messagebox.showerror(
        "Error", "Please select a student from the dropdown list."
    )
    return

  student_id = selected_student.split(" - ")[0]
  selected_month = month_combo.get()

  today = date.today()
  current_year = today.year

  # Determine Date Range
  if selected_month == "All / Last 1 Month":
    start_date = (today - timedelta(days=30)).strftime("%Y-%m-%d")
    end_date = today.strftime("%Y-%m-%d")
  else:
    # Get numeric index of the month (1 for Jan, 2 for Feb, etc.)
    month_num = months_list.index(selected_month)
    _, last_day = calendar.monthrange(current_year, month_num)

    start_date = f"{current_year}-{month_num:02d}-01"
    end_date = f"{current_year}-{month_num:02d}-{last_day:02d}"

  # Query database for selected date range
  conn = get_db_connection()
  cursor = conn.cursor()
  cursor.execute(
      """
        SELECT attendance_date, status 
        FROM attendance 
        WHERE student_id = ? AND attendance_date BETWEEN ? AND ?
        ORDER BY attendance_date ASC
    """,
      (student_id, start_date, end_date),
  )

  rows = cursor.fetchall()
  conn.close()

  if not rows:
    lbl_summary.config(
        text=f"No attendance records found between {start_date} and {end_date}."
    )
    return

  # Calculate Attendance Summary
  total_classes = len(rows)
  present_count = sum(1 for row in rows if row[1] == "Present")
  absent_count = sum(1 for row in rows if row[1] == "Absent")
  percentage = (
      (present_count / total_classes * 100) if total_classes > 0 else 0.0
  )

  # Populate Treeview
  for row in rows:
    att_date, status = row
    tree.insert("", tk.END, values=(att_date, status))

  # Update UI Summary Banner
  lbl_summary.config(
      text=(
          f"Period: {start_date} to {end_date} | Total Classes: {total_classes}"
          f" | Present: {present_count} | Absent: {absent_count} | Overall:"
          f" {percentage:.1f}%"
      )
  )


def export_to_csv():
  if not tree.get_children():
    messagebox.showwarning("Warning", "No report data available to export.")
    return

  selected_student = student_combo.get()
  file_path = filedialog.asksaveasfilename(
      defaultextension=".csv",
      filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
      title="Save Attendance Report As",
  )

  if file_path:
    try:
      with open(file_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        # Write metadata & headers
        writer.writerow(["Student:", selected_student])
        writer.writerow([lbl_summary.cget("text")])
        writer.writerow([])
        writer.writerow(["Date", "Status"])

        for row_id in tree.get_children():
          writer.writerow(tree.item(row_id)["values"])

      messagebox.showinfo(
          "Success", f"Report exported successfully to:\n{file_path}"
      )
    except Exception as e:
      messagebox.showerror("Export Error", str(e))


# Action Buttons
btn_search = tk.Button(
    filter_frame,
    text="Search Report",
    bg="#2874A6",
    fg="white",
    font=("Arial", 10, "bold"),
    command=generate_report,
)
btn_search.grid(row=0, column=4, padx=10, pady=5)

btn_export = tk.Button(
    filter_frame,
    text="Export to CSV",
    bg="#239B56",
    fg="white",
    font=("Arial", 10, "bold"),
    command=export_to_csv,
)
btn_export.grid(row=0, column=5, padx=10, pady=5)

# ---------------- SUMMARY DISPLAY BANNER ---------------- #

lbl_summary = tk.Label(
    report_win,
    text="Select a student and click 'Search Report' to view attendance.",
    bg="#EAF2F8",
    font=("Arial", 11, "bold"),
    fg="#154360",
)
lbl_summary.pack(pady=5)

# ---------------- TABLE FRAME ---------------- #

table_frame = tk.Frame(report_win, bg="#EAF2F8")
table_frame.pack(fill="both", expand=True, padx=20, pady=10)

columns = ("Date", "Status")
tree = ttk.Treeview(table_frame, columns=columns, show="headings")

tree.heading("Date", text="Date")
tree.column("Date", width=300, anchor="center")

tree.heading("Status", text="Attendance Status")
tree.column("Status", width=300, anchor="center")

# Vertical Scrollbar
scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)

tree.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

report_win.mainloop()