from app.config import get_settings
from app.llm import generate_response
from app.stt import transcribe
from app.tts import synthesize


class VoiceAgent:
    def __init__(self):
        self.conversation: list[dict] = []

    async def process(self, audio_bytes: bytes, content_type: str = "audio/webm") -> tuple[bytes, str, str, str]:
        """Process audio input and return audio response.

        Returns:
            (audio_bytes, audio_content_type, user_text, assistant_text)
        """
        # Speech-to-Text
        user_text = await transcribe(audio_bytes, content_type)

        # LLM
        self.conversation.append({"role": "user", "content": user_text})
        assistant_text = await generate_response(self.conversation)
        self.conversation.append({"role": "assistant", "content": assistant_text})

        # Text-to-Speech
        response_audio, audio_content_type = await synthesize(assistant_text)

        return response_audio, audio_content_type, user_text, assistant_text

    async def process_text(self, text: str) -> tuple[bytes, str, str]:
        """Process text input and return audio response.

        Returns:
            (audio_bytes, audio_content_type, assistant_text)
        """
        self.conversation.append({"role": "user", "content": text})
        assistant_text = await generate_response(self.conversation)
        self.conversation.append({"role": "assistant", "content": assistant_text})

        response_audio, audio_content_type = await synthesize(assistant_text)
        return response_audio, audio_content_type, assistant_text

    def reset(self):
        self.conversation.clear()
