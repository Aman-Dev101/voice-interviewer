from fastapi.responses import FileResponse
import asyncio
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from google.genai import types
from llm import client, ask_with_tools,GRADER
from tools import make_tools
from session import Session, PATH
from interviewer import SYSTEM, MAX_QUESTIONS, latest
from transcriber import transcribe_audio
from report import build_report
import time
from metrics import log_latency

app = FastAPI()

def score(session, prompt):
    GRADER + " Call record_score once."
    record_score = make_tools(session)[1]
    ask_with_tools(prompt, "You grade interview answers. Call record_score once.",
                   [record_score])

async def stream_question(ws, session):
    prompt = (f"Topic: {session.topic}\nInterview so far:\n{session.history()}\n"
              "Reply with only the next question. Ask a follow-up only if the last answer "
              "was weak; otherwise switch to a different subtopic not covered yet.")
    start = time.perf_counter()
    stream = await client.aio.models.generate_content_stream(
        model="gemini-3.5-flash-lite", contents=prompt,
        config=types.GenerateContentConfig(system_instruction=SYSTEM))
    text = ""
    async for chunk in stream:
        log_latency("full_question", time.perf_counter() - start)
        if chunk.text:
            if not text:
                log_latency("first_token", time.perf_counter() - start)
            text += chunk.text
            await ws.send_json({"type": "token", "text": chunk.text})
    if not text.strip():
        raise RuntimeError("Empty reply from model")
    session.turns.append({"question": text.strip(), "answer": None})
    session.save()
    await ws.send_json({"type": "end"})

async def receive_answer(ws):
    msg = await ws.receive()
    if msg["type"] == "websocket.disconnect":
        raise WebSocketDisconnect()
    data = msg.get("bytes")
    if data is None:
        return (msg.get("text") or "").strip()
    if len(data) % 4 or len(data) > 16000 * 4 * 90:  # float32, max 90 seconds
        return ""
    start = time.perf_counter()
    text = await asyncio.to_thread(transcribe_audio, np.frombuffer(data, np.float32))
    log_latency("transcription", time.perf_counter() - start)
    return text

@app.websocket("/interview")
async def interview(ws: WebSocket, topic: str = "Python"):
    await ws.accept()
    session = Session.load() or Session(topic[:50])
    try:
        if session.turns and not session.turns[-1]["answer"]:
            await ws.send_json({"type": "token", "text": session.turns[-1]["question"]})
            await ws.send_json({"type": "end"})
        elif len(session.turns) < MAX_QUESTIONS:
            await stream_question(ws, session)

        while session.turns[-1]["answer"] is None:
            answer = await receive_answer(ws)
            if not answer:
                await ws.send_json({"type": "retry", "text": "I didn't catch that"})
                continue
            session.turns[-1]["answer"] = answer
            session.save()
            await ws.send_json({"type": "transcript", "text": answer})
            scoring = asyncio.create_task(
                asyncio.to_thread(score, session, latest(session)))
            if len(session.turns) < MAX_QUESTIONS:
                await stream_question(ws, session)
            await scoring
            session.save()

        report = await asyncio.to_thread(build_report, session)
        await ws.send_json({"type": "done", "results": session.turns, "report": report})
        PATH.unlink(missing_ok=True)
        await ws.close()
    except WebSocketDisconnect:
        print("Client left; session saved")
    except Exception as e:
        print("Interview error:", e)
        await ws.send_json({"type": "error", "text": "Something failed. Reconnect to resume."})
        await ws.close()

@app.get("/")
def home():
    return FileResponse("static/index.html")