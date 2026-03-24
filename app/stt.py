import io

from app.config import get_settings


async def transcribe(audio_bytes: bytes, content_type: str = "audio/webm") -> str:
    settings = get_settings()

    if settings.stt_provider == "openai_whisper":
        return await _transcribe_openai(audio_bytes, content_type)
    return await _transcribe_local(audio_bytes)


async def _transcribe_openai(audio_bytes: bytes, content_type: str) -> str:
    import asyncio

    from openai import OpenAI

    settings = get_settings()
    client = OpenAI(api_key=settings.openai_api_key)

    ext_map = {
        "audio/webm": "webm",
        "audio/wav": "wav",
        "audio/mpeg": "mp3",
        "audio/mp4": "mp4",
        "audio/ogg": "ogg",
    }
    ext = ext_map.get(content_type, "webm")
    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = f"audio.{ext}"

    result = await asyncio.to_thread(
        client.audio.transcriptions.create,
        model="whisper-1",
        file=audio_file,
    )
    return result.text


async def _transcribe_local(audio_bytes: bytes) -> str:
    import asyncio

    import speech_recognition as sr

    recognizer = sr.Recognizer()
    audio_file = io.BytesIO(audio_bytes)

    with sr.AudioFile(audio_file) as source:
        audio_data = recognizer.record(source)

    text = await asyncio.to_thread(recognizer.recognize_google, audio_data)
    return text
