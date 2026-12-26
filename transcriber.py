import wave
import numpy as np
import time
from faster_whisper import WhisperModel

model = WhisperModel("base.en", device="cpu", compute_type="int8")

def transcribe(path):
    start = time.perf_counter()
    with wave.open(path, "rb") as f:
        frames = f.readframes(f.getnframes())
    audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768
    segments, _ = model.transcribe(audio, vad_filter=True)
    text = " ".join(s.text.strip() for s in segments)
    print(f"(transcribed in {time.perf_counter() - start:.1f}s)")
    return text

if __name__ == "__main__":
    print(transcribe("answer.wav"))