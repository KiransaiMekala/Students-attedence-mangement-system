import os
import sys
import tkinter as tk
from tkinter import messagebox

# ---------------- LOGIN FUNCTION ---------------- #


def login():
  username = username_entry.get().strip()
  password = password_entry.get().strip()

  if username == "admin" and password == "admin123":
    root.destroy()
    os.execl(sys.executable, sys.executable, "dashboard.py")
  else:
    messagebox.showerror("Login Failed", "Invalid Username or Password")


# ---------------- MAIN WINDOW ---------------- #

root = tk.Tk()
root.title("Student Attendance Management System")
root.geometry("900x600")
root.configure(bg="#EAF2F8")
root.resizable(False, False)

# ---------------- TITLE ---------------- #

title = tk.Label(
    root,
    text="Student Attendance Management System",
    font=("Arial", 24, "bold"),
    bg="#EAF2F8",
    fg="#154360",
)
title.pack(pady=30)

# ---------------- LOGIN FRAME ---------------- #

login_frame = tk.Frame(root, bg="white", bd=2, relief="ridge", padx=20, pady=20)
login_frame.pack(pady=40)

heading = tk.Label(
    login_frame,
    text="Admin Login",
    font=("Arial", 18, "bold"),
    bg="white",
    fg="#154360",
)
heading.grid(row=0, column=0, columnspan=2, pady=20)

# Username
tk.Label(login_frame, text="Username", bg="white", font=("Arial", 12)).grid(
    row=1, column=0, padx=10, pady=10
)

username_entry = tk.Entry(login_frame, width=25, font=("Arial", 12))
username_entry.grid(row=1, column=1)

# Password
tk.Label(login_frame, text="Password", bg="white", font=("Arial", 12)).grid(
    row=2, column=0, padx=10, pady=10
)

password_entry = tk.Entry(login_frame, width=25, show="*", font=("Arial", 12))
password_entry.grid(row=2, column=1)

# Login Button
login_btn = tk.Button(
    login_frame,
    text="Login",
    width=20,
    bg="#2874A6",
    fg="white",
    font=("Arial", 11, "bold"),
    command=login,
)
login_btn.grid(row=3, column=0, columnspan=2, pady=20)

root.mainloop()