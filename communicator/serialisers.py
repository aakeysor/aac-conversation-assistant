from rest_framework import serializers
from .models import Category, Phrase, EmotionPreset, CommunicationLog


class PhraseSerialiser(serializers.ModelSerializer):
    """
    Serialises a single tappable phrase.
    Used both standalone and nested inside CategoryDetailSerialiser.
    """

    class Meta:
        model = Phrase
        fields = ['id', 'text', 'emoji', 'order', 'is_custom']


class CategoryListSerialiser(serializers.ModelSerializer):
    """
    Lightweight serialiser for the category grid on the home screen.
    Includes phrase_count so the UI can show "12 phrases" on each card.
    """

    phrase_count = serializers.IntegerField(
        source='phrases.count',
        read_only=True
    )

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'emoji', 'order',
        'is_urgent', 'phrase_count']


class CategoryDetailSerialiser(serializers.ModelSerializer):
    """
    Full serialiser for as single category page.
    Nests all phrases belonging to this category.
    """

    phrases = PhraseSerialiser(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'emoji', 'order', 'is_urgent', 'phrases']


class EmotionPresetSerialiser(serializers.ModelSerializer):
    """
    Serialises emotion options for the TTS emotion picker modal.
    The frontend uses these to render the emotion buttons and
    sends the selected emotion ID back to the TTS endpoint.
    """

    class Meta:
        model = EmotionPreset
        fields = ['id', 'name', 'emoji', 'pitch', 'rate', 'volume',
                  'style_tag', 'order']


class CommunicateRequestSerialiser(serializers.Serializer):
    """
    Validates incoming data when the user communicates a phrase.
    Thi is a plain serialiser because custom processing must be done
    before saving to CommunicationLog.
    """

    original_text = serializers.CharField(
        max_length=500,
        help_text="The raw text the user entered (tap, type, or speech)"
    )
    final_text = serializers.CharField(
        max_length=500,
        help_text="The text that was spoken aloud"
    )
    emotion_id = serializers.IntegerField(
        required=False,
        allow_null=True,
        help_text="ID of the EmotionPreset used for TTS"
    )
    source = serializers.ChoiceField(
        choices=['tap', 'keyboard', 'suggestion'],
        default='tap',
        help_text="How the user built the text"
    )



class RephraseRequestSerialiser(serializers.Serializer):
    """
    Validates requests to the incoming comprehension aid.
    Another person spoke to the user → STT transcription →
    simplification (if user presses button)

    Accepts the transcribed speech and a simplification level.
    Returns the original plus simplified versions.
    """

    text = serializers.CharField(
        max_length=2000,
        help_text="The transcribed speech from the other person"
    )
    level = serializers.ChoiceField(
        choices=['simple', 'simpler', 'simplest'],
        default='simple',
        help_text=(
            "'simple' – clearer wording, shorter sentences"
            "'simpler' – very basic vocabulary, 5-8 word sentences"
            "'simplest' – minimal words with emoji support"
        )
    )
    context = serializers.CharField(
        max_length=1000,
        required=False,
        allow_blank=True,
        default='',
        help_text="Optional context about current situation to help AI rephrase"
    )



class TTSRequestSerialiser(serializers.Serializer):
    """
    Validates requests to the TTS audio generation endpoint.
    """

    text = serializers.CharField(
        max_length=500,
        help_text="The text to convert to speech"
    )
    emotion_id = serializers.IntegerField(
        required=False,
        allow_null=True,
        help_text="ID of the EmotionPreset used for TTS"
    )