# AAC Conversation Assistant

A web-based augmentative and alternative communication (AAC) tool built with Django and Django REST Framework. Designed for non-verbal and partially verbal individuals, it provides two-way conversation support: real-time listening and rephrasing of incoming speech, and emotionally expressive text-to-speech for outgoing responses.

Developed as part of BEN 490: Innovations for Humanity at Syracuse University, informed by in-depth interviews with four AAC users and their families in Central New York.

## Features

- **Emotion-First Compose & Speak** — User selects an emotion preset before composing, then builds a phrase with AI-powered suggestions and speaks it through edge-tts with SSML prosody parameters. Emotion shapes the entire interaction, not just the voice.
- **Listen & Rephrase** — Captures conversation partner's speech via the Web Speech API and simplifies it into three levels (simple, simpler, simplest) using a local LLM, acting as an AI-powered comprehension aide.
- **Urgent Phrases** — Pre-programmed one-tap phrases for emergency situations (call 911, "I need help NOW", "I can't breathe", etc.).
- **Fully Local AI** — Phrase suggestions and rephrasing run via Ollama (phi3:mini) with no conversation data leaving the device.
- **Accessible Typography** — Atkinson Hyperlegible typeface throughout, designed by the Braille Institute for maximum character distinguishability.
- **Communication Logging** — All outgoing and incoming interactions are logged to improve AI personalisation over time.

## Requirements

- **Python** 3.10+
- **Django** 6.0+
- **Django REST Framework** 3.17+
- **edge-tts** 7.x (free Microsoft neural voices — no API key required)
- **Ollama** (with `phi3:mini` model pulled)
- A modern browser with Web Speech API support (Chrome or Edge recommended)

## Setup

```bash
# 1. Clone the repository
git clone https://github.com/aakeysor/aac-conversation-assistant.git
cd aac-conversation-assistant

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Run database migrations
python3 manage.py migrate

# 5. Seed the database with categories, phrases, and emotion presets
python3 manage.py seed_phrases

# 6. Install and start Ollama (if not already running)
#    See https://ollama.com for installation
ollama pull phi3:mini
ollama serve   # runs on localhost:11434 by default

# 7. Start the development server
python3 manage.py runserver
```

Open `http://localhost:8000` in Chrome or Edge.

## Project Structure

```
aac_project/
├── aac_project/                # Django project settings
│   ├── settings.py             # TTS voice, Ollama config, media paths
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── communicator/               # Core app
│   ├── models.py               # Category, Phrase, EmotionPreset,
│   │                           #   CommunicationLog, IncomingLog, UserProfile
│   ├── views.py                # Page views (board, category, settings)
│   ├── api_views.py            # REST API endpoints (communicate, rephrase, tts)
│   ├── serialisers.py          # DRF serialisers
│   ├── urls.py                 # Page routes + API routes
│   ├── admin.py
│   ├── management/
│   │   └── commands/
│   │       └── seed_phrases.py # Seeds categories, phrases, and emotion presets
│   ├── static/
│   │   └── communicator/
│   │       ├── css/board.css   # Main stylesheet
│   │       └── js/board.js     # Frontend logic (emotion picker, STT, TTS,
│   │                           #   phrase building, rephrase, suggestions)
│   ├── templates/
│   │   └── communicator/
│   │       ├── base.html       # Base template (Atkinson Hyperlegible, layout)
│   │       ├── board.html      # Main communication board
│   │       ├── category.html   # Category phrase view
│   │       └── settings.html   # User preferences
│   └── migrations/
├── requirements.txt
└── manage.py
```

## API Endpoints

| Method | Endpoint                     | Description                                      |
|--------|------------------------------|--------------------------------------------------|
| GET    | `/api/categories/`           | List all categories with phrase counts            |
| GET    | `/api/categories/<slug>/`    | Single category with nested phrases               |
| GET    | `/api/phrases/?category=`    | Phrases, optionally filtered by category slug     |
| GET    | `/api/emotions/`             | All emotion presets for the picker                |
| POST   | `/api/communicate/`          | Log outgoing phrase, get AI follow-up suggestions |
| POST   | `/api/rephrase/`             | Simplify incoming speech (3 levels via Ollama)    |
| POST   | `/api/tts/`                  | Generate emotion-aware speech audio via edge-tts  |

## Emotion Presets

| Preset   | Emoji | Pitch  | Rate   | Volume | Style Tag |
|----------|-------|--------|--------|--------|-----------|
| Neutral  | 😐    | +0%    | +0%    | +0dB   | —         |
| Happy    | 😊    | +12%   | +10%   | +3dB   | cheerful  |
| Sad      | 😢    | −8%    | −15%   | −4dB   | sad       |
| Angry    | 😠    | +5%    | +8%    | +6dB   | angry     |
| Calm     | 😌    | −3%    | −12%   | −2dB   | calm      |
| Excited  | 🎉    | +18%   | +20%   | +5dB   | cheerful  |
| Urgent   | 🚨    | +8%    | +25%   | +8dB   | —         |

## Rephrase Levels

The incoming comprehension aid supports three simplification levels:

- **Simple** — Clearer wording, shorter sentences
- **Simpler** — Very basic vocabulary, 5–8 word sentences
- **Simplest** — Minimal words with emoji visual support

## Known Limitations

- **Web Speech API accuracy varies.** Recognition quality depends on browser, microphone, and accent. Chrome on desktop provides the best results.
- **Single-user prototype.** No authentication or multi-device sync. The UserProfile model exists but is not yet wired to the frontend.
- **Ollama resource usage.** phi3:mini requires approximately 2.3 GB of RAM. On resource-constrained devices, response latency may be noticeable.
- **TTS requires internet.** edge-tts streams audio from Microsoft's neural voice servers. Offline TTS with emotion support is not yet available at sufficient quality.

## Configuration

Key settings in `aac_project/settings.py`:

```python
OLLAMA_BASE_URL = 'http://localhost:11434'
OLLAMA_MODEL    = 'phi3:mini'
TTS_VOICE       = 'en-US-JennyNeural'
TTS_CACHE_DIR   = os.path.join(MEDIA_ROOT, 'tts_cache')
```

## Licence

Developed as part of BEN 490: Innovations for Humanity at Syracuse University (Spring 2026).
