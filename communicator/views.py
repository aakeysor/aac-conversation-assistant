"""
Template views — serve the actual HTML pages.
Templates are built in Part 3.
"""

from django.shortcuts import render, get_object_or_404
from .models import Category, Phrase, EmotionPreset


def board_view(request):
    """
    GET /
    The main communication board — home screen of the app.
    Contains two distinct panels:

    1. INCOMING panel (top):
       • 🎤 Listen button → starts STT for incoming speech
       • "What they said" display → shows transcription
       • 🔄 Rephrase button → simplifies for comprehension
       • Simplification level toggle (simple / simpler / simplest)

    2. OUTGOING panel (below):
       • Phrase bar → "I want to say..." builder
       • AI Suggestions → contextual phrase recommendations
       • Category grid → Greetings, Basic, Feelings, etc.
       • 🔊 Speak button → emotion picker → TTS playback
       • URGENT button → immediate emergency communication
    """
    categories = Category.objects.all()  # All 8, including Urgent
    urgent_category = Category.objects.filter(is_urgent=True).first()
    emotions = EmotionPreset.objects.all()

    suggestion_phrases = Phrase.objects.filter(
        category__slug__in=['greetings', 'basic']
    ).order_by('?')[:8]

    context = {
        'categories': categories,
        'urgent_category': urgent_category,
        'emotions': emotions,
        'suggestion_phrases': suggestion_phrases,
    }
    return render(request, 'communicator/board.html', context)


def category_view(request, slug):
    """
    GET /category/<slug>/
    Shows all phrases within a specific category.
    Tapping a phrase adds it to the outgoing phrase bar (via JS).
    """
    category = get_object_or_404(Category, slug=slug)
    phrases = category.phrases.all()
    emotions = EmotionPreset.objects.all()

    context = {
        'category': category,
        'phrases': phrases,
        'emotions': emotions,
    }
    return render(request, 'communicator/category.html', context)


def settings_view(request):
    """
    GET /settings/
    User preferences — voice selection, default emotion,
    display options, AI toggles. Fully built in Part 8.
    """
    return render(request, 'communicator/settings.html')

