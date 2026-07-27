import os
import sys
import tkinter as tk
from nav_helper import add_back_button

# ---------------- FUNCTIONS ---------------- #


def open_student():
  dashboard.destroy()
  os.execl(sys.executable, sys.executable, "student.py")


def open_attendance():
  dashboard.destroy()
  os.execl(sys.executable, sys.executable, "attendance.py")


def open_report():
  dashboard.destroy()
  os.execl(sys.executable, sys.executable, "report.py")


# ---------------- DASHBOARD WINDOW ---------------- #

dashboard = tk.Tk()
dashboard.title("Admin Dashboard")
dashboard.geometry("900x600")
dashboard.configure(bg="#EAF2F8")
dashboard.resizable(False, False)

# ---------------- TOP NAVIGATION BAR ---------------- #
# Pressing this returns to main.py (Login Screen)
back_btn = add_back_button(dashboard, "main", text="← Logout")
back_btn.place(x=20, y=20)

# ---------------- TITLE ---------------- #

title = tk.Label(
    dashboard,
    text="Admin Dashboard",
    font=("Arial", 24, "bold"),
    bg="#EAF2F8",
    fg="#154360",
)
title.pack(pady=40)

# ---------------- BUTTON FRAME ---------------- #

frame = tk.Frame(dashboard, bg="#EAF2F8")
frame.pack(pady=10)

# Student Management Button
tk.Button(
    frame,
    text="Student Management",
    width=25,
    height=2,
    font=("Arial", 12, "bold"),
    bg="#2874A6",
    fg="white",
    command=open_student,
).pack(pady=10)

# Attendance Button
tk.Button(
    frame,
    text="Attendance",
    width=25,
    height=2,
    font=("Arial", 12, "bold"),
    bg="#239B56",
    fg="white",
    command=open_attendance,
).pack(pady=10)

# Reports Button
tk.Button(
    frame,
    text="Reports",
    width=25,
    height=2,
    font=("Arial", 12, "bold"),
    bg="#CA6F1E",
    fg="white",
    command=open_report,
).pack(pady=10)

# Exit Button
tk.Button(
    frame,
    text="Exit",
    width=25,
    height=2,
    font=("Arial", 12, "bold"),
    bg="#C0392B",
    fg="white",
    command=dashboard.destroy,
).pack(pady=10)

dashboard.mainloop()