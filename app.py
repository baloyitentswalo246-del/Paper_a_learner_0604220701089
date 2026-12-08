
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from pathlib import Path
import zipfile

import database
from logic import validate_record, load_csv, summarize, build_learner
from game import GuessingGame

APP_DIR = Path(__file__).resolve().parent
CSV_FILE = APP_DIR / "learners.csv"

def initialise():
    database.create_table()
    if CSV_FILE.exists():
        try:
            valid, rejected = load_csv(CSV_FILE)
            database.import_records(valid)
            create_report(valid, rejected)
        except (OSError, ValueError) as exc:
            print(f"CSV could not be loaded: {exc}")
    else:
        print("learners.csv not found; continuing with saved database records.")

def create_report(valid, rejected):
    summary = summarize(valid)
    lines = [
        "LEARNER SUCCESS DESK REPORT",
        "=" * 35,
        f"Valid records: {len(valid)}",
        f"Rejected records: {len(rejected)}",
        f"PASS learners: {summary['pass_count']}",
        f"AT RISK learners: {summary['risk_count']}",
        f"Distinct programmes: {', '.join(sorted(summary['programmes']))}",
        f"Total fees: R{summary['total_fees']:.2f}",
        "",
        "REJECTED ROWS:"
    ]
    lines.extend([f"Row {line}: {reason}" for line, reason in rejected] or ["None"])
    report = APP_DIR / "report.txt"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    report.read_text(encoding="utf-8")
    with report.open("a", encoding="utf-8") as f:
        f.write(f"\nFinal summary: {len(valid)} accepted, {len(rejected)} rejected.\n")
    with zipfile.ZipFile(APP_DIR / "backup.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(report, arcname="report.txt")

class LearnerApp:
    def __init__(self, root):
        self.root = root
        root.title("Learner Success Desk")
        root.geometry("950x620")
        root.minsize(800, 540)
        self.status = tk.StringVar(value="Ready.")
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        frame = ttk.LabelFrame(self.root, text="Learner details", padding=10)
        frame.pack(fill="x", padx=10, pady=8)
        self.entries = {}
        fields = [
            ("Learner ID", "learner_id"), ("Learner name", "name"),
            ("Programme", "programme"), ("Quiz mark (0-100)", "quiz_mark"),
            ("Registration date (YYYY-MM-DD)", "registration_date")
        ]
        for i, (label, key) in enumerate(fields):
            row, col = divmod(i, 3)
            ttk.Label(frame, text=label).grid(row=row*2, column=col, sticky="w", padx=6, pady=(2,0))
            entry = ttk.Entry(frame, width=27)
            entry.grid(row=row*2+1, column=col, sticky="ew", padx=6, pady=(0,6))
            self.entries[key] = entry
        ttk.Label(frame, text="Learner type").grid(row=2, column=2, sticky="w", padx=6)
        self.type_box = ttk.Combobox(frame, values=("Standard", "Funded"), state="readonly", width=24)
        self.type_box.grid(row=3, column=2, sticky="ew", padx=6, pady=(0,6))
        self.type_box.set("Standard")
        for col in range(3):
            frame.columnconfigure(col, weight=1)

        buttons = ttk.Frame(self.root)
        buttons.pack(fill="x", padx=10, pady=4)
        actions = [
            ("Add", self.add), ("Find by ID", self.find),
            ("Update quiz mark", self.update), ("Delete", self.delete),
            ("Refresh", self.refresh), ("Summary", self.show_summary),
            ("Learning game", self.open_game), ("Clear", self.clear)
        ]
        for label, command in actions:
            ttk.Button(buttons, text=label, command=command).pack(side="left", padx=3, pady=3)

        self.tree = ttk.Treeview(self.root,
            columns=("id","name","programme","mark","type","date"),
            show="headings", height=13)
        headings = [("id","Learner ID"),("name","Name"),("programme","Programme"),
                    ("mark","Quiz mark"),("type","Type"),("date","Registration date")]
        for key, title in headings:
            self.tree.heading(key, text=title)
            self.tree.column(key, width=130, anchor="w")
        self.tree.pack(fill="both", expand=True, padx=10, pady=8)
        ttk.Label(self.root, textvariable=self.status, relief="sunken", anchor="w").pack(fill="x", side="bottom")

    def _record_from_form(self):
        return {
            "learner_id": self.entries["learner_id"].get(),
            "name": self.entries["name"].get(),
            "programme": self.entries["programme"].get(),
            "quiz_mark": self.entries["quiz_mark"].get(),
            "learner_type": self.type_box.get(),
            "date_registered_on": self.entries["registration_date"].get()
        }

    def _validated(self):
        valid, result = validate_record(self._record_from_form())
        if not valid:
            raise ValueError(result)
        return result

    def add(self):
        try:
            record = self._validated()
            database.insert_record(record)
            self.status.set("Learner added successfully.")
            self.refresh()
        except (ValueError, Exception) as exc:
            self.status.set(f"Could not add learner: {exc}")

    def find(self):
        learner_id = self.entries["learner_id"].get().strip()
        record = database.find_record(learner_id)
        if not record:
            self.status.set("Learner ID was not found.")
            return
        self._fill(record)
        self.status.set("Learner found.")

    def update(self):
        try:
            learner_id = self.entries["learner_id"].get().strip()
            mark_text = self.entries["quiz_mark"].get().strip()
            mark = int(mark_text)
            if not 0 <= mark <= 100:
                raise ValueError("Mark must be between 0 and 100.")
            if database.update_mark(learner_id, mark) == 0:
                self.status.set("Learner ID was not found.")
            else:
                self.status.set("Quiz mark updated.")
                self.refresh()
        except ValueError as exc:
            self.status.set(f"Invalid mark: {exc}")

    def delete(self):
        learner_id = self.entries["learner_id"].get().strip()
        if not learner_id:
            self.status.set("Enter a learner ID before deleting.")
            return
        if database.delete_record(learner_id):
            self.status.set("Learner deleted.")
        else:
            self.status.set("Learner ID was not found.")
        self.refresh()

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in database.select_records():
            self.tree.insert("", "end", values=(r["learner_id"], r["name"], r["programme"],
                r["quiz_mark"], r["learner_type"], r["registration_date"]))
        self.status.set(f"Loaded {len(database.select_records())} saved learner record(s).")

    def _fill(self, r):
        mapping = {"learner_id":"learner_id","name":"name","programme":"programme",
                   "quiz_mark":"quiz_mark","registration_date":"registration_date"}
        for key, dbkey in mapping.items():
            self.entries[key].delete(0, tk.END)
            self.entries[key].insert(0, str(r[dbkey]))
        self.type_box.set(r["learner_type"])

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.type_box.set("Standard")
        self.status.set("Fields cleared.")

    def show_summary(self):
        records = database.select_records()
        summary = summarize(records)
        messagebox.showinfo("Learner summary",
            f"PASS: {summary['pass_count']}\nAT RISK: {summary['risk_count']}\n"
            f"Programmes: {len(summary['programmes'])}\nTotal fees: R{summary['total_fees']:.2f}")

    def open_game(self):
        window = tk.Toplevel(self.root)
        window.title("Learning Break Challenge")
        window.geometry("350x220")
        game = GuessingGame()
        ttk.Label(window, text="Guess a number from 1 to 5. You have 3 guesses.").pack(pady=12)
        guess_entry = ttk.Entry(window)
        guess_entry.pack()
        feedback = tk.StringVar(value="Good luck!")
        ttk.Label(window, textvariable=feedback, wraplength=320).pack(pady=10)
        def submit():
            result = game.guess(guess_entry.get())
            feedback.set(result)
            if game.finished:
                submit_button.config(state="disabled")
        def new_game():
            game.new_game()
            feedback.set("New game started. You have 3 guesses.")
            guess_entry.delete(0, tk.END)
            submit_button.config(state="normal")
        submit_button = ttk.Button(window, text="Guess", command=submit)
        submit_button.pack(side="left", padx=35)
        ttk.Button(window, text="New Game", command=new_game).pack(side="left", padx=5)
 
def main():
    initialise()
    root = tk.Tk()
    LearnerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
