import pandas as pd
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

def generate_insights(df: pd.DataFrame) -> str:
    if df.empty:
        return "No expense data available to generate insights."

    summary_text = df.groupby('Category')['Amount'].sum().reset_index().to_string(index=False)

    prompt = f"""
You are a smart personal finance assistant.
Here is the user's spending data:

{summary_text}

Generate a few human-friendly insights and suggestions.
Highlight high-spending categories, trends, and saving tips.
    """

    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating insights: {e}"
