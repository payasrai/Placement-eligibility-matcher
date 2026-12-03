"""Internship and Placement Eligibility Matcher — Milestone 2.
CSV-backed CLI application for student/company records, eligibility,
skill matching, weighted ranking, reverse matching and placement analytics.
"""
import csv
import os
from datetime import datetime

STUDENT_FILE = "students.csv"
COMPANY_FILE = "companies.csv"
REPORT_FILE = "placement_report.txt"
STUDENT_FIELDS = ["roll_no", "name", "branch", "cgpa", "backlogs", "skills"]
COMPANY_FIELDS = ["company", "role", "min_cgpa", "branches", "max_backlogs", "skills", "package_lpa"]
BRANCHES = ["cse", "it", "ece", "eee", "mech", "civil"]
SKILL_WEIGHT, CGPA_WEIGHT = 0.6, 0.4

SAMPLE_COMPANIES = [
    ["TechNova", "Software Engineer", 7.0, "cse;it;ece", 0, "python;sql;dsa", 8.5],
    ["DataWorks", "Data Analyst", 6.5, "cse;it;ece;eee", 1, "python;sql;excel", 6.0],
    ["BuildCorp", "Site Engineer", 6.0, "civil;mech", 1, "autocad;excel", 4.5],
    ["CircuitPro", "Hardware Engineer", 7.5, "ece;eee", 0, "embedded;c;circuits", 7.0],
    ["WebCraft", "Web Developer", 6.0, "cse;it", 2, "html;css;javascript", 5.5],
]
SAMPLE_STUDENTS = [
    ["21CS001", "Aarav Sharma", "cse", 8.4, 0, "python;sql;dsa"],
    ["21IT014", "Diya Verma", "it", 7.2, 1, "html;css;javascript;python"],
    ["21EC007", "Rohan Gupta", "ece", 7.8, 0, "embedded;c;circuits"],
    ["21ME022", "Kabir Singh", "mech", 6.3, 1, "autocad;excel"],
    ["21CE009", "Neha Iyer", "civil", 5.8, 0, "autocad"],
    ["21EE003", "Sneha Patel", "eee", 6.9, 2, "excel;circuits"],
]

def parse_list(value):
    return list(dict.fromkeys(x.strip().lower() for x in value.split(";") if x.strip()))

def join_list(items):
    return ";".join(items)

