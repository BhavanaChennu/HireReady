import os
from types import SimpleNamespace

import streamlit as st

st.set_page_config(page_title="HireReady")

try:  # on Streamlit Cloud, keys come from Secrets
    os.environ.update({k: str(v) for k, v in st.secrets.items()})
except FileNotFoundError:
    pass  # locally, keys come from .env

from app.interview import Answer, answer, start
from app.main import analyze
from app.rag import ingest, notes

st.title("HireReady")
st.write("Find your skill gaps, then practise interview questions on them.")

try:
    if notes().count() == 0:
        with st.spinner("Preparing study notes"):
            ingest()
except Exception as e:
    st.error(f"Could not index the notes. Check your Gemini key. {e}")
    st.stop()

check, practise = st.tabs(["Check my resume", "Practise interview"])

with check:
    resume = st.file_uploader("Resume (PDF)", type="pdf")
    jd = st.text_area("Job description", height=200)
    if st.button("Analyse resume", disabled=not (resume and jd)):
        try:
            with st.spinner("Comparing"):
                st.session_state.result = analyze(SimpleNamespace(file=resume), jd)
        except Exception as e:
            st.error(getattr(e, "detail", str(e)))
    if r := st.session_state.get("result"):
        st.metric("Match score", f"{r.match_score}/100")
        st.write("**You have:** " + ", ".join(r.matched_skills))
        st.write("**Not found on your resume:** " + ", ".join(r.missing_skills))
        for step in r.study_plan:
            st.write(f"- {step}")

with practise:
    skill = st.text_input("Skill to practise", placeholder="PyTorch")
    if st.button("Get questions", disabled=not skill):
        try:
            with st.spinner("Writing questions"):
                st.session_state.questions = start(skill)
        except Exception as e:
            st.error(getattr(e, "detail", str(e)))
    for q in st.session_state.get("questions", []):
        qid = q["question_id"]
        text = st.text_area(q["question"], key=qid, max_chars=3000)
        if st.button("Score my answer", key=f"b{qid}", disabled=not text):
            try:
                fb = answer(Answer(question_id=qid, answer=text))
                st.subheader(f"{fb.score}/10")
                if fb.correct_points:
                    st.success("Right: " + "; ".join(fb.correct_points))
                if fb.missed_points:
                    st.warning("Missed: " + "; ".join(fb.missed_points))
                st.write(fb.tip)
            except Exception as e:
                st.error(getattr(e, "detail", str(e)))
