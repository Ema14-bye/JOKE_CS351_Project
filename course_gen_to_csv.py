import csv
from course_gen import course_gen

FIELDNAMES = [
    "id",
    "credits",
    "prerequisites",
    "corequisites",
    "terms",
    "offered",
    "meeting_times",
    "course_requirements",
    "priority",
    "dependents",
]


def save_courses_to_csv(size: int, filename: str = "courses.csv") -> str:
    """Generates courses and writes them to a CSV file."""
    courses = course_gen(size)

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()

        for cid, info in courses.items():
            row = {
                "id": str(info.get("id", cid)),
                "credits": info.get("credits", 3),
                "prerequisites": repr(info.get("prerequisites", [])),
                "corequisites": repr(info.get("corequisites", [])),
                "terms": repr(info.get("terms", [])),
                "offered": info.get("offered", "annual"),
                "meeting_times": repr(info.get("meeting_times", [])),
                "course_requirements": repr(info.get("course_requirements", [])),
                "priority": info.get("priority", 2),
                "dependents": repr(info.get("dependents", [])),
            }
            writer.writerow(row)

    return filename


if __name__ == "__main__":
    out_file = save_courses_to_csv(100, "courses_100.csv")
    print(f"Saved generation to {out_file}")