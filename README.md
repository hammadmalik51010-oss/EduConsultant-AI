# EduConsult AI — Education Consultancy Agent

A local demonstration application for an education consultancy business. It includes:
- AI student consultation and document drafting using Google's Gemini API
- Istanbul-only university/program database (SQLite), split into public and private institutions, with 2026–2027 international fee records and official source URLs
- Student registration and management
- Preliminary program and fee filtering for admissions preparation (the fee database does not determine admission eligibility)
- Business dashboard and CSV exports

## Important limitations

This is a prototype, not an official admissions decision system. The included university fee records are sourced from official university fee pages/catalogues for the 2026–2027 academic year where available. The database is a curated starter dataset, not a complete catalogue of every Istanbul university or every program. Where a fee is not confirmed, the record says so rather than guessing. The database contains 42 Istanbul institutions (12 public and 30 private/foundation), 584 programme/fee records, and 490 numeric fee records across 20 institutions. Some institutions have only partial programme-level coverage; other entries are clearly marked pending verification. Universities may consider degree equivalency, prerequisite courses, language scores, portfolios, work experience, references and other factors. Always verify requirements, fees, deadlines and program availability with official university sources. Never promise admission or visa approval.

## Quick start (Windows — no VS Code needed)

1. Extract the ZIP file.
2. Open the extracted project folder.
3. Double-click **`start.bat`**.
4. On the first run, the launcher creates a Python virtual environment and installs the required packages. This may take a few minutes and requires an internet connection.
5. The launcher creates `.env` from `.env.example` if needed. Add your Gemini API key when prompted, save the file, close Notepad, and continue.
6. The app starts in your browser at `http://localhost:8501`.

Keep the black launcher window open while using the app. To stop the server, press `CTRL+C` in that window. You do not need to open VS Code or type commands manually.

Python 3.10 or newer must be installed on Windows. If Python is missing, install it from [python.org](https://www.python.org/downloads/) and enable **Add Python to PATH** during installation.

## Get and configure your Gemini API key

1. Open [Google AI Studio API keys](https://aistudio.google.com/apikey).
2. Create an API key and copy it.
3. Open the project's `.env` file in Notepad.
4. Paste the key after `GEMINI_API_KEY=`. Do not add quotes or spaces.
5. Save `.env` and restart the application if it is already running.

The default model is `gemini-3.8-flash` (configured in `.env`; model availability depends on Google's current API access for your project). If this model is not available to your account, change `GEMINI_MODEL` in `.env` to a model listed in your Google AI Studio account.

Example `.env` configuration:

```env
GEMINI_API_KEY=PASTE_YOUR_GEMINI_KEY_HERE
GEMINI_MODEL=gemini-3.8-flash
```

Keep `.env` private. Do not upload it to GitHub or share it. The app uses Google's official `google-genai` Python SDK. Free-tier availability, model access, request limits and data-use terms are controlled by Google and may change. Check your AI Studio usage page before using the application with real student information. Do not submit sensitive personal documents or passport/financial details to an API unless you have reviewed the provider's data-use terms and obtained appropriate consent.

## Run manually (optional)

If you prefer to run the project from a terminal:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## First demonstration workflow

1. Open **Student Management** and register a sample student.
2. Open **University Database** and search the sample records.
3. Open **Eligibility Checker** and run a preliminary GPA screening.
4. Open **AI Consultant** and ask for a shortlist using the student's academic profile and budget.
5. Open **Document Assistant** and generate a draft checklist or motivation letter.
6. Return to **Dashboard** to show business activity and analytics.

## Database

SQLite database is stored at `data/educonsult.db`. University seed records are imported from `data/universities_seed.csv` when the database is empty.

Tables include `universities`, `students`, `assessments` and `interactions`. To reset the demo database, stop Streamlit and delete `data/educonsult.db`; it will be recreated on the next launch.

## Project structure

```text
educonsult_ai/
├── app.py
├── ai_service.py
├── database.py
├── requirements.txt
├── .env.example
├── .gitignore
├── start.bat
├── README.md
├── SOURCES.md
└── data/
    ├── educonsult.db
    └── universities_seed.csv
```

## Suggested academic explanation

**Problem:** Education consultancies receive repetitive questions and manually compare student profiles with university requirements.

**Proposed solution:** EduConsult AI centralizes student records and sample university program data, performs a basic eligibility pre-screen, and uses Gemini to assist with consultations and document drafting.

**Agent behavior:** The system receives a student request, retrieves relevant local database records, includes those records as context for Gemini, and produces a grounded response. Database writes (student registration, assessment logging and interaction logging) are performed by application functions.

## Security and privacy before real-world use

This classroom prototype has no login or role-based access control. Do not enter real student passport numbers, financial records, private documents or other sensitive personal data. Before real deployment, add authentication, authorization, encryption, backups, retention/deletion controls, audit logs, consent notices and appropriate privacy/legal review.

## University fee database notes

The database contains 2026–2027 international student fee records for Istanbul institutions only, with a Public/Private category filter. Each row stores the fee amount, currency, fee basis (annual, semester or whole programme), language, duration, fee status and official source URL. The fee basis matters: do not compare a whole-programme amount with an annual fee as if they were equivalent.

The directory includes 42 institutions: 12 public and 30 private/foundation universities. The current dataset has 584 programme/fee records, including 490 numeric fee records across 20 institutions. Coverage is not complete: some universities publish fees only for selected degree levels or programmes, and 22 institutions still have no numeric 2026–2027 fee records. Partial records are labelled clearly. Do not treat missing fees as zero or infer them from another university or year. Fees can differ by program, language, scholarship, payment plan, student cohort and annual revision. Confirm the current amount directly with the linked university before quoting it to a student.

For the official fee-source register and data interpretation notes, see [`SOURCES.md`](SOURCES.md).
