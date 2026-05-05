from django.db import models
from django.conf import settings


class Category(models.Model):
    """
    A grouping for phrases, shown as cards on the home screen or as tabs when browsing.
    Maps to the Figma categories:
    Keyboard, Greetings, Basic, Feelings, Needs, Questions, Social.
    """

    name = models.CharField(
        max_length=50,
        help_text="Display name, e.g. 'Greetings'"
    )
    slug = models.SlugField(
        unique=True,
        help_text="URL-safe identifier, e.g. 'greetings'"
    )
    emoji = models.CharField(
        max_length=10,
        blank=True,
        help_text="Emoji shown on the category card"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Left-to-right display order"
    )
    is_urgent = models.BooleanField(
        default=False,
        help_text="If True, rendered as the red URGENT button"
    )

    class Meta:
        ordering = ['order']
        verbose_name_plural = 'categories'

    def __str__(self):
        return f"{self.emoji} {self.name}"


class Phrase(models.Model):
    """
    A single phrase within a category.
    Users can click these to build messages within the phrase bar.
    """

    text = models.CharField(
        max_length=200,
        help_text="The phrase text, e.g. 'How are you?'"
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='phrases',
        help_text="The category this phrase belongs to"
    )
    emoji = models.CharField(
        max_length=10,
        blank=True,
        help_text="Optional emoji shown on the phrase card"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order within the category"
    )
    is_custom = models.BooleanField(
        default=False,
        help_text="True if created by the user"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )


    class Meta:
        ordering = ['order', 'text']

    def __str__(self):
        return self.text



class EmotionPreset(models.Model):
    """
    Defines an emotion for the TTS emotion picker modal.
    Each emotion maps to SSML prosody parameters that shape
    how edge-tts renders the voice.

    Example SSML prosody for "Happy" emotion:
        <prosody pitch="+10%" rate="+15%" volume="+5dB">
            Hello, how are you?
        </prosody>
    """

    name = models.CharField(
        max_length=50,
        unique=True,
        help_text="Emotion name, e.g. 'Happy'"
    )
    emoji = models.CharField(
        max_length=10,
        help_text="Emoji for the picker button"
    )

    # SSML prosody parameters, control how the voice sounds
    pitch = models.CharField(
        max_length=20,
        default='+0%',
        help_text="SSML pitch adjustment"
    )
    rate = models.CharField(
        max_length=20,
        default='+0%',
        help_text="SSML speaking rate"
    )
    volume = models.CharField(
        max_length=20,
        default='+0dB',
        help_text="SSML speaking volume"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Left-to-right display order in emotion picker modal"
    )

    # Optional: a style hint to edge-tts
    # For voices that support style tags (like JennyNeural)
    style_tag = models.CharField(
        max_length=50,
        blank=True,
        help_text=(
            "Optional edge-tts style tag if the voice support it, "
            "e.g. 'cheerful', 'sad', 'angry'. Leave black to rely"
            "on prosody parameters only."
        )
    )


    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.emoji} {self.name}"

    def to_ssml_prosody(self, text):
        """
        Wraps the given text in SSML prosody style.
        Returns a complete SSML document string.
        """

        return (
            '<speak version="1.0" '
            'xmlns="http://www.w3.org/2001/10/synthesis" '
            'xml:lang="en-US">'
            f'<voice name="{settings.TTS_VOICE}">'
            f'<prosody pitch="{self.pitch}" '
            f'rate="{self.rate}" '
            f'volume="{self.volume}" '
            f'{text}'
            '</prosody>'
            '</voice>'
            '</speak>'
        )


class CommunicationLog(models.Model):
    """
    Records every phrase the user communicates outward.
    History is given to Ollama, allowing the AI to:
    - Suggest contextually relevant phrases
    - Personalise suggestions based on user patterns
    - Rephrase spoken text more intelligently over time.
    """

    original_text = models.TextField(
        help_text="The raw text (typed, tapped, or selected from suggestions)"
    )
    final_text = models.TextField(
        help_text="The text that was actually spoken aloud via TTS"
    )
    emotion_used = models.ForeignKey(
        'EmotionPreset',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Which emotion was selected for TTS playback"
    )
    source = models.CharField(
        max_length=20,
        choices=[
            ('tap', 'Tapped phrase button'),
            ('keyboard', 'Typed on keyboard'),
            ('suggestion', 'Selected from AI suggestions'),
        ],
        default='tap',
        help_text="How the user entered this text"
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )


    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        preview = (
            self.final_text[:50] + '...'
            if len(self.final_text) > 50
            else self.final_text
        )
        return f"[{self.source}] {preview}"


class IncomingLog(models.Model):
    """
    Records incoming speech from other people, transcribes via STT,
    and optionally simplifies by the AI comprehension aid.

    Helps Ollama:
    - Learn which types of language the user needs simplified.
    - Understand the user's typical conversational contexts.
    - Improve simplification quality over time.
    """

    original_text = models.TextField(
        help_text="What the other speaker said (raw STT transcription)"
    )
    simplified_simple = models.TextField(
        blank=True,
        help_text="'Simple' level phrasing – clearer wording"
    )
    simplified_simpler = models.TextField(
        blank=True,
        help_text="'Simpler' level – very basic vocabulary"
    )
    simplified_simplest = models.TextField(
        blank=True,
        help_text="'Simplest' level – minimal words with emojis"
    )
    level_viewed = models.CharField(
        max_length=20,
        choices=[
            ('none', 'Did not rephrase'),
            ('simple', 'Simple'),
            ('simpler', 'Simpler'),
            ('simplest', 'Simplest'),
        ],
        default='none',
        help_text="Which simplification level the user viewed"
    )
    context = models.CharField(
        max_length=200,
        blank=True,
        help_text="Situational context, e.g. 'at doctor', 'at school'"
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        preview = (
            self.original_text[:50] + '...'
            if len(self.original_text) > 50
            else self.original_text
        )
        level = self.level_viewed
        return f"[heard → {level}] {preview}"



class UserProfile(models.Model):
    """
    Stores preferences for voice, display, and AI behaviour.
    Linked 1:1 with Django's built-in User model.
    """

    user = models.OneToOneField(
        'auth.User',
        on_delete=models.CASCADE,
        related_name='aac_profile'
    )

    # Voice preferences
    preferred_voice = models.CharField(
        max_length=100,
        default='en-US-JennyNeural',
        help_text="edge-tts voice identifier"
    )
    default_emotion = models.ForeignKey(
        EmotionPreset,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="Skip emotion picker and always use this emotion"
    )
    speech_rate_offset = models.IntegerField(
        default=0,
        help_text="Global rate adjustment percent (-50 to +50)"
    )

    # Display preferences
    grid_columns = models.IntegerField(
        default=2,
        help_text="Number of phrase columns on mobile"
    )
    large_text = models.BooleanField(
        default=False,
        help_text="Use larger font sizes for accessibility"
    )

    # AI preferences
    ai_suggestions_enabled = models.BooleanField(
        default=True,
        help_text="Show AI-powered suggestions"
    )
    ai_rephrase_enabled = models.BooleanField(
        default=True,
        help_text="Offer AI-rephrased text"
    )

    def __str__(self):
        return f"Profile: {self.user.username}"