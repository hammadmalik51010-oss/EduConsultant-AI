import os
import re
import unicodedata

from google import genai
from google.genai import types

SYSTEM_PROMPT = """
You are EduConsult AI, an education consultancy assistant for Istanbul universities.
DATABASE-FIRST RULES:
1. Treat the supplied UNIVERSITY DATABASE as the only authoritative source for facts about the universities and programs in this application.
2. Answer university, program, tuition, language, duration, fee-status and source questions using only the supplied records.
3. Do not invent missing fees, programs, deadlines, minimum GPAs, admission requirements, scholarships, rankings or visa outcomes.
4. If the database does not contain the requested information, say clearly: "This information is not available in the current EduConsult AI database." Then suggest checking the university's official website.
5. Distinguish a missing fee from a free program. "Not confirmed" does NOT mean zero tuition.
6. Keep fee basis and currency exactly as recorded (annual, semester, full programme, etc.). Never compare amounts with different currencies or fee bases as if they were equivalent.
7. Include the official source URL from the record when discussing a fee or program, when one is supplied.
8. When comparing options, explain which records support the comparison and mention missing information.
9. Do not claim that a database match guarantees admission. Eligibility screening is preliminary; final decisions belong to universities and authorities.
10. If the user asks a general education question unrelated to the database, answer normally, but clearly separate general guidance from database facts.
For document drafts, use only student-provided facts. Never invent achievements, finances, dates, test scores or personal history. Use placeholders for missing details.
Be clear, helpful and professional. Ask a focused follow-up question if the student's goal is unclear.
"""


def _model():
    return os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()


def _client():
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key or key == "your_gemini_api_key_here":
        return None
    return genai.Client(api_key=key)


def _friendly_api_error(exc):
    message = str(exc)
    lower = message.lower()
    if any(x in lower for x in ("401", "403", "api key", "unauthenticated", "permission denied")):
        return ("Gemini authentication/permission failed. Revoke any key that was shared publicly, "
                "create a fresh key in Google AI Studio, and put it in GEMINI_API_KEY in your local .env file. "
                "Also check that the Gemini API is enabled for the Google project.")
    if any(x in lower for x in ("429", "quota", "resource_exhausted", "rate limit")):
        return ("Gemini quota or rate limit reached. Check the project's API quota and billing/free-tier "
                "availability in Google AI Studio, then try again after the limit resets.")
    if "model" in lower and ("not found" in lower or "does not exist" in lower or "permission" in lower):
        return (f"The model '{_model()}' is unavailable to this key. Check the enabled models for your "
                "Gemini API project and update GEMINI_MODEL in .env.")
    if any(x in lower for x in ("connection", "timeout", "dns", "network")):
        return "Could not connect to Gemini. Check your internet connection, firewall or VPN."
    return f"Gemini request failed: {message[:700]}"


def _generate(client, user_prompt, max_output_tokens=32768):
    response = client.models.generate_content(
        model=_model(),
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            thinking_config=types.ThinkingConfig(thinking_level="low"),
            max_output_tokens=max_output_tokens,
        ),
    )
    answer = getattr(response, "text", None)
    if not answer:
        candidates = getattr(response, "candidates", None) or []
        reason = candidates[0].finish_reason if candidates else getattr(response, "prompt_feedback", "unknown")
        raise RuntimeError(f"Gemini returned an empty response (reason: {reason}).")
    return answer.strip()


def test_connection():
    """Make a tiny live request so the app can distinguish a valid key/model from a configured string."""
    client = _client()
    if client is None:
        return False, "GEMINI_API_KEY is missing from the .env file."
    try:
        answer = _generate(client, "Reply with exactly: EduConsult AI connection successful.")
        return True, answer
    except Exception as exc:
        return False, _friendly_api_error(exc)


def _normalise(value):
    text = str(value or "").replace("İ", "I").lower().replace("ı", "i")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


# Words that say nothing about which program the student means.
_STOPWORDS = set("""a an and are at be can do does for from get give has have how i in is it its
me much my of on or per show tell the their there this to want what which with you your about
fee fees tuition cost price cheapest lowest affordable expensive compare list all display
university universities uni istanbul turkey turkiye program programs programme course courses
study degree student students international public private state foundation bachelor bachelors
undergraduate master masters phd doctorate associate kitni kitna hai ki ka ke mein batao""".split())

