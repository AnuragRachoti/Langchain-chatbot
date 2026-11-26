import os

import streamlit as st
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

load_dotenv()

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant. please respond to the user query in a concise and informative manner."),
        ("human", "Question: {question}"),
    ]
)

llm = ChatOllama(
    model=os.getenv("OLLAMA_MODEL", "llama3.1:8b"),
    base_url="http://localhost:11434",
)
chain = prompt | llm | StrOutputParser()

#steamlit app
st.title("Local LLaMA Chatbot")


input_text = st.text_input("Search any topic which you want to know about:").strip()

if input_text:
    with st.spinner("Generating response..."):
        response = chain.invoke({"question": input_text})
        st.write(response)