def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write_csv(path, fields, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        writer.writerows(rows)

def ensure_data_files():
    if not os.path.exists(COMPANY_FILE):
        write_csv(COMPANY_FILE, COMPANY_FIELDS, SAMPLE_COMPANIES)
    if not os.path.exists(STUDENT_FILE):
        write_csv(STUDENT_FILE, STUDENT_FIELDS, SAMPLE_STUDENTS)

def load_students():
    result = []
    for r in read_csv(STUDENT_FILE):
        try:
            result.append({"roll_no": r["roll_no"].strip().upper(), "name": r["name"].strip(),
                "branch": r["branch"].strip().lower(), "cgpa": float(r["cgpa"]),
                "backlogs": int(r["backlogs"]), "skills": parse_list(r["skills"])})
        except (KeyError, ValueError, AttributeError):
            print("Warning: skipped a corrupted student row.")
    return result

def load_companies():
    result = []
    for r in read_csv(COMPANY_FILE):
        try:
            result.append({"company": r["company"].strip(), "role": r["role"].strip(),
                "min_cgpa": float(r["min_cgpa"]), "branches": parse_list(r["branches"]),
                "max_backlogs": int(r["max_backlogs"]), "skills": parse_list(r["skills"]),
                "package": float(r["package_lpa"])})
        except (KeyError, ValueError, AttributeError):
            print("Warning: skipped a corrupted company row.")
    return result

def save_students(students):
    rows = [[s["roll_no"], s["name"], s["branch"], s["cgpa"], s["backlogs"], join_list(s["skills"])] for s in students]
    write_csv(STUDENT_FILE, STUDENT_FIELDS, rows)

def save_companies(companies):
    rows = [[c["company"], c["role"], c["min_cgpa"], join_list(c["branches"]), c["max_backlogs"], join_list(c["skills"]), c["package"]] for c in companies]
    write_csv(COMPANY_FILE, COMPANY_FIELDS, rows)

def get_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty.")

def get_number(prompt, low, high, as_int=False):
    while True:
        try:
            value = int(input(prompt).strip()) if as_int else float(input(prompt).strip())
            if low <= value <= high:
                return value
        except ValueError:
            pass
        print(f"Enter a valid value from {low} to {high}.")

def get_yes_no(prompt):
    while True:
        value = input(prompt + " (y/n): ").strip().lower()
        if value in ("y", "yes"): return True
        if value in ("n", "no"): return False
        print("Please enter y or n.")

def get_branch():
    print("Branches:", ", ".join(BRANCHES))
    while True:
        value = input("Branch: ").strip().lower()
        if value in BRANCHES: return value
        print("Choose a listed branch.")

def get_branches():
    print("Branches:", ", ".join(BRANCHES))
    while True:
        values = list(dict.fromkeys(x.strip().lower() for x in input("Allowed branches (comma separated): ").split(",") if x.strip()))
        if values and all(x in BRANCHES for x in values): return values
        print("Enter valid branches.")

def get_skills(prompt="Skills (comma separated): "):
    while True:
        values = list(dict.fromkeys(x.strip().lower() for x in input(prompt).replace(";", ",").split(",") if x.strip()))
        if values: return values
        print("Enter at least one skill.")

def find_student(students, roll_no):
    return next((s for s in students if s["roll_no"] == roll_no), None)

def check_eligibility(student, company):
    reasons = []
    if student["cgpa"] < company["min_cgpa"]:
        reasons.append(f"CGPA {student['cgpa']} is below required {company['min_cgpa']}")
    if student["branch"] not in company["branches"]:
        reasons.append(f"Branch {student['branch'].upper()} is not allowed")
    if student["backlogs"] > company["max_backlogs"]:
        reasons.append(f"{student['backlogs']} backlogs exceed limit {company['max_backlogs']}")
    return not reasons, reasons

def skill_match(student, company):
    needed = company["skills"]
    if not needed: return 100.0, []
    missing = [skill for skill in needed if skill not in student["skills"]]
    return round((len(needed)-len(missing))/len(needed)*100, 1), missing

def calculate_score(student, company):
    skill_percent, _ = skill_match(student, company)
    return round(skill_percent*SKILL_WEIGHT + (student["cgpa"]/10*100)*CGPA_WEIGHT, 1)

def get_matches(student, companies):
    eligible, rejected = [], []
    for company in companies:
        ok, reasons = check_eligibility(student, company)
        if ok:
            percent, missing = skill_match(student, company)
            eligible.append({"company": company, "score": calculate_score(student, company), "percent": percent, "missing": missing})
        else:
            rejected.append((company, reasons))
    eligible.sort(key=lambda x: (x["score"], x["company"]["package"]), reverse=True)
    return eligible, rejected

def count_skill_gaps(matches):
    counts = {}
    for match in matches:
        for skill in match["missing"]:
            counts[skill] = counts.get(skill, 0) + 1
    return sorted(counts.items(), key=lambda x: (-x[1], x[0]))

def add_student():
    students = load_students()
    roll = get_text("Roll number: ").upper()
    if find_student(students, roll):
        print("That roll number already exists."); return
    name = get_text("Name: ")
    branch = get_branch()
    cgpa = get_number("CGPA (0-10): ", 0, 10)
    backlogs = get_number("Active backlogs: ", 0, 50, True)
    skills = get_skills()
    students.append({"roll_no": roll, "name": name, "branch": branch, "cgpa": cgpa, "backlogs": backlogs, "skills": skills})
    save_students(students); print("Student added.")

def view_students():
    students = load_students()
    if not students: print("No students found."); return
    for s in students:
        print(f"{s['roll_no']} | {s['name']} | {s['branch'].upper()} | CGPA {s['cgpa']} | Backlogs {s['backlogs']} | {', '.join(s['skills'])}")

def update_student():
    students = load_students()
    student = find_student(students, get_text("Roll number to update: ").upper())
    if not student: print("Student not found."); return
    student["name"] = get_text(f"Name [{student['name']}]: ")
    student["branch"] = get_branch()
    student["cgpa"] = get_number("CGPA (0-10): ", 0, 10)
    student["backlogs"] = get_number("Active backlogs: ", 0, 50, True)
    student["skills"] = get_skills()
    save_students(students); print("Student updated.")

def delete_student():
    students = load_students()
    roll = get_text("Roll number to delete: ").upper()
    updated = [s for s in students if s["roll_no"] != roll]
    if len(updated) == len(students): print("Student not found."); return
    save_students(updated); print("Student deleted.")

def add_company():
    companies = load_companies()
    company = {"company": get_text("Company name: "), "role": get_text("Role: "),
        "min_cgpa": get_number("Minimum CGPA: ", 0, 10), "branches": get_branches(),
        "max_backlogs": get_number("Maximum backlogs: ", 0, 50, True),
        "skills": get_skills(), "package": get_number("Package (LPA): ", 0, 1000)}
    companies.append(company); save_companies(companies); print("Company added.")

def view_companies():
    companies = load_companies()
    if not companies: print("No companies found."); return
    for i, c in enumerate(companies, 1):
        print(f"{i}. {c['company']} — {c['role']} | Min CGPA {c['min_cgpa']} | Branches {', '.join(c['branches'])} | Max backlogs {c['max_backlogs']} | {c['package']} LPA")

def delete_company():
    companies = load_companies()
    view_companies()
    if not companies: return
    index = get_number("Company number to delete: ", 1, len(companies), True)-1
    removed = companies.pop(index); save_companies(companies); print(removed["company"], "deleted.")

def check_student_eligibility():
    students, companies = load_students(), load_companies()
    student = find_student(students, get_text("Enter roll number: ").upper())
    if not student: print("Student not found."); return
    eligible, rejected = get_matches(student, companies)
    print(f"\nResults for {student['name']} ({student['roll_no']})")
    print("\nELIGIBLE COMPANIES (best match first):")
    for rank, m in enumerate(eligible, 1):
        c = m["company"]
        print(f"{rank}. {c['company']} — {c['role']} | Score {m['score']}/100 | Skills {m['percent']:.0f}% | {c['package']} LPA" + (f" | Missing: {', '.join(m['missing'])}" if m["missing"] else ""))
    if not eligible: print("None")
    print("\nNOT ELIGIBLE:")
    for c, reasons in rejected: print(f"{c['company']} — {'; '.join(reasons)}")
    if not rejected: print("None")
    near = [(c, r) for c, r in rejected if len(r) == 1]
    if near:
        print("\nALMOST ELIGIBLE:")
        for c, reasons in near: print(f"{c['company']}: {reasons[0]}")
    gaps = count_skill_gaps(eligible)
    if gaps:
        print("\nSKILLS TO LEARN:")
        for skill, count in gaps[:5]: print(f"{skill}: needed in {count} eligible matches")

def best_candidates_for_company():
    students, companies = load_students(), load_companies()
    if not students or not companies: print("Need at least one student and company."); return
    view_companies()
    company = companies[get_number("Company number: ", 1, len(companies), True)-1]
    ranked = []
    for s in students:
        if check_eligibility(s, company)[0]:
            percent, missing = skill_match(s, company)
            ranked.append((calculate_score(s, company), percent, missing, s))
    ranked.sort(key=lambda x: x[0], reverse=True)
    print(f"\nBest candidates for {company['company']} — {company['role']}:")
    for rank, (score, percent, missing, s) in enumerate(ranked, 1):
        print(f"{rank}. {s['name']} ({s['roll_no']}) | Score {score}/100 | Skills {percent:.0f}% | CGPA {s['cgpa']}")

def build_report(students, companies):
    matches = {s["roll_no"]: get_matches(s, companies)[0] for s in students}
    lines = ["="*60, "PLACEMENT ANALYSIS REPORT", "Generated: "+datetime.now().strftime("%d-%m-%Y %H:%M"), "="*60,
        f"Total students: {len(students)}", f"Total companies: {len(companies)}"]
    if not students: return lines
    avg = sum(s["cgpa"] for s in students)/len(students)
    placeable = sum(bool(matches[s["roll_no"]]) for s in students)
    lines += [f"Average CGPA: {avg:.2f}", f"Eligible for at least one company: {placeable}/{len(students)}"]
    lines += ["", "BRANCH-WISE SUMMARY"]
    for branch in BRANCHES:
        group = [s for s in students if s["branch"] == branch]
        if group:
            lines.append(f"{branch.upper()}: {len(group)} students; average CGPA {sum(s['cgpa'] for s in group)/len(group):.2f}")
    lines += ["", "ELIGIBLE STUDENTS PER COMPANY"]
    for c in companies:
        count = sum(check_eligibility(s, c)[0] for s in students)
        lines.append(f"{c['company']} ({c['role']}): {count} {'#'*count}")
    gaps = count_skill_gaps([m for group in matches.values() for m in group])
    lines += ["", "MOST COMMON SKILL GAPS"] + [f"{skill}: {count} {'#'*count}" for skill, count in gaps[:5]]
    return lines

def placement_report():
    students, companies = load_students(), load_companies()
    if not students or not companies: print("Need at least one student and one company."); return
    lines = build_report(students, companies)
    print("\n".join(lines))
    if get_yes_no(f"Save report to {REPORT_FILE}?"):
        with open(REPORT_FILE, "w", encoding="utf-8") as f: f.write("\n".join(lines))
        print("Report saved.")

def run_tests():
    student = {"roll_no":"T1","name":"Test","branch":"cse","cgpa":8.0,"backlogs":0,"skills":["python","sql"]}
    easy = {"company":"A","role":"R","min_cgpa":7.0,"branches":["cse","it"],"max_backlogs":0,"skills":["python","sql"],"package":5.0}
    strict = {"company":"B","role":"R","min_cgpa":9.0,"branches":["ece"],"max_backlogs":0,"skills":["python","dsa"],"package":9.0}
    tests = [
        ("Eligible student passes", lambda: check_eligibility(student,easy)==(True,[])),
        ("Low CGPA and wrong branch reasons", lambda: len(check_eligibility(student,strict)[1])==2),
        ("Backlog limit enforced", lambda: not check_eligibility(dict(student,backlogs=2),easy)[0]),
        ("Full skill match", lambda: skill_match(student,easy)==(100.0,[])),
        ("Partial match and missing skill", lambda: skill_match(student,strict)==(50.0,["dsa"])),
        ("Weighted score", lambda: calculate_score(student,easy)==92.0),
        ("Eligible company ranked first", lambda: get_matches(student,[strict,easy])[0][0]["company"] is easy),
        ("List parsing removes duplicates", lambda: parse_list("Python;;sql;python")==["python","sql"]),
        ("Empty required skill list", lambda: skill_match(student,dict(easy,skills=[]))==(100.0,[])),
    ]
    passed = 0
    for name, test in tests:
        try: ok = bool(test())
        except Exception: ok = False
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        passed += ok
    print(f"{passed}/{len(tests)} tests passed.")

MENU = [
    ("Add student", add_student), ("View students", view_students),
    ("Update student", update_student), ("Delete student", delete_student),
    ("Add company", add_company), ("View companies", view_companies),
    ("Delete company", delete_company), ("Check student eligibility", check_student_eligibility),
    ("Best candidates for a company", best_candidates_for_company),
    ("Placement analysis report", placement_report), ("Run self-tests", run_tests),
]
def main():
    ensure_data_files()
    while True:
        print("\n===== PLACEMENT ELIGIBILITY MATCHER =====")
        for i, (label, _) in enumerate(MENU, 1): print(f"{i}. {label}")
        print(f"{len(MENU)+1}. Exit")
        choice = input("Enter choice: ").strip()
        if choice == str(len(MENU)+1): print("Goodbye!"); break
        if choice.isdigit() and 1 <= int(choice) <= len(MENU): MENU[int(choice)-1][1]()
        else: print("Invalid choice.")

if __name__ == "__main__":
    try: main()
    except (KeyboardInterrupt, EOFError): print("\nExiting.")
