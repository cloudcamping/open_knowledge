import asyncio

from app.config import get_settings


async def generate_response(conversation: list[dict]) -> str:
    settings = get_settings()

    if settings.llm_provider == "anthropic":
        return await _generate_anthropic(conversation)
    return await _generate_openai(conversation)


async def _generate_openai(conversation: list[dict]) -> str:
    from openai import OpenAI

    settings = get_settings()
    client = OpenAI(api_key=settings.openai_api_key)

    messages = [{"role": "system", "content": settings.system_prompt}] + conversation

    response = await asyncio.to_thread(
        client.chat.completions.create,
        model=settings.resolved_llm_model,
        messages=messages,
    )
    return response.choices[0].message.content


async def _generate_anthropic(conversation: list[dict]) -> str:
    from anthropic import Anthropic

    settings = get_settings()
    client = Anthropic(api_key=settings.anthropic_api_key)

    response = await asyncio.to_thread(
        client.messages.create,
        model=settings.resolved_llm_model,
        max_tokens=1024,
        system=settings.system_prompt,
        messages=conversation,
    )
    return response.content[0].text