# Short names students type that are not part of the official name.
_ALIASES = {
    "itu": "Istanbul Technical University",
    "ytu": "Yıldız Technical University",
    "yildiz": "Yıldız Technical University",
    "bau": "Bahçeşehir University",
    "bilgi": "Istanbul Bilgi University",
    "bezmialem": "Bezmialem Vakıf University",
    "sabahattin zaim": "Istanbul Sabahattin Zaim University",
    "cerrahpasa": "Istanbul University-Cerrahpaşa",
}


def _named_universities(q, records):
    padded = f" {q} "
    found = {uni for alias, uni in _ALIASES.items() if f" {alias} " in padded}
    for uni in {r.get("university") for r in records}:
        full = _normalise(uni)
        short = " ".join(w for w in full.split() if w not in ("istanbul", "university"))
        if f" {full} " in padded or (short and f" {short} " in padded):
            found.add(uni)
    return found


def _select_database_records(question, universities, limit=60, previous=""):
    """Pick the database rows relevant to the question (and to the previous one for follow-ups)."""
    records = list(universities or [])
    q = _normalise(question)
    named = _named_universities(q, records)
    name_words = {w for n in _named_universities(q, records) for w in _normalise(n).split()}
    words = [w for w in q.split() if len(w) >= 2 and w not in _STOPWORDS and w not in name_words]

    # A follow-up such as "what is its fee?" borrows from the previous question.
    if previous:
        p = _normalise(previous)
        if not named:
            named = _named_universities(p, records)
        if not words:
            used = {w for n in _named_universities(p, records) for w in _normalise(n).split()}
            words = [w for w in p.split() if len(w) >= 2 and w not in _STOPWORDS and w not in used]
        if not re.search(r"\b(bachelors?|undergraduate|masters?|phd|doctorate|associate)\b", q):
            q += " " + " ".join(re.findall(r"\b(?:bachelors?|undergraduate|masters?|phd|doctorate|associate)\b", p))

    selected = [r for r in records if not named or r.get("university") in named]

    if re.search(r"\b(public|state) universit", q):
        selected = [r for r in selected if _normalise(r.get("university_type")) == "public"]
    elif re.search(r"\b(private|foundation) universit", q):
        selected = [r for r in selected if _normalise(r.get("university_type")) == "private"]

    levels = [level for pattern, level in (
        (r"bachelors?|undergraduate", "bachelor"), (r"masters?|mba", "master"),
        (r"phd|doctorate", "phd"), (r"associate", "associate"))
        if re.search(r"\b(?:" + pattern + r")\b", q)]
    if levels:
        selected = [r for r in selected
                    if any(l in _normalise(r.get("study_level")) for l in levels)] or selected

    # Rank by how many subject words appear in the program name (whole words).
    scored = []
    for r in selected:
        program = set(_normalise(r.get("program")).split())
        language = set(_normalise(r.get("language")).split())
        scored.append((sum(3 for w in words if w in program) + sum(1 for w in words if w in language), r))
    best = max((s for s, _ in scored), default=0)
    if best >= 3:
        strong = [(s, r) for s, r in scored if s >= max(3, best - 2)]
    else:
        strong = scored

    if re.search(r"\b(cheapest|lowest|affordable|compare)\b", q):
        priced = [r for _, r in strong if r.get("tuition_amount") is not None]
        priced.sort(key=lambda r: (r.get("currency") or "", r["tuition_amount"]))
        # Keep the cheapest rows of each currency.
        out = []
        for currency in sorted({r.get("currency") or "" for r in priced}):
            out += [r for r in priced if (r.get("currency") or "") == currency][:limit]
        return out

    strong.sort(key=lambda item: (item[0], item[1].get("tuition_amount") is not None), reverse=True)
    if not named and best < 3:
        # General question: one row per university, preferring one with a fee.
        by_name = {}
        for _, r in strong:
            by_name.setdefault(r.get("university"), r)
        return list(by_name.values())[:limit]
    return [r for _, r in strong][:max(limit, 160) if named else limit]


def _format_records(records):
    if not records:
        return "No matching university records were retrieved."
    lines = []
    for r in records:
        fee = "not confirmed" if r.get("tuition_amount") is None else f'{r.get("tuition_amount")} {r.get("currency") or ""}'
        lines.append(
            f'- University: {r.get("university")}; Type: {r.get("university_type")}; '
            f'City/Country: {r.get("city")}, {r.get("country")}; Program: {r.get("program")}; '
            f'Level: {r.get("study_level")}; Tuition: {fee}; Fee basis: {r.get("fee_basis") or "not specified"}; '
            f'Fee status: {r.get("fee_status") or "not specified"}; Language: {r.get("language") or "not specified"}; '
            f'Duration: {r.get("duration") or "not specified"}; Academic year: {r.get("academic_year")}; '
            f'Deadline: {r.get("deadline") or "not specified"}; Official source: {r.get("source_url") or "not provided"}; '
            f'Notes: {r.get("notes") or "none"}'
        )
    return "\n".join(lines)


