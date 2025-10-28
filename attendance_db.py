# attendance_db.py
import pandas as pd
from pathlib import Path
from utils import logger, show_popup
import config
import re

def _is_date_col(colname):
    return bool(re.match(r"\d{4}-\d{2}-\d{2}", colname))

def calculate_attendance(subject: str):
    subject = str(subject).strip()
    if not subject:
        raise ValueError("Subject required")
    folder = Path(config.ATTENDANCE_DIR) / subject
    if not folder.exists():
        raise FileNotFoundError(f"No attendance folder for {subject}")
    filenames = sorted(folder.glob(f"{subject}_*.csv"))
    if not filenames:
        raise FileNotFoundError("No attendance files found for subject")
    dfs = []
    for f in filenames:
        try:
            df = pd.read_csv(f)
            dfs.append(df)
        except Exception as e:
            logger.warning("Skipping unreadable file %s: %s", f, e)
    if not dfs:
        raise RuntimeError("No valid attendance files to merge")
    merged = dfs[0]
    for d in dfs[1:]:
        merged = pd.merge(merged, d, how="outer")
    merged.fillna(0, inplace=True)
    date_cols = [c for c in merged.columns if _is_date_col(c)]
    if not date_cols:
        raise RuntimeError("No date columns found in attendance records")
    merged["Attendance"] = merged[date_cols].astype(float).mean(axis=1) * 100
    merged["Attendance"] = merged["Attendance"].round(0).astype(int).astype(str) + "%"
    out_file = folder / "attendance_summary.csv"
    merged.to_csv(out_file, index=False)
    show_popup("Attendance Summary", f"Saved summary to {out_file}")
    return str(out_file)
