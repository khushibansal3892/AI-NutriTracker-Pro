import json
import streamlit as st
from groq import Groq
from config import GROQ_API_KEY

ACTIVE_MODEL = "openai/gpt-oss-120b"


def is_api_key_valid():
    return bool(
        GROQ_API_KEY
        and GROQ_API_KEY.strip()
        and GROQ_API_KEY != "YOUR_GROQ_API_KEY_HERE"
    )


def query_groq_text(prompt):
    if not is_api_key_valid():
        st.error("Please paste your Groq API Key in config.py file.")
        return {
            "food_name": prompt,
            "calories": 250.0,
            "protein": 10.0,
            "carbs": 30.0,
            "fats": 5.0,
        }

    try:
        client = Groq(api_key=GROQ_API_KEY)
        system_prompt = (
            "You are a precise nutrition estimator. Output strictly valid JSON with keys: "
            "'food_name' (str), 'calories' (float), 'protein' (float), 'carbs' (float), 'fats' (float). "
            "Do not include markdown or backticks."
        )

        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": f"Estimate nutritional content for: {prompt}",
                },
            ],
            model=ACTIVE_MODEL,
            response_format={"type": "json_object"},
        )

        raw_text = (
            chat_completion.choices[0]
            .message.content.strip()
            .replace("```json", "")
            .replace("```", "")
        )
        return json.loads(raw_text)

    except Exception as e:
        st.error(f"Groq Text AI Error: {e}")
        return {
            "food_name": prompt,
            "calories": 250.0,
            "protein": 10.0,
            "carbs": 30.0,
            "fats": 5.0,
        }


def query_groq_assistant(prompt, context_info):
    if not is_api_key_valid():
        return "Please paste your Groq API Key in config.py file."

    try:
        client = Groq(api_key=GROQ_API_KEY)
        system_instruction = f"You are an expert AI Nutritionist. Context: {context_info}"

        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt},
            ],
            model=ACTIVE_MODEL,
        )
        return chat_completion.choices[0].message.content

    except Exception as e:
        return f"AI Assistant Error: {e}"
