"""
All JSON API endpoints.
These power the JavaScript on the frontend.
"""

from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Category, Phrase, EmotionPreset, CommunicationLog
from .serialisers import (CategoryListSerialiser, CategoryDetailSerialiser, PhraseSerialiser,
    EmotionPresetSerialiser, CommunicateRequestSerialiser, RephraseRequestSerialiser, TTSRequestSerialiser,)


# Read-only list/detail views
class CategoryListView(generics.ListAPIView):
    """
    GET /api/categories/
    Returns all categories with phrase counts for the home screen grid.
    """

    queryset = Category.objects.all()
    serializer_class = CategoryListSerialiser


class CategoryDetailView(generics.RetrieveAPIView):
    """
    GET /api/categories/<slug>/
    Returns a single category with all its nested phrases.
    """

    queryset = Category.objects.prefetch_related('phrases')
    serializer_class = CategoryDetailSerialiser
    lookup_field = 'slug'


class PhraseListView(generics.ListAPIView):
    """
    GET /api/phrases/?category=greetings
    Returns phrases, optionally filtered by category slug.
    """

    serializer_class = PhraseSerialiser

    def get_queryset(self):
        qs = Phrase.objects.select_related('category')
        cat_slug = self.request.query_params.get('category')
        if cat_slug:
            qs = qs.filter(category__slug=cat_slug)
        return qs


class EmotionListView(generics.ListAPIView):
    """
    GET /api/emotions/
    Returns all emotion presets for the emotion picker modal.
    """

    queryset = EmotionPreset.objects.all()
    serializer_class = EmotionPresetSerialiser




# ═════════════════════════════════════════════════════════════════════
# OUTGOING FLOW: User communicates a phrase
# ═════════════════════════════════════════════════════════════════════

@api_view(['POST'])
def communicate_view(request):
    """
    POST /api/communicate/
    Called when the user speaks a phrase outward (OUTGOING flow).
    Logs the communication and returns AI-powered suggestions
    for what to say next.

    Request body:
        {
            "original_text": "How are you?",
            "final_text": "How are you?",
            "emotion_id": 1,
            "source": "tap"
        }

    Response:
        {
            "logged": true,
            "suggestions": ["I'm doing well", "Nice to see you", ...]
        }
    """
    serialiser = CommunicateRequestSerialiser(data=request.data)
    serialiser.is_valid(raise_exception=True)
    data = serialiser.validated_data

    # Resolve the emotion preset (if provided)
    emotion = None
    emotion_id = data.get('emotion_id')
    if emotion_id:
        try:
            emotion = EmotionPreset.objects.get(id=emotion_id)
        except EmotionPreset.DoesNotExist:
            pass

    # Save to communication log (feeds AI personalisation)
    log_entry = CommunicationLog.objects.create(
        original_text=data['original_text'],
        final_text=data['final_text'],
        emotion_used=emotion,
        source=data['source'],
    )

    # ── AI Suggestions (stubbed — Part 5 implements fully) ───────
    suggestions = _get_fallback_suggestions(data['final_text'])

    return Response({
        'logged': True,
        'log_id': log_entry.id,
        'suggestions': suggestions,
    }, status=status.HTTP_201_CREATED)


# ═════════════════════════════════════════════════════════════════════
# INCOMING FLOW: Comprehension aid — rephrase what others said
# ═════════════════════════════════════════════════════════════════════

@api_view(['POST'])
def rephrase_view(request):
    """
    POST /api/rephrase/
    INCOMING COMPREHENSION AID.

    Another person spoke to the non-verbal user. The app transcribed
    their speech via STT. The user didn't understand and tapped
    "Rephrase." This endpoint simplifies the language.

    Many non-verbal individuals have co-occurring neurological
    conditions that affect language comprehension. This feature
    acts in place of a human aid who would normally paraphrase
    complex speech for the user.

    Supports three simplification levels:
      • 'simple'   — clearer wording, shorter sentences
      • 'simpler'  — very basic vocabulary, 5-8 word sentences
      • 'simplest' — minimal words with emoji visual support

    Request body:
        {
            "text": "Could you let me know your dietary preferences
                     so I can accommodate any restrictions?",
            "level": "simple",
            "context": "at a restaurant"
        }

    Response:
        {
            "original": "Could you let me know your dietary...",
            "rephrased": "What food can you eat? What food can't you eat?",
            "level": "simple",
            "all_levels": {
                "simple":   "What food can you eat? What food can't you eat?",
                "simpler":  "What food do you like? What food is bad for you?",
                "simplest": "Good food? 👍🍕  Bad food? 👎🥜"
            }
        }
    """
    serialiser = RephraseRequestSerialiser(data=request.data)
    serialiser.is_valid(raise_exception=True)
    data = serialiser.validated_data

    original = data['text']
    level = data['level']
    context = data.get('context', '')

    # ── AI Rephrasing (stubbed — Part 5 implements via Ollama) ───
    # For now, return rule-based simplifications as placeholders.
    all_levels = _get_fallback_rephrasings(original)

    return Response({
        'original': original,
        'rephrased': all_levels.get(level, all_levels['simple']),
        'level': level,
        'all_levels': all_levels,
    })


