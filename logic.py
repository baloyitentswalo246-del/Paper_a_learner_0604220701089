
import csv
from array import array
from datetime import date, timedelta

APP_SETTINGS = ("PASS_MARK=60", "FOLLOW_UP_DAYS=14")

class Learner:
    def __init__(self, learner_id, name, programme, quiz_mark, learner_type, registration_date):
        self.learner_id = str(learner_id).strip()
        self.name = " ".join(str(name).split())
        self.programme = str(programme).strip().title()
        self.learner_type = str(learner_type).strip().title()
        self.registration_date = date.fromisoformat(str(registration_date))
        self.quiz_mark = quiz_mark

    @property
    def quiz_mark(self):
        return self.__quiz_mark

    @quiz_mark.setter
    def quiz_mark(self, value):
        if isinstance(value, bool):
            raise ValueError("Quiz mark must be a whole number from 0 to 100.")
        try:
            number = int(value)
        except (TypeError, ValueError):
            raise ValueError("Quiz mark must be a whole number from 0 to 100.")
        if str(value).strip() not in (str(number), f"{number}.0") or not 0 <= number <= 100:
            raise ValueError("Quiz mark must be a whole number from 0 to 100.")
        self.__quiz_mark = number

    def calculate_fee(self):
        return 500.00

    def outcome(self):
        return "PASS" if self.quiz_mark >= 60 else "AT RISK"

    def follow_up_date(self):
        return self.registration_date + timedelta(days=14)

    def to_dict(self):
        return {
            "learner_id": self.learner_id, "name": self.name,
            "programme": self.programme, "quiz_mark": self.quiz_mark,
            "learner_type": self.learner_type,
            "registration_date": self.registration_date.isoformat(),
            "outcome": self.outcome(), "fee": self.calculate_fee(),
            "follow_up_date": self.follow_up_date().isoformat()
        }

class FundedLearner(Learner):
    def calculate_fee(self):
        return 250.00

def validate_record(record):
    required = ("learner_id", "name", "programme", "quiz_mark",
                "learner_type", "date_registered_on")
    for field in required:
        if field not in record or record[field] is None or not str(record[field]).strip():
            return False, f"Missing required field: {field}"
    learner_type = str(record["learner_type"]).strip().title()
    if learner_type not in ("Standard", "Funded"):
        return False, "Learner type must be Standard or Funded."
    try:
        mark_text = str(record["quiz_mark"]).strip()
        mark = int(mark_text)
        if str(mark) != mark_text or not 0 <= mark <= 100:
            raise ValueError
    except (TypeError, ValueError):
        return False, "Quiz mark must be a whole number from 0 to 100."
    try:
        reg_date = date.fromisoformat(str(record["date_registered_on"]).strip())
    except ValueError:
        return False, "Registration date must use YYYY-MM-DD."
    name = " ".join(str(record["name"]).split())
    programme = " ".join(str(record["programme"]).split()).title()
    if not name or not programme:
        return False, "Name and programme cannot be blank."
    return True, {
        "learner_id": str(record["learner_id"]).strip(),
        "name": name, "programme": programme, "quiz_mark": mark,
        "learner_type": learner_type, "registration_date": reg_date.isoformat()
    }

def build_learner(record):
    cls = FundedLearner if record["learner_type"] == "Funded" else Learner
    return cls(record["learner_id"], record["name"], record["programme"],
               record["quiz_mark"], record["learner_type"], record["registration_date"])

def calculate_outcome(record):
    learner = build_learner(record)
    return {
        "status": learner.outcome(), "fee": learner.calculate_fee(),
        "follow_up": learner.follow_up_date().isoformat()
    }

def load_csv(path):
    accepted, rejected = [], []
    with open(path, newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        for line_number, row in enumerate(reader, start=2):
            valid, result = validate_record(row)
            if valid:
                accepted.append(result)
            else:
                rejected.append((line_number, result))
    return accepted, rejected

def summarize(records):
    pass_count = risk_count = 0
    total_fees = 0.0
    programmes = set()
    marks = array("i")
    output = []
    for record in records:
        learner = build_learner(record)
        status = learner.outcome()
        if status == "PASS":
            pass_count += 1
        else:
            risk_count += 1
        total_fees += learner.calculate_fee()
        programmes.add(learner.programme)
        marks.append(learner.quiz_mark)
        output.append(learner.to_dict())
    return {
        "records": output, "pass_count": pass_count, "risk_count": risk_count,
        "programmes": programmes, "total_fees": total_fees,
        "mark_count": len(marks), "mark_total": sum(marks)
    }
