import sqlite3
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "educonsult.db"
SEED_PATH = BASE_DIR / "data" / "universities_seed.csv"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

# Raise this number whenever universities_seed.csv changes.
SEED_VERSION = 2

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS universities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            university TEXT NOT NULL,
            country TEXT NOT NULL DEFAULT 'Türkiye',
            city TEXT NOT NULL DEFAULT 'Istanbul',
            university_type TEXT NOT NULL,
            program TEXT NOT NULL,
            study_level TEXT NOT NULL,
            min_gpa REAL,
            tuition_amount REAL,
            currency TEXT,
            fee_basis TEXT,
            language TEXT,
            duration TEXT,
            academic_year TEXT NOT NULL DEFAULT '2026-2027',
            fee_status TEXT,
            deadline TEXT,
            source_url TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            target_country TEXT,
            study_level TEXT,
            gpa REAL DEFAULT 0,
            annual_budget REAL DEFAULT 0,
            budget_currency TEXT DEFAULT 'USD',
            academic_background TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            gpa REAL,
            country TEXT,
            study_level TEXT,
            matching_programs INTEGER,
            note TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id) REFERENCES students(id)
        );
        CREATE TABLE IF NOT EXISTS interactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            interaction_type TEXT,
            details TEXT,
            module TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)
        # Refresh the built-in fee records in an older database. Students and
        # manually added programs are kept.
        if con.execute("PRAGMA user_version").fetchone()[0] < SEED_VERSION:
            con.execute("DELETE FROM universities WHERE fee_status IS NOT ?", ("Manually added — verify source",))
            con.execute(f"PRAGMA user_version = {SEED_VERSION}")
        count = con.execute("SELECT COUNT(*) FROM universities WHERE fee_status IS NOT ?",
                            ("Manually added — verify source",)).fetchone()[0]
        if count == 0 and SEED_PATH.exists():
            with open(SEED_PATH, newline="", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f):
                    fee = float(row["tuition_amount"]) if row.get("tuition_amount","").strip() else None
                    gpa = float(row["min_gpa"]) if row.get("min_gpa","").strip() else None
                    con.execute("""
                    INSERT INTO universities
                    (university,country,city,university_type,program,study_level,min_gpa,
                     tuition_amount,currency,fee_basis,language,duration,academic_year,
                     fee_status,deadline,source_url,notes)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    """, (
                        row["university"],row["country"],row["city"],row["university_type"],
                        row["program"],row["study_level"],gpa,fee,row["currency"],row["fee_basis"],
                        row["language"],row["duration"],row["academic_year"],row["fee_status"],
                        row["deadline"],row["source_url"],row["notes"]
                    ))

def rows(query, params=()):
    with connect() as con:
        return [dict(r) for r in con.execute(query, params).fetchall()]

def list_universities():
    return rows("SELECT * FROM universities ORDER BY university_type, university, study_level, program")

def search_universities(query="", country="All", level="All", university_type="All"):
    sql = "SELECT * FROM universities WHERE 1=1"
    params = []
    if query.strip():
        term = f"%{query.strip()}%"
        sql += " AND (university LIKE ? OR program LIKE ? OR city LIKE ? OR language LIKE ?)"
        params += [term,term,term,term]
    if country and country != "All":
        sql += " AND country LIKE ?"
        params.append(f"%{country}%")
    if level and level != "All":
        sql += " AND study_level LIKE ?"
        params.append(f"%{level}%")
    if university_type and university_type != "All":
        sql += " AND university_type = ?"
        params.append(university_type)
    sql += " ORDER BY university_type, university, study_level, program"
    return rows(sql, params)

def add_university(name,country,program,level,gpa,tuition,currency,language,deadline,notes,
                   university_type="Private",fee_basis="per academic year",duration="Varies",
                   source_url="",academic_year="2026-2027"):
    with connect() as con:
        con.execute("""INSERT INTO universities
        (university,country,city,university_type,program,study_level,min_gpa,tuition_amount,
         currency,fee_basis,language,duration,academic_year,fee_status,deadline,source_url,notes)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (name,country,"Istanbul",university_type,program,level,gpa,tuition,currency,fee_basis,
         language,duration,academic_year,"Manually added — verify source",deadline,source_url,notes))

def add_student(name,email,phone,country,level,gpa,budget,currency,background):
    with connect() as con:
        con.execute("""INSERT INTO students
        (full_name,email,phone,target_country,study_level,gpa,annual_budget,budget_currency,academic_background)
        VALUES (?,?,?,?,?,?,?,?,?)""",
        (name,email,phone,country,level,gpa,budget,currency,background))

def list_students(limit=None):
    sql = "SELECT * FROM students ORDER BY created_at DESC, id DESC"
    if limit:
        sql += f" LIMIT {int(limit)}"
    return rows(sql)

def get_student(student_id):
    result = rows("SELECT * FROM students WHERE id=?", (student_id,))
    return result[0] if result else None

def save_assessment(student_id,gpa,country,level,count,note):
    with connect() as con:
        con.execute("""INSERT INTO assessments
        (student_id,gpa,country,study_level,matching_programs,note)
        VALUES (?,?,?,?,?,?)""", (student_id,gpa,country,level,count,note))

def list_assessments(limit=20):
    return rows("""SELECT a.id, s.full_name, a.gpa, a.country, a.study_level,
                   a.matching_programs, a.note, a.created_at
                   FROM assessments a LEFT JOIN students s ON a.student_id=s.id
                   ORDER BY a.created_at DESC LIMIT ?""", (limit,))

def add_interaction(kind,details,module):
    with connect() as con:
        con.execute("INSERT INTO interactions (interaction_type,details,module) VALUES (?,?,?)",
                    (kind,details,module))

def get_business_summary():
    with connect() as con:
        return {
            "students": con.execute("SELECT COUNT(*) FROM students").fetchone()[0],
            "universities": con.execute("SELECT COUNT(DISTINCT university) FROM universities").fetchone()[0],
            "assessments": con.execute("SELECT COUNT(*) FROM assessments").fetchone()[0],
            "interactions": con.execute("SELECT COUNT(*) FROM interactions").fetchone()[0],
        }
