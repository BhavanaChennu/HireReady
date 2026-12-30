"""One interface for Gemini and Groq (both speak the OpenAI API format)."""
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

PROVIDERS = [
    ("GEMINI", "https://generativelanguage.googleapis.com/v1beta/openai/"),
    ("GROQ", "https://api.groq.com/openai/v1"),
]


def ask_json(system: str, user: str) -> dict:
    """Try Gemini first, then Groq. Returns parsed JSON."""
    errors = []
    for name, url in PROVIDERS:
        key = os.getenv(f"{name}_API_KEY")
        if not key:
            continue
        try:
            client = OpenAI(api_key=key, base_url=url, timeout=60)
            res = client.chat.completions.create(
                model=os.environ[f"{name}_MODEL"],
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                response_format={"type": "json_object"},
            )
            return json.loads(res.choices[0].message.content)
        except Exception as e:
            errors.append(f"{name}: {e}")
    raise RuntimeError("; ".join(errors) or "No API key found in .env")
