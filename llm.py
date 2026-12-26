from google.genai import types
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

def ask_with_tools(prompt, system, tools, max_rounds=4):
    registry = {f.__name__: f for f in tools}
    config = types.GenerateContentConfig(
        system_instruction=system, tools=tools,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True))
    contents = [types.Content(role="user", parts=[types.Part(text=prompt)])]
    for _ in range(max_rounds):
        for wait in (5, 15, 30, None):
            try:
                r = client.models.generate_content(
                    model="gemini-3.5-flash-lite", contents=contents, config=config)
                break
            except errors.APIError as e:
                if wait is None or e.code not in (429, 500, 503, 504):
                    raise
                time.sleep(wait)
        if not r.function_calls:
            return (r.text or "").strip()
        contents.append(r.candidates[0].content)
        results = []
        for call in r.function_calls:
            print(f"[tool] {call.name} {call.args}")
            try:
                result = registry[call.name](**call.args)
            except (KeyError, TypeError, ValueError) as e:
                result = {"error": str(e)}
            results.append(types.Part(function_response=types.FunctionResponse(
                id=call.id, name=call.name, response=result)))
        contents.append(types.Content(role="user", parts=results))
    raise RuntimeError("Too many tool calls")