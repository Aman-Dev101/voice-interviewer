# Voice AI Mock Interviewer
 
Practise technical interviews out loud. The app asks a question, listens to your answer, asks follow-ups, scores each answer and writes a study plan.
 
![Demo](docs/demo_voice.png)
 
## Contents
- [Features](#features)
- [Architecture](#architecture)
- [Engineering decisions](#engineering-decisions)
- [Results](#results)
- [Project structure](#project-structure)
- [Setup](#setup)
- [Challenges and fixes](#challenges-and-fixes)
- [Limitations](#limitations)
- [Future improvements](#future-improvements)
 
## Features
- Voice answers transcribed locally with Whisper
- Questions streamed to the browser and spoken aloud
- Follow-ups on weak answers
- Scores and feedback through model tool calling
- Saved session that can be resumed
- Final report with strengths, weak areas and a study plan
- Terminal version for text and voice testing
 
## Architecture
```mermaid
sequenceDiagram
  participant B as Browser
  participant S as FastAPI server
  participant W as Whisper (local)
  participant G as Gemini
  S->>G: request next question
  G-->>S: streamed text
  S-->>B: tokens over WebSocket
  B->>B: speak question
  B->>S: 16 kHz audio
  S->>W: transcribe
  S-->>B: transcript
  par scoring
    S->>G: grade answer (tool call)
  and next question
    S->>G: stream next question
  end
  S-->>B: scores and report
```
 
## Engineering decisions
| Decision | Reason |
|---|---|
| Whisper runs locally | Free, and audio is not sent to the model API |
| WebSocket | Two-way: audio in, tokens out |
| Scoring runs in the background | The next question does not wait for grading |
| Scores saved through a tool | Arguments are validated by code |
| Average computed in Python | Arithmetic should not depend on the model |
| Session written to a temp file, then renamed | A crash is less likely to corrupt it |
| Browser sends raw audio | No server-side audio format conversion |
 
**Tool calling:** the terminal version lets the model call `get_question` (question bank) and `record_score`. The web version streams questions directly and exposes only `record_score`.
 
**Edge cases handled:** blocked microphone, unclear or empty audio, oversized audio, disconnect and resume, damaged session file, API errors (retries for non-streamed calls; the streamed question asks you to reconnect).
 
## Results
| Measure | Value |
|---|---|
| Grading test cases | 5/5 in expected range |
| Median transcription | 2.90s |
| Median first token | 2.83s |
| Median full question | 3.32s |
 
Measured on an i3 laptop with 8 GB RAM. Sample sizes are small (5 for transcription and first token). The grading test covers one question with five answers: correct, misheard, incomplete, wrong and off topic.
 
## Project structure
| Path | Purpose |
|---|---|
| `server.py` | WebSocket interview server |
| `static/index.html` | Web interface |
| `llm.py` | Model calls, tool loop, grading instructions |
| `tools.py` | Question bank and score tools |
| `session.py` | Interview memory |
| `transcriber.py` | Whisper speech to text |
| `report.py` | Feedback report |
| `metrics.py` | Latency log and summary |
| `eval_scoring.py` | Grading fairness test |
| `interviewer.py`, `recorder.py`, `speaker.py` | Terminal version |
| `test_client.py` | Terminal WebSocket client |
| `tests/` | Session and score validation tests |
 
## Setup
```bash
git clone https://github.com/Aman-Dev101/voice-interviewer.git
cd voice-interviewer
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
Create `.env` with `GEMINI_API_KEY=your_key`, then:
```bash
python -m uvicorn server:app     # http://127.0.0.1:8000
python interviewer.py            # terminal version
python eval_scoring.py
python metrics.py
python -m pytest tests
```
The first start downloads the Whisper `small.en` model (several hundred MB).
 
## Challenges and fixes
| Problem | Cause | Fix |
|---|---|---|
| Feedback attached to the wrong answer | Model saw the whole history and picked an older answer | Pass the exact latest question and answer |
| Extra tool calls and repetitive questions | Scoring had both tools; prompt allowed staying on one topic | Give scoring one tool; ask for a new subtopic |
| Whisper library crashed on audio files | Version mismatch in its audio decoder | Load audio with NumPy instead |
| Server could not import packages | `uvicorn` ran from the system Python | Use `python -m uvicorn` |
| Unfairly low scores | Misheard words looked rude or wrong to the grader | Grader infers intended terms; larger Whisper model; vocabulary hint |
 
The last one matters most: speech recognition errors were being counted against the candidate. A test case with deliberately misheard words now scores 10/10.
 
## Limitations
- One user at a time (shared session file)
- Technical terms can still be misheard
- The terminal version's final scoring does not use the speech-tolerant grading instructions
- An answer can stay unscored if you disconnect during grading
- Streamed questions have no automatic retry
- Grading is model-based and can vary between runs
 
## Future improvements
- Separate sessions per user with a database
- Let users edit a transcript before grading
- Stop recording automatically on silence
- Interrupt the spoken question by talking
- Code-writing questions with sandboxed execution
- Larger grading benchmark compared with human scores
- Better interface and progress history