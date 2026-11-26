from fastapi import FastAPI
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from langserve import add_routes
import uvicorn
import os
from dotenv import load_dotenv


load_dotenv()


app = FastAPI(
    title="Langchain Server",
    version="1.0",
    description="Langchain Server for LLMs and its translation in german",
)

llm1 = ChatOllama(
    model=os.getenv("OLLAMA_MODEL1", "llama3.1:8b"),
    base_url="http://localhost:11434",
)

llm2 = ChatOllama(
    model=os.getenv("OLLAMA_MODEL2", "qwen2.5:7b"),
    base_url = "http://localhost:11434"
)

prompt1 = ChatPromptTemplate.from_messages(
    [
        ("system", "Write an English abstract of about 100 words. Return only the abstract."),
        ("human", "Topic: {topic}"),
    ]
)
prompt2 = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "Übersetze den folgenden englischen Text vollständig ins Deutsche. "
            "Bewahre seine Bedeutung und gib ausschließlich die deutsche Übersetzung aus.",
        ),
        ("human", "{prompt1}"),
    ]
)

add_routes(
    app,
    prompt1|llm1,
    path = '/essay'

)

add_routes(
    app,
    prompt2|llm2,
    path = "/language_translator"
)


if __name__ == "__main__":
    uvicorn.run(app, host = "localhost", port=8000)





