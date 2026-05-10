import streamlit as st
import json

st.title("OWNER DASHBOARD - Interview Responses")

try:
    with open("history.json", "r") as f:
        data = json.load(f)
except:
    data = []

if not data:
    st.warning("No responses yet.")
else:

    for i, item in enumerate(data):
        st.markdown(f"## Candidate Response {i+1}")

        st.write("Question:")
        st.info(item["question"])

        st.write("Answer:")
        st.success(item["answer"])

        st.write("Feedback:")
        st.warning(item["feedback"])

        st.markdown("---")