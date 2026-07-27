from groq import Groq
import json
import streamlit as st
from config import GROQ_API_KEY

def is_api_key_valid():
    return GROQ_API_KEY and GROQ_API_KEY != "PASTE_YOUR_GROQ_API_KEY_HERE"

def query_groq_text(prompt):
    if not is_api_key_valid():
        return {"food_name": prompt, "calories": 350.0, "protein": 15.0, "carbs": 45.0, "fats": 12.0, "notes": "API Key Missing in config.py!"}
    try:
        client = Groq(api_key=GROQ_API_KEY)
        system_instruction = """
        You are a nutrition expert. Analyze the food description provided by the user.
        Provide realistic nutritional estimates in JSON format ONLY matching this schema:
        {
            "food_name": "identified item name",
            "calories": number,
            "protein": number,
            "carbs": number,
            "fats": number,
            "notes": "short description"
        }
        Do NOT output markdown formatting like ```json. Output ONLY raw JSON text.
        """
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": f"Analyze meal: {prompt}"}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.2
        )
        raw_text = chat_completion.choices[0].message.content.strip().replace("```json", "").replace("```", "").strip()
        return json.loads(raw_text)
    except Exception as e:
        st.error(f"Groq Text AI Error: {e}")
        return {"food_name": prompt, "calories": 250.0, "protein": 10.0, "carbs": 30.0, "fats": 8.0, "notes": "Fallback estimate."}

def query_groq_assistant(prompt, context_info):
    if not is_api_key_valid():
        return "Please paste your Groq API Key in config.py file."
    try:
        client = Groq(api_key=GROQ_API_KEY)
        system_instruction = f"You are an expert AI Nutritionist. Context: {context_info}"
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt}
            ],
            model="llama-3.3-70b-versatile"
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"AI Assistant Error: {e}"