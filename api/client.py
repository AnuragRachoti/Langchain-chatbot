import requests
import streamlit as st


def invoke(route, inputs):
    response = requests.post(
        f"http://localhost:8000{route}/invoke",
        json={"input": inputs},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["output"]["content"]


st.title("LANGCHAIN DEMO WITH different OLLAMA MODELS")

with st.form("essay"):
    topic = st.text_input("Essay topic").strip()
    submitted = st.form_submit_button("Generate essay and translation")

if submitted and topic:
    try:
        with st.spinner("Writing the English essay..."):
            essay = invoke("/essay", {"topic": topic})
        st.subheader("English essay")
        st.write(essay)

        with st.spinner("Translating the essay into German..."):
            translation = invoke("/language_translator", {"prompt1": essay})
        st.subheader("German translation")
        st.write(translation)
    except requests.RequestException as error:
        st.error(f"Request failed: {error}")
