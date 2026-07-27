import os
import sys
import tkinter as tk


def add_back_button(
    parent_window, target_module_name, text="← Back", bg="#D4AC0D"
):
  """Safely destroys the current window and opens the target module file."""

  def go_back():
    parent_window.destroy()
    target_file = (
        target_module_name
        if target_module_name.endswith(".py")
        else f"{target_module_name}.py"
    )
    os.execl(sys.executable, sys.executable, target_file)

  back_btn = tk.Button(
      parent_window,
      text=text,
      font=("Arial", 11, "bold"),
      bg=bg,
      fg="white",
      relief="flat",
      cursor="hand2",
      command=go_back,
  )
  return back_btn