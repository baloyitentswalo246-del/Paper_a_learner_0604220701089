# Learner Success Desk – Practical FISA Project

## Files
- `app.py` – Tkinter application entry point.
- `logic.py` – CSV validation, business rules, classes and summary calculations.
- `database.py` – SQLite table and CRUD functions.
- `game.py` – three-guess number game.
- `offline_api.py` – GET, POST, PUT and DELETE examples for inspection only.
- `learners.csv` – starter data used by this project.
- `report.txt`, `backup.zip`, `learner.db` – generated output/database files.

## Processing plan
Input CSV or GUI fields → trim and validate required text, whole-number mark (0–100), learner type and YYYY-MM-DD date → calculate PASS/AT RISK, fee and follow-up date (14 days) → store records in SQLite → display saved records, summary and learning game in Tkinter.

## Business rules
- Quiz mark must be a whole number from 0 to 100.
- Mark >= 60 is PASS; otherwise AT RISK.
- Standard fee is R500.00; Funded fee is R250.00.
- Follow-up date is registration date plus 14 days.

## Data structures and OOP
Accepted records are processed as dictionaries in a list. A set stores distinct programmes, a tuple stores fixed settings, and `array('i')` stores validated integer marks. `Learner` has a validated private mark property; `FundedLearner` inherits from it and overrides `calculate_fee()`.

## Foreseeable errors and handling
1. A non-numeric or out-of-range mark is rejected with a clear validation reason.
2. A malformed date or missing required CSV value is rejected rather than stopping the import.
3. A duplicate learner ID is ignored by SQLite's `INSERT OR IGNORE`.
4. Database failures are rolled back and connections are closed using context managers.

## Git evidence
Run these commands locally in the project folder:
```bash
git init
git add .
git commit -m "Add initial project stracture"
git add .
git commit -m "Created and updated README.md"
git add .
git commit -m "Done with the project"
git log --oneline
```
A local Git repository is included with two commits documenting project setup and the completed features. Use `git log --oneline` to inspect it.

## Running
1. Install Python 3.
2. Open this folder in VS Code.
3. Select a Python 3 interpreter.
4. Run `python app.py`.
5. The first run creates `learner.db`, `report.txt` and `backup.zip` and imports valid CSV rows once.

## Test record
Expected from the three valid starter records:
- PASS = 2
- AT RISK = 1
- Total fees = R1 000.00
- Rejected CSV rows = 1 (the sample row with `not-a-mark`)

Checks performed while preparing this solution:
- Valid calculations: PASS = 2, AT RISK = 1, fees = R1 000.00.
- Invalid CSV mark: `not-a-mark` rejected with a reason.
- SQLite: add/find/update/delete functions exercised against a temporary test database.
- Game: valid guesses, invalid guesses, three-attempt loss and restart logic checked.
- Python files compile successfully.

GUI launch is not verified in this environment; run it on your computer with a graphical desktop to confirm Tkinter behaviour.


## Version history
The second local commit adds the generated database/report/backup and final project documentation.
