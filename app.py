from datetime import date, datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from database import (
    init_db, list_universities, search_universities, add_student,
    list_students,
    add_interaction, get_business_summary
)
from ai_service import ask_agent
from pdf_export import build_pdf

load_dotenv()
st.set_page_config(page_title="EduConsult AI", page_icon="🎓", layout="wide")

init_db()
st.markdown("""
<style>
    .main {background-color: #fbfaf7;}
    [data-testid="stSidebar"] {background: #e6f2ef; border-right: 1px solid #cfe4df;}
    .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {background: white; border: 1px solid #d8e8e4; border-top: 4px solid #d9962b; padding: 14px; border-radius: 12px;}
    .hero {padding: 1.25rem 1.5rem; border-radius: 16px; background: linear-gradient(110deg,#0f766e,#115e59); border-left: 8px solid #f0b445;}
    .small-muted {color:#64748b; font-size:0.9rem;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🎓 EduConsult AI")
    page = st.radio(
        "Navigation",
        ["Dashboard", "AI Consultant", "University Database", "Student Management"],
        label_visibility="collapsed"
    )

st.markdown('<div class="hero"><h1 style="margin:0;color:#ffffff;">EduConsult AI</h1><p style="margin:.35rem 0 0;color:#dcefeb;">An AI-powered workspace for student advising, university discovery, admissions preparation and consultancy analytics.</p></div>', unsafe_allow_html=True)
st.write("")

@st.cache_data(show_spinner="Preparing PDF...")
def pdf_bytes(records):
    return build_pdf(records)


universities = list_universities()

if page == "Dashboard":
    st.subheader("Business overview")
    summary = get_business_summary()
    c1, c2, c3 = st.columns(3)
    c1.metric("Students", summary["students"])
    c2.metric("Universities", summary["universities"])
    c3.metric("Consultation records", summary["interactions"])

    left, right = st.columns([1.2, 1])
    with left:
        st.markdown("#### Recent students")
        students = list_students(limit=8)
        if students:
            df = pd.DataFrame(students)
            st.dataframe(df[["full_name", "email", "study_level", "created_at"]],
                         use_container_width=True, hide_index=True)
        else:
            st.info("No students yet. Add your first student from Student Management.")
    with right:
        st.markdown("#### University distribution")
        if universities:
            u_df = pd.DataFrame(universities)
            chart = u_df[["university","university_type"]].drop_duplicates().groupby("university_type", as_index=False).size().rename(columns={"size":"universities"})
            st.plotly_chart(px.pie(chart, names="university_type", values="universities",
                                   hole=.45, title="Public vs private universities",
                                   color_discrete_sequence=["#0f766e", "#d9962b"]),
                            use_container_width=True)
        else:
            st.info("University database is empty.")

elif page == "AI Consultant":
    st.subheader("AI student consultant")
    st.write("Ask about Istanbul universities, programs, tuition fees, study levels and application preparation. The assistant retrieves matching records from the local university database before answering. If a detail is not in the database, it should say so rather than inventing it.")
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {"role":"assistant","content":"Hello! I’m your education consultancy assistant. Tell me about the student’s academic background, budget and intended study level."}
        ]
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
    prompt = st.chat_input("Ask the education consultant...")
    if prompt:
        st.session_state.chat_messages.append({"role":"user","content":prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Reviewing your question..."):
                recent_context = "\n".join(
                    f'{m["role"]}: {m["content"]}' for m in st.session_state.chat_messages[-7:]
                )
                answer, used_ai = ask_agent(prompt, universities, recent_context)
                st.markdown(answer)
                st.caption("Gemini answer grounded in retrieved database records" if used_ai else "Local database fallback — Gemini was not reached; see the message above.")
        st.session_state.chat_messages.append({"role":"assistant","content":answer})
        add_interaction("AI consultation", prompt[:250], "AI Consultant")

elif page == "University Database":
    st.subheader("University and program database")
    st.caption("Istanbul universities only • International student fees. Only programs with a published fee are listed; check the academic year of each record.")
    unique_universities = {u["university"]: u["university_type"] for u in universities}
    public_count = sum(1 for kind in unique_universities.values() if kind == "Public")
    private_count = sum(1 for kind in unique_universities.values() if kind == "Private")
    m1, m2, m3 = st.columns(3)
    m1.metric("Istanbul universities", len(unique_universities))
    m2.metric("Public universities", public_count)
    m3.metric("Private universities", private_count)
    st.caption("Some fees are from 2025–2026 or from official pages that do not state a year. Confirm them before quoting a student.")
    q1, q2, q3, q4 = st.columns([1.35,1,1,1])
    with q1:
        query = st.text_input("Search university or program")
    with q2:
        university_type = st.selectbox("University type", ["All", "Public", "Private"])
    with q3:
        level_options = ["All"] + sorted({u["study_level"] for u in universities})
        level = st.selectbox("Degree level", level_options)
    with q4:
        currency_options = ["All"] + sorted({u["currency"] for u in universities if u["currency"]})
        currency_filter = st.selectbox("Currency", currency_options)
    results = search_universities(query, "All", level, university_type)
    if currency_filter != "All":
        results = [u for u in results if u["currency"] == currency_filter]
    if results:
        display_cols = ["university","university_type","program","study_level","tuition_amount",
                        "currency","fee_basis","language","duration","academic_year","fee_status","source_url","notes"]
        display_df = pd.DataFrame(results)[display_cols]
        st.dataframe(display_df, use_container_width=True, hide_index=True,
                     column_config={"source_url": st.column_config.LinkColumn("Official fee source", display_text="Open source")})
        st.download_button("Download filtered programs as PDF", pdf_bytes(results),
                           "istanbul_university_fees.pdf", "application/pdf")
    else:
        st.info("No matching Istanbul programs found.")
    st.info("Tuition values may be annual, per semester, or for the full programme. Always read the Fee basis column. Scholarship and early-payment discounts may change the payable amount.")
    with st.expander("Add a university or program"):
        with st.form("add_university_form"):
            a,b = st.columns(2)
            name = a.text_input("University name")
            program = a.text_input("Program name")
            level_new = b.selectbox("Study level", ["Bachelor", "Master", "PhD"])
            university_type_new = st.selectbox("University type", ["Public", "Private"])
            c,d,e = st.columns(3)
            gpa = c.number_input("Minimum GPA (optional; 0–4)", 0.0, 4.0, 0.0, .1)
            tuition = d.number_input("Tuition amount (0 if not known)", 0.0, 1000000.0, 0.0, 250.0)
            currency = e.text_input("Currency", "USD")
            fee_basis = st.text_input("Fee basis", "per academic year")
            language = st.text_input("Language", "English")
            duration = st.text_input("Duration", "Varies")
            deadline = st.text_input("Application deadline", "Check official website")
            source_url = st.text_input("Official fee source URL")
            notes = st.text_area("Notes / fee conditions")
            submitted = st.form_submit_button("Add program")
        if submitted:
            if name and program:
                from database import add_university
                add_university(name, "Türkiye", program, level_new, gpa if gpa else None,
                               tuition if tuition else None, currency, language, deadline, notes,
                               university_type=university_type_new, fee_basis=fee_basis,
                               duration=duration, source_url=source_url)
                st.success("Program added.")
                st.rerun()
            else:
                st.error("University and program are required.")

elif page == "Student Management":
    st.subheader("Student management")
    with st.expander("Register a new student", expanded=not bool(list_students(limit=1))):
        with st.form("student_form"):
            c1,c2 = st.columns(2)
            full_name = c1.text_input("Full name *")
            email = c2.text_input("Email")
            c3,c5 = st.columns(2)
            phone = c3.text_input("Phone")
            study_level = c5.selectbox("Study level", ["Bachelor", "Master", "PhD", "Language course"])
            c6,c7,c8 = st.columns(3)
            gpa_value = c6.number_input("GPA (0–4 scale)", 0.0, 4.0, 3.0, .1)
            budget = c7.number_input("Annual budget (numeric)", 0.0, 1000000.0, 10000.0, 500.0)
            budget_currency = c8.text_input("Budget currency", "EUR")
            academic_background = st.text_area("Academic background / notes")
            saved = st.form_submit_button("Save student")
        if saved:
            if full_name.strip():
                add_student(full_name, email, phone, "", study_level,
                            gpa_value, budget, budget_currency, academic_background)
                st.success("Student registered.")
                st.rerun()
            else:
                st.error("Full name is required.")
    students = list_students()
    st.markdown("#### Registered students")
    if students:
        student_df = pd.DataFrame(students).drop(columns=["target_country"])
        st.dataframe(student_df, use_container_width=True, hide_index=True)
        student_csv = student_df.to_csv(index=False)
        st.download_button("Export student list", student_csv, "students.csv", "text/csv")
    else:
        st.info("No students have been registered.")

st.divider()
st.caption("EduConsult AI • Academic demonstration prototype • Verify all admissions information with official university sources.")