def ask_agent(question, universities, conversation=""):
    client = _client()
    if client:
        try:
            asked = re.findall(r"^user: (.*)$", conversation, flags=re.M)
            previous = asked[-2] if len(asked) > 1 else ""
            selected = _select_database_records(question, universities, previous=previous)
            db_context = _format_records(selected)
            prompt = (
                "UNIVERSITY DATABASE RECORDS RETRIEVED FOR THIS QUESTION:\n"
                f"{db_context}\n\n"
                "RECENT CONVERSATION (context only; database records above remain authoritative):\n"
                f"{conversation[-5000:]}\n\n"
                f"STUDENT'S CURRENT QUESTION:\n{question}\n\n"
                "Answer directly. Use the database records for institution-specific facts. "
                "If a requested detail is absent from the records, explicitly say it is unavailable."
            )
            return _generate(client, prompt), True
        except Exception as exc:
            return f"{_friendly_api_error(exc)}\n\nLocal database guidance:\n{local_fallback(question, universities)}", False
    return local_fallback(question, universities), False


def local_fallback(question, universities):
    selected = _select_database_records(question, universities, limit=12)
    if selected:
        lines = ["I cannot reach Gemini right now, but I found these matching records in the local university database:"]
        for u in selected[:10]:
            fee = "not confirmed" if u.get("tuition_amount") is None else f'{u.get("tuition_amount")} {u.get("currency") or ""}'
            lines.append(f'- **{u["university"]}** — {u["program"]} ({u["study_level"]}); tuition: {fee}; fee basis: {u.get("fee_basis") or "not specified"}; status: {u.get("fee_status") or "not specified"}.')
            if u.get("source_url"):
                lines.append(f'  Official source: {u["source_url"]}')
        lines.append("This is a database lookup, not an admission decision. Confirm current requirements with the university.")
        return "\n".join(lines)
    return ("I cannot reach Gemini and could not identify a matching database record. "
            "Check the Gemini API connection, then try a university name, program, study level, or fee question.")


def draft_document(doc_type, student_name, university, program, country, background):
    client = _client()
    prompt = f"""
Create a careful first draft for this document type: {doc_type}.
Student name: {student_name or '[Student name]'}
University: {university or '[University name]'}
Program: {program or '[Program name]'}
Destination: {country or '[Country]'}
Student-provided background (use only these facts): {background or '[No background provided]'}
Use clear professional English. Do not invent facts, achievements, dates, test scores or promises.
Use placeholders where information is missing. Include a brief note that the student must verify
accuracy and adapt the draft before submission.
"""
    if client:
        try:
            return _generate(client, prompt), True
        except Exception as exc:
            return f"{_friendly_api_error(exc)}\n\n{template_document(doc_type, student_name, university, program, country, background)}", False
    return template_document(doc_type, student_name, university, program, country, background), False


def template_document(doc_type, student_name, university, program, country, background):
    name = student_name or "[Student name]"
    uni = university or "[University name]"
    prog = program or "[Program name]"
    dest = country or "[Country]"
    if doc_type == "Application document checklist":
        return f"""## Application document checklist\n\nFor {name} — {prog} at {uni}, {dest}\n\n- [ ] Passport / valid identity document\n- [ ] Academic transcripts\n- [ ] Degree certificate or expected graduation letter\n- [ ] CV / résumé\n- [ ] Statement of Purpose or motivation letter\n- [ ] Recommendation letters, if required\n- [ ] Language proficiency evidence, if required\n- [ ] Portfolio / research proposal, if required by the program\n- [ ] Application form and fee, if applicable\n- [ ] Certified translations, if required\n\n**Important:** This is a general checklist. Confirm the exact list with the official program page."""
    return f"""## {doc_type}\n\nDear [Recipient / Admissions Team],\n\nMy name is {name}, and I am interested in {prog} at {uni} in {dest}.\n\n[Add a truthful introduction and explain your academic background, motivation and relevant experience.]\n\nStudent-provided background:\n{background or '[Add relevant academic background and goals.]'}\n\n[Add specific reasons for choosing this program and your future plans.]\n\nThank you for your time and consideration.\n\nSincerely,\n{name}\n\n---\n*Draft only. Verify all details and replace placeholders before submission.*"""
