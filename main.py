import os
from dotenv import load_dotenv
from fastapi import FastAPI
from langchain_groq import ChatGroq

# 1. Load environment variables (works locally with .env; Vercel uses dashboard env vars)
load_dotenv()

# 2. Initialize FastAPI (Vercel looks for this exact variable name: `app`)
app = FastAPI()

# 3. Setup Groq LLM
llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.7)


@app.get("/")
def home():
    return {"status": "ok", "message": "RAG Groq API is live on Vercel!"}


@app.get("/ask")
def ask(q: str = "I am building a RAG application in 30 days from scratch. Give me a 1-sentence motivation boost!"):
    response = llm.invoke(q)
    return {"question": q, "answer": response.content}
