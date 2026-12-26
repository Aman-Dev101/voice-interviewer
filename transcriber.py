import wave
import numpy as np
import time
from faster_whisper import WhisperModel

model = WhisperModel("base.en", device="cpu", compute_type="int8")

def transcribe_audio(audio):
    start = time.perf_counter()
    segments, _ = model.transcribe(audio, vad_filter=True,
                                   initial_prompt="Python interview. Big O, O(1), O(n), O(log n), tuple, decorator, GIL.")
    text = " ".join(s.text.strip() for s in segments)
    print(f"(transcribed in {time.perf_counter() - start:.1f}s)")
    return text

def transcribe(path):
    with wave.open(path, "rb") as f:
        frames = f.readframes(f.getnframes())
    return transcribe_audio(np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768)

if __name__ == "__main__":
    print(transcribe("answer.wav"))