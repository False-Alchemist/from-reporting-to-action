"""Generate fictional monthly expectations and receipt dates."""
import csv
from datetime import date, timedelta
from pathlib import Path

# Days relative to the deadline. None represents an unreceived report.
OFFSETS = {
    1: [-2, 1, 0, -1, -2, None, -3, 0, -1, -1, 3, -2],
    2: [-1, 2, -1, 0, -2, -1, -3, 0, None, -1, 0, -2],
    3: [-2, 4, None, -1, 0, 2, -1, -2, None, -2, 0, -1],
}

if __name__ == "__main__":
    with (Path(__file__).parent / "data/synthetic_reports.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["unit", "period", "due", "received"])
        for month, offsets in OFFSETS.items():
            due = date(2025, month + 1, 5)
            for number, offset in enumerate(offsets, 1):
                receipt = due + timedelta(days=offset) if offset is not None else ""
                writer.writerow([f"Demo {number:02}", f"2025-{month:02}", due, receipt])
