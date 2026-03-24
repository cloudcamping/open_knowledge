import asyncio
import io
import tempfile

from app.config import get_settings


async def synthesize(text: str) -> tuple[bytes, str]:
    """Convert text to speech audio. Returns (audio_bytes, content_type)."""
    settings = get_settings()

    if settings.tts_provider == "openai":
        return await _synthesize_openai(text)
    return await _synthesize_local(text)


async def _synthesize_openai(text: str) -> tuple[bytes, str]:
    from openai import OpenAI

    settings = get_settings()
    client = OpenAI(api_key=settings.openai_api_key)

    response = await asyncio.to_thread(
        client.audio.speech.create,
        model="tts-1",
        voice="alloy",
        input=text,
    )

    audio_bytes = await asyncio.to_thread(response.read)
    return audio_bytes, "audio/mpeg"


async def _synthesize_local(text: str) -> tuple[bytes, str]:
    import pyttsx3

    def _generate():
        engine = pyttsx3.init()
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            tmp_path = f.name
        engine.save_to_file(text, tmp_path)
        engine.runAndWait()
        with open(tmp_path, "rb") as f:
            return f.read()

    audio_bytes = await asyncio.to_thread(_generate)
    return audio_bytes, "audio/wav"