# ═════════════════════════════════════════════════════════════════════
# TTS: Emotion-aware speech generation
# ═════════════════════════════════════════════════════════════════════

@api_view(['POST'])
def tts_view(request):
    """
    POST /api/tts/
    Generates emotion-aware speech audio using edge-tts.
    Returns a URL to the generated audio file.

    Request body:
        {
            "text": "Hello, how are you?",
            "emotion_id": 1
        }

    Response:
        {
            "audio_url": "/media/tts_cache/abc123.mp3",
            "emotion": "Happy",
            "text": "Hello, how are you?"
        }

    Fully implemented in Part 6.
    """
    serialiser = TTSRequestSerialiser(data=request.data)
    serialiser.is_valid(raise_exception=True)
    data = serialiser.validated_data

    # ── TTS Generation (stubbed — Part 6 implements fully) ───────
    # The frontend falls back to Web Speech API until Part 6.
    return Response({
        'audio_url': None,
        'emotion': 'Neutral',
        'text': data['text'],
        'message': 'TTS engine connects in Part 6.',
    })


# ═════════════════════════════════════════════════════════════════════
# Fallback helpers (replaced by Ollama in Part 5)
# ═════════════════════════════════════════════════════════════════════

def _get_fallback_suggestions(last_phrase):
    """
    Simple rule-based suggestions for the OUTGOING flow.
    Maps common phrases to logical follow-ups.
    Replaced by Ollama in Part 5.
    """
    suggestion_map = {
        'hello': ['How are you?', 'Nice to see you', 'Good morning'],
        'how are you': ["I'm good", "I'm fine, thanks", 'And you?'],
        'yes': ['Thank you', 'OK', 'Great'],
        'no': ['Sorry', 'Maybe later', 'Thank you anyway'],
        'thank you': ["You're welcome", 'No problem', 'See you later'],
        'goodbye': ['See you later', 'Take care', 'Have a good day'],
        'i need help': ['Please come here', "It's urgent", 'Thank you'],
        "i'm hungry": [
            'Can I have food?', "What's for lunch?", 'Thank you'
        ],
    }

    lower = last_phrase.lower().strip().rstrip('?!.')
    if lower in suggestion_map:
        return suggestion_map[lower]

    return ['Yes', 'No', 'Thank you', 'Can you help me?']


def _get_fallback_rephrasings(text):
    """
    Rule-based simplification for the INCOMING comprehension aid.
    Returns all three simplification levels as a dict.
    Replaced by Ollama in Part 5 with real language processing.

    These are intentionally rough — just enough to test the UI
    flow before the AI is connected.
    """
    cleaned = text.strip()

    # Very basic fallback: just shorten sentences at punctuation
    sentences = [s.strip() for s in cleaned.replace('?', '.').split('.') if s.strip()]

    # 'simple' — keep the meaning, use shorter words
    simple = cleaned
    if len(cleaned) > 80:
        simple = '. '.join(sentences[:2]) + '.'

    # 'simpler' — break into very short statements
    simpler = simple
    if len(sentences) > 1:
        simpler = '. '.join(s[:40] for s in sentences[:3]) + '.'
    elif len(cleaned) > 50:
        words = cleaned.split()
        mid = len(words) // 2
        simpler = ' '.join(words[:mid]) + '. ' + ' '.join(words[mid:])

    # 'simplest' — minimal with emoji hint
    simplest_words = cleaned.split()[:6]
    simplest = ' '.join(simplest_words)
    if not simplest.endswith(('?', '.', '!')):
        simplest += '?'
    simplest += ' 🤔'

    return {
        'simple': simple,
        'simpler': simpler,
        'simplest': simplest,
    }

