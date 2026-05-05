from django.contrib import admin
from .models import Category, Phrase, EmotionPreset, CommunicationLog, IncomingLog, UserProfile


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    # Admin view for managing phase categories
    list_display = ('emoji', 'name', 'slug', 'order', 'is_urgent')
    list_editable = ('order', 'is_urgent')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('order',)


class PhraseInline(admin.TabularInline):
    """
    Inline editor to adjust/edit phrases directly
    from the Category detail page in the admin panel.
    """

    model = Phrase
    extra = 3
    # Show 3 blank rows for new phrases
    fields = ('text', 'emoji', 'order', 'is_custom')
    ordering = ('order',)


@admin.register(Phrase)
class PhraseAdmin(admin.ModelAdmin):
    # Admin view for managing individual phrases
    list_display = ('text', 'category', 'emoji', 'order', 'is_custom')
    list_filter = ('category', 'is_custom')
    list_editable = ('order',)
    search_fields = ('text',)


# Also attach the inline to CategoryAdmin
CategoryAdmin.inlines = [PhraseInline]


@admin.register(EmotionPreset)
class EmotionPresetAdmin(admin.ModelAdmin):
    """
    Admin view for emotion presets.
    Control TTS voice characteristics.
    Edit pitch/rate/volume to fine-tune each emotion.
    """

    list_display = ('emoji', 'name', 'pitch', 'rate',
                    'volume', 'style_tag', 'order')
    list_editable = ('pitch', 'rate', 'volume', 'style_tag', 'order')
    ordering = ('order',)


@admin.register(CommunicationLog)
class CommunicationLogAdmin(admin.ModelAdmin):
    # Read-only log of all communications, used to train AI
    list_display = ('short_final_text', 'source', 'emotion_used', 'created_at')
    list_filter = ('source', 'emotion_used', 'created_at')
    readonly_fields = ('original_text', 'final_text',
                       'emotion_used', 'source', 'created_at')
    ordering = ('-created_at',)

    def short_final_text(self, obj):
        # Truncate long phrases in the list view
        if len(obj.final_text) > 60:
            return obj.final_text[:60] + '...'
        return obj.final_text
    short_final_text.short_description = 'Final text'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    # Admin view for user preferences
    list_display = ('user', 'preferred_voice', 'default_emotion',
                    'ai_suggestions_enabled', 'large_text')
    list_filter = ('ai_suggestions_enabled', 'large_text')


@admin.register(IncomingLog)
class IncomingLogAdmin(admin.ModelAdmin):
    """
    Read-only log of incoming speech that was transcribed and
    optionally simplified for the user.
    """

    list_display = ('short_original', 'level_viewed', 'context', 'created_at')
    list_filter = ('level_viewed', 'context', 'created_at')
    readonly_fields = ('original_text', 'simplified_simple', 'simplified_simpler',
                       'simplified_simplest', 'level_viewed', 'context', 'created_at')
    ordering = ('-created_at',)

    def short_original(self, obj):
        if len(obj.original_text) > 60:
            return obj.original_text[:60] + '...'
        return obj.original_text
    short_original.short_description = 'What They Said'