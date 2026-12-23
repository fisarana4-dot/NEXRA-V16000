import os
from fastapi import APIRouter
from google import genai
router = APIRouter()
@router.post("/ask-ai")
async def ask_ai(prompt: str):
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    res = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return {"reply": res.text}
