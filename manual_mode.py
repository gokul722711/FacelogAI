# manual mode.py
import tkinter as tk
from pathlib import Path
import pandas as pd
import datetime
from utils import show_popup
from config import ATTENDANCE_DIR

def manually_fill():
    ts = datetime.datetime.now()
    date_str = ts.strftime("%Y_%m_%d")
    time_str = ts.strftime("%H-%M-%S")

    records = []

    def start_fill():
        sub = SUB_ENTRY.get().strip()
        if not sub:
            show_popup("Input required", "Please enter subject name")
            return
        open_manual_window(sub)

    def open_manual_window(subject):
        mw = tk.Tk()
        mw.title("Manual attendance for " + subject)
        mw.geometry("880x470")

        tk.Label(mw, text=f"Manually add attendance for {subject}", font=("times", 16)).pack(pady=8)
        frame = tk.Frame(mw)
        frame.pack(pady=6)

        tk.Label(frame, text="Enrollment:", font=("times", 12)).grid(row=0, column=0, padx=8, pady=6)
        enr_entry = tk.Entry(frame, font=("times", 12))
        enr_entry.grid(row=0, column=1, pady=6)

        tk.Label(frame, text="Student name:", font=("times", 12)).grid(row=1, column=0, padx=8, pady=6)
        stu_entry = tk.Entry(frame, font=("times", 12))
        stu_entry.grid(row=1, column=1, pady=6)

        msg_label = tk.Label(mw, text="", fg="green")
        msg_label.pack(pady=6)

        def add_record():
            enr = enr_entry.get().strip()
            stu = stu_entry.get().strip()
            if not enr or not stu:
                show_popup("Input required", "Please enter both enrollment and student name")
                return
            records.append({"Enrollment": enr, "Name": stu, date_str: 1})
            enr_entry.delete(0, tk.END)
            stu_entry.delete(0, tk.END)
            msg_label.configure(text=f"Added: {enr} - {stu}")

        def save_csv():
            if not records:
                msg_label.configure(text="No records to save", fg="red")
                return
            df = pd.DataFrame(records)
            folder = Path(ATTENDANCE_DIR) / "Manual"
            folder.mkdir(parents=True, exist_ok=True)
            csv_name = folder / f"{subject}_{date_str}_{time_str}.csv"
            df.to_csv(csv_name, index=False)
            msg_label.configure(text=f"CSV saved at {csv_name}", fg="green")
            show_popup("CSV created", f"CSV created at {csv_name}")

        tk.Button(mw, text="Add", command=add_record, bg="lime", width=12).pack(pady=6)
        tk.Button(mw, text="Save CSV", command=save_csv, bg="red", width=12).pack(pady=6)

        mw.mainloop()

    root = tk.Tk()
    root.title("Enter subject name...")
    root.geometry("580x320")
    tk.Label(root, text="Enter Subject", font=("times", 15)).place(x=30, y=100)
    global SUB_ENTRY
    SUB_ENTRY = tk.Entry(root, width=20, font=("times", 23))
    SUB_ENTRY.place(x=250, y=105)
    tk.Button(root, text="Fill Attendance", command=start_fill, width=20, bg="deep pink").place(x=250, y=160)
    root.mainloop()
