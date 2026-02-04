import os
import fastapi
from typing import Annotated
from fastapi import File, UploadFile 
from fastapi import FastAPI
from pydantic import BaseModel
import chromadb
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
app=FastAPI()
client=chromadb.Client()
collection=client.get_or_create_collection(name="docs")
model=genai.GenerativeModel("gemini-2.5-flash")

class TextData(BaseModel):
    text:str

@app.get("/")
def home():
    return{"message":"Resume+FastAPI"}

@app.post("/files/")
def create_file(file: Annotated[bytes, File()]):
    return {"file_size": len(file)}


@app.post("/uploadfile/")
def create_upload_file(file: UploadFile):
    return {"filename": file.filename}

@app.post("/ask")
def ask(data:TextData):
    results=collection.query(
        query_text=[data.text],
        n_results=1
    )
    context=""
    prompt="""
    You are the senior backend engineer. Give the output based on the question and uploaded file.
    question:
    {data.text}
    
    file:
    {file.filename}
    """
    response=model.generate_content(prompt)
    return{"answer":response.text}