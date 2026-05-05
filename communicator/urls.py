from django.urls import path
from . import views
from . import api_views

app_name = 'communicator'

urlpatterns = [
    # ── Page routes (serve HTML templates) ───────────────────────
    path(
        '',
        views.board_view,
        name='board'
    ),
    path(
        'category/<slug:slug>/',
        views.category_view,
        name='category'
    ),
    path(
        'settings/',
        views.settings_view,
        name='settings'
    ),

    # ── API: Read-only data ──────────────────────────────────────
    path(
        'api/categories/',
        api_views.CategoryListView.as_view(),
        name='api-category-list'
    ),
    path(
        'api/categories/<slug:slug>/',
        api_views.CategoryDetailView.as_view(),
        name='api-category-detail'
    ),
    path(
        'api/phrases/',
        api_views.PhraseListView.as_view(),
        name='api-phrase-list'
    ),
    path(
        'api/emotions/',
        api_views.EmotionListView.as_view(),
        name='api-emotion-list'
    ),

    # ── API: Outgoing communication ──────────────────────────────
    path(
        'api/communicate/',
        api_views.communicate_view,
        name='api-communicate'
    ),

    # ── API: Incoming comprehension aid ──────────────────────────
    path(
        'api/rephrase/',
        api_views.rephrase_view,
        name='api-rephrase'
    ),

    # ── API: Text-to-speech ──────────────────────────────────────
    path(
        'api/tts/',
        api_views.tts_view,
        name='api-tts'
    ),
]

