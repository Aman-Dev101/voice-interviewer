import wave
import numpy as np
import sounddevice as sd

RATE = 16000

def record(path="answer.wav"):
    chunks = []
    if input("Press Enter to speak (or type quit): ").strip().lower() == "quit":
        return "quit"
    try:
        with sd.InputStream(samplerate=RATE, channels=1, dtype="int16",
                            callback=lambda data, *_: chunks.append(data.copy())):
            input("Recording... press Enter to stop")
    except sd.PortAudioError as e:
        print("Microphone problem:", e)
        return None

    audio = np.concatenate(chunks) if chunks else np.zeros((0, 1), dtype="int16")
    if len(audio) < RATE:
        print("Too short, please try again")
        return None
    if np.abs(audio.astype(np.int32)).max() < 500:
        print("I heard only silence, check your microphone")
        return None

    with wave.open(path, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(audio.tobytes())
    return path

if __name__ == "__main__":
    print("Saved:", record())