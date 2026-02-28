import google.generativeai as genai
from app.config import settings

genai.configure(api_key=settings.GEMINI_API_KEY) # type: ignore

def get_gemini_model(model_name: str = "gemini-2.5-flash-lite"):
    return genai.GenerativeModel(model_name=model_name) # type: ignore