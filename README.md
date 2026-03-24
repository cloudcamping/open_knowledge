# open_knowledge - AI Voice Agent

A Python-based AI Voice Agent with Speech-to-Text, LLM processing, and Text-to-Speech capabilities. Supports both OpenAI and Anthropic as LLM providers.

## Features

- **Speech-to-Text**: OpenAI Whisper API or local speech recognition
- **LLM Integration**: OpenAI (GPT-4o) and Anthropic (Claude) support
- **Text-to-Speech**: OpenAI TTS API or local pyttsx3 (offline)
- **Real-time WebSocket**: Push-to-talk voice interaction in the browser
- **HTTP API**: REST endpoint for audio file processing
- **Browser UI**: Minimal single-page interface with voice and text input

## Quick Start

```bash
# Clone and setup
cp .env.example .env
# Edit .env with your API keys

# Install
pip install -e .

# Run
python -m app.main
```

Open http://localhost:8000 in your browser.

## Configuration

All settings are configured via environment variables or a `.env` file:

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | - | OpenAI API key |
| `ANTHROPIC_API_KEY` | - | Anthropic API key |
| `LLM_PROVIDER` | `openai` | `openai` or `anthropic` |
| `LLM_MODEL` | auto | Model name (auto-detected per provider) |
| `STT_PROVIDER` | `openai_whisper` | `openai_whisper` or `local` |
| `TTS_PROVIDER` | `local` | `openai` or `local` |
| `SYSTEM_PROMPT` | Helpful assistant | Custom system prompt |
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `8000` | Server port |

## API Endpoints

- `GET /` - Browser UI
- `POST /api/voice` - Upload audio, get audio response
- `POST /api/reset` - Reset conversation history
- `WebSocket /ws/voice` - Real-time voice interaction

## Architecture

```
Browser (mic) --> WebSocket --> STT --> LLM --> TTS --> WebSocket --> Browser (speaker)
```

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
