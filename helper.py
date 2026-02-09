import requests
import speech_recognition as sr
import tempfile
import os
from gtts import gTTS
from dotenv import load_dotenv

load_dotenv()

def call_backend(query: str):
    res = requests.post(
        os.getenv("BACKEND_URL"),
        json={"query": query},
        timeout=60
    )
    res.raise_for_status()
    return res.json()


def speech_to_text(audio_bytes):
    recognizer = sr.Recognizer()

    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
        f.write(audio_bytes)
        audio_path = f.name

    try:
        with sr.AudioFile(audio_path) as source:
            audio = recognizer.record(source)
            text = recognizer.recognize_google(audio)
            return text
    except Exception as e:
        return None
    finally:
        os.remove(audio_path)


def text_to_speech(text: str):
    tts = gTTS(text=text, lang="en")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as f:
        tts.write_to_fp(f)
        audio_path = f.name

    return audio_path

