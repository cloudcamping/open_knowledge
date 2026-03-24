from unittest.mock import AsyncMock, patch

import pytest

from app.agent import VoiceAgent


@pytest.fixture
def agent():
    return VoiceAgent()


def test_agent_init(agent):
    assert agent.conversation == []


def test_agent_reset(agent):
    agent.conversation = [{"role": "user", "content": "hello"}]
    agent.reset()
    assert agent.conversation == []


@pytest.mark.asyncio
async def test_process_text(agent):
    with (
        patch("app.agent.generate_response", new_callable=AsyncMock) as mock_llm,
        patch("app.agent.synthesize", new_callable=AsyncMock) as mock_tts,
    ):
        mock_llm.return_value = "Hello! How can I help?"
        mock_tts.return_value = (b"fake-audio", "audio/wav")

        audio, ct, text = await agent.process_text("Hi there")

        assert audio == b"fake-audio"
        assert ct == "audio/wav"
        assert text == "Hello! How can I help?"
        assert len(agent.conversation) == 2
        assert agent.conversation[0] == {"role": "user", "content": "Hi there"}
        assert agent.conversation[1] == {
            "role": "assistant",
            "content": "Hello! How can I help?",
        }


@pytest.mark.asyncio
async def test_process_voice(agent):
    with (
        patch("app.agent.transcribe", new_callable=AsyncMock) as mock_stt,
        patch("app.agent.generate_response", new_callable=AsyncMock) as mock_llm,
        patch("app.agent.synthesize", new_callable=AsyncMock) as mock_tts,
    ):
        mock_stt.return_value = "What is the weather?"
        mock_llm.return_value = "I cannot check the weather, but it looks nice!"
        mock_tts.return_value = (b"audio-data", "audio/mpeg")

        audio, ct, user_text, assistant_text = await agent.process(
            b"fake-audio-input", "audio/webm"
        )

        assert user_text == "What is the weather?"
        assert assistant_text == "I cannot check the weather, but it looks nice!"
        assert audio == b"audio-data"
        assert len(agent.conversation) == 2
