import streamlit as st
import os
import json
import re
from dotenv import load_dotenv
from google import genai
from PyPDF2 import PdfReader

# ---------------- SETUP ----------------
load_dotenv()
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

st.title("AI Interview Assistant")

uploaded_file = st.file_uploader("Upload Resume (PDF)", type="pdf")
jd = st.text_area("Paste Job Description")

# ---------------- STATE ----------------
if "questions" not in st.session_state:
    st.session_state.questions = []

if "index" not in st.session_state:
    st.session_state.index = 0

if "feedback" not in st.session_state:
    st.session_state.feedback = ""

if "answered" not in st.session_state:
    st.session_state.answered = False

# ---------------- START INTERVIEW ----------------
if st.button("Start Interview") and uploaded_file and jd:

    pdf = PdfReader(uploaded_file)
    resume_text = ""

    for page in pdf.pages:
        if page.extract_text():
            resume_text += page.extract_text()

    prompt = f"""
Return ONLY a JSON array of 5 interview questions.

Format:
[
"Question 1",
"Question 2",
"Question 3",
"Question 4",
"Question 5"
]

Resume:
{resume_text}

Job Description:
{jd}
"""

    response = client.models.generate_content(
        model="models/gemini-2.5-flash",
        contents=prompt
    )

    try:
        match = re.search(r"\[.*\]", response.text, re.DOTALL)
        if match:
            st.session_state.questions = json.loads(match.group())
        else:
            st.session_state.questions = [response.text]
    except:
        st.session_state.questions = ["Error generating questions"]

    st.session_state.index = 0
    st.session_state.feedback = ""
    st.session_state.answered = False

# ---------------- INTERVIEW FLOW ----------------
if st.session_state.questions:

    i = st.session_state.index

    if i < len(st.session_state.questions):

        question = st.session_state.questions[i]

        st.subheader(f"Question {i+1}")
        st.write(question)

        answer = st.text_input("Your Answer", key=f"ans_{i}")

        if st.button("Submit Answer") and answer:

            feedback_prompt = f"""
Give ONLY feedback on the answer.
Do NOT give suggestions.

Question:
{question}

Answer:
{answer}
"""

            response = client.models.generate_content(
                model="models/gemini-2.5-flash",
                contents=feedback_prompt
            )

            st.session_state.feedback = response.text
            st.session_state.answered = True

            # ---------------- SAVE TO FILE ----------------
            data = {
                "question": question,
                "answer": answer,
                "feedback": response.text
            }

            try:
                with open("history.json", "r") as f:
                    history = json.load(f)
            except:
                history = []

            history.append(data)

            with open("history.json", "w") as f:
                json.dump(history, f, indent=2)

        if st.session_state.feedback:
            st.markdown("### Feedback")
            st.info(st.session_state.feedback)

        if st.session_state.answered:
            if st.button("Next Question"):
                st.session_state.index += 1
                st.session_state.feedback = ""
                st.session_state.answered = False
                st.rerun()

    else:
        st.success("Interview completed.")
        st.write("Owner can now view responses in dashboard.")