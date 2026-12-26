import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()
client = genai.Client(http_options={"timeout": 60000})

def ask(prompt, system=None):
    config = {"system_instruction": system} if system else None
    for wait in (5, 15, 30, None):
        try:
            r = client.models.generate_content(
                model="gemini-3.5-flash-lite", contents=prompt, config=config)
            return (r.text or "").strip()
        except errors.APIError as e:
            if wait is None or e.code not in (429, 500, 503, 504):
                raise
            print(f"API error {e.code}, retrying in {wait}s")
            time.sleep(wait)