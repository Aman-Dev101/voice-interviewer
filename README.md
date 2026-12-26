# Voice AI Mock Interviewer
Answer technical questions by voice and get follow-ups, scores and a study plan.

![Demo](docs/demo_voice.png)

## Architecture
```mermaid
flowchart LR
  A[Browser mic] -->|WebSocket audio| B[Whisper on CPU]
  B --> C[Gemini]
  C -->|streamed question| D[Browser speaks it]
  C -->|tool call| E[Record score]
  E --> F[Feedback report]
```

## Engineering highlights
- Streaming questions, with scoring running in the background
- Model tool calling with validated arguments
- Saved session state: reconnect and resume
- Edge cases: blocked mic, empty audio, API errors and retries
- Grading that tolerates speech recognition mistakes

## Results
| Measure | Result |
|---|---|
| Grading test cases | 5/5 in expected range |
| Median transcription | 2.90s |
| Median first token | 2.83s |
| Median full question | 3.32s |

Measured on an i3 laptop with 8 GB RAM. The grading test is small (one question).

## Run
1. `pip install -r requirements.txt`
2. Put `GEMINI_API_KEY` in `.env`
3. `python -m uvicorn server:app`, then open http://127.0.0.1:8000

Terminal version: `python interviewer.py`. Tests: `python -m pytest tests`

## Limitations
- Single user (one shared session file)
- Question bank tool is used only in the terminal version