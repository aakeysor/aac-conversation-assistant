"""
Management command to populate the database with the default
categories, phrases, and emotion presets for TTS.
Run with:

    python3 manage.py seed_phrases

Safe to run multiple times.
Uses get_or_create to avoid duplicates.
"""

from django.core.management.base import BaseCommand
from communicator.models import Category, Phrase, EmotionPreset


class Command(BaseCommand):
    help = 'Seed the database with default categories, phrases, and emotion presets'

    def handle(self, *args, **options):
        self.stdout.write('Seeding categories...')
        self._seed_categories()

        self.stdout.write('Seeding phrases...')
        self._seed_phrases()

        self.stdout.write('Seeding emotion presets...')
        self._seed_emotions()

        self.stdout.write(self.style.SUCCESS(
            'Done! Database seeded successfully.'
        ))

    def _seed_categories(self):
        """
        Create the 8 default categories.
        Order matches the left-to-right layout.
        """

        categories = [
            {'name': 'Keyboard', 'slug': 'keyboard', 'emoji': '⌨️', 'order': 0},
            {'name': 'Greetings', 'slug': 'greetings', 'emoji': '👋', 'order': 1},
            {'name': 'Basic', 'slug': 'basic', 'emoji': '💬', 'order': 2},
            {'name': 'Feelings', 'slug': 'feelings', 'emoji': '😊', 'order': 3},
            {'name': 'Needs', 'slug': 'needs', 'emoji': '🙏', 'order': 4},
            {'name': 'Questions', 'slug': 'questions', 'emoji': '❓', 'order': 5},
            {'name': 'Social', 'slug': 'social', 'emoji': '👥', 'order': 6},
            {'name': 'Urgent', 'slug': 'urgent', 'emoji': '🚨', 'order': 7,
             'is_urgent': True},
        ]
        for cat_data in categories:
            is_urgent = cat_data.pop('is_urgent', False)
            obj, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={**cat_data, 'is_urgent': is_urgent},
            )
            status = 'created' if created else 'exists'
            self.stdout.write(f"  {obj} – {status}")

    def _seed_phrases(self):
        """
        Populate each category with starter phrases.
        """
        phrase_data = {
            'greetings': [
                ('Hello', '👋'),
                ('Hi there', '🙂'),
                ('Good morning', '🌅'),
                ('Good afternoon', '☀️'),
                ('Good evening', '🌙'),
                ('How are you?', '😊'),
                ('Nice to meet you', '🤝'),
                ('See you later', '👋'),
                ('Goodbye', '💛'),
                ("What's up?", '🤙'),
            ],
            'basic': [
                ('Yes', '✅'),
                ('No', '❌'),
                ('Please', '🙏'),
                ('Thank you', '💛'),
                ('You\'re welcome', '😊'),
                ('Sorry', '😔'),
                ('Excuse me', '🙋'),
                ('I don\'t know', '🤷'),
                ('Maybe', '🤔'),
                ('OK', '👍'),
            ],
            'feelings': [
                ('I\'m happy', '😊'),
                ('I\'m sad', '😢'),
                ('I\'m tired', '😴'),
                ('I\'m angry', '😠'),
                ('I\'m scared', '😨'),
                ('I\'m excited', '🎉'),
                ('I\'m confused', '😕'),
                ('I\'m good', '👍'),
                ('I\'m not feeling well', '🤒'),
                ('I\'m bored', '😑'),
            ],
            'needs': [
                ('I need help', '🆘'),
                ('I\'m hungry', '🍽️'),
                ('I\'m thirsty', '💧'),
                ('I need the bathroom', '🚻'),
                ('I need rest', '😴'),
                ('I need medicine', '💊'),
                ('I\'m in pain', '😣'),
                ('I need a break', '✋'),
                ('Can you repeat that?', '🔄'),
                ('Speak slower, please', '🐢'),
            ],
            'questions': [
                ('What is that?', '👆'),
                ('Where are we going?', '📍'),
                ('When?', '🕐'),
                ('Why?', '❓'),
                ('Who is that?', '👤'),
                ('How much?', '💰'),
                ('Can I have that?', '🙋'),
                ('What time is it?', '⏰'),
                ('Where is the bathroom?', '🚻'),
                ('What\'s for dinner?', '🍽️'),
            ],
            'social': [
                ('I love you', '❤️'),
                ('I miss you', '💕'),
                ('Let\'s play', '🎮'),
                ('That\'s funny', '😂'),
                ('Great job', '⭐'),
                ('I agree', '👍'),
                ('I disagree', '👎'),
                ('Tell me more', '👂'),
                ('Let\'s go', '🚶'),
                ('Wait for me', '✋'),
            ],
            'urgent': [
                ('I need help NOW', '🆘'),
                ('Call 911', '📞'),
                ('I\'m in danger', '⚠️'),
                ('I can\'t breathe', '😰'),
                ('I\'m lost', '📍'),
                ('Emergency', '🚨'),
                ('Stop', '🛑'),
                ('It hurts', '😣'),
            ],
        }

        for cat_slug, phrases in phrase_data.items():
            try:
                category = Category.objects.get(slug=cat_slug)
            except Category.DoesNotExist:
                self.stdout.write(self.style.WARNING(
                    f"  Category '{cat_slug}' not found. Skipping."
                ))
                continue

            for idx, (text, emoji) in enumerate(phrases):
                obj, created = Phrase.objects.get_or_create(
                    text=text,
                    category=category,
                    defaults={'emoji':emoji, 'order': idx}
                )
                if created:
                    self.stdout.write(f"    + {obj}")


    def _seed_emotions(self):
        """
        Create the emotion presets for the TTS emotion picker.
        Each preset defines SSML prosody parameters that shape the
        neural voice's pitch, speed, and volume.

        These values are specifically for en-US-JennyNeural, but will
        work with most edge-tts neural voices.
        """

        emotions = [
            {
                'name': 'Neutral',
                'emoji': '😐',
                'pitch': '+0%',
                'rate': '+0%',
                'volume': '+0dB',
                'style_tag': '',
                'order': 0,
            },
            {
                'name': 'Happy',
                'emoji': '😊',
                'pitch': '+12%',
                'rate': '+10%',
                'volume': '+3dB',
                'style_tag': 'cheerful',
                'order': 1,
            },
            {
                'name': 'Sad',
                'emoji': '😢',
                'pitch': '-8%',
                'rate': '-15%',
                'volume': '-4dB',
                'style_tag': 'sad',
                'order': 2,
            },
            {
                'name': 'Angry',
                'emoji': '😠',
                'pitch': '+5%',
                'rate': '+8%',
                'volume': '+6dB',
                'style_tag': 'angry',
                'order': 3,
            },
            {
                'name': 'Calm',
                'emoji': '😌',
                'pitch': '-3%',
                'rate': '-12%',
                'volume': '-2dB',
                'style_tag': 'calm',
                'order': 4,
            },
            {
                'name': 'Excited',
                'emoji': '🎉',
                'pitch': '+18%',
                'rate': '+20%',
                'volume': '+5dB',
                'style_tag': 'cheerful',
                'order': 5,
            },
            {
                'name': 'Urgent',
                'emoji': '🚨',
                'pitch': '+8%',
                'rate': '+25%',
                'volume': '+8dB',
                'style_tag': '',
                'order': 6,
            },
        ]

        for emotion_data in emotions:
            obj, created = EmotionPreset.objects.get_or_create(
                name=emotion_data['name'],
                defaults=emotion_data
            )
            status = 'created' if created else 'exists'
            self.stdout.write(f"    {obj} – {status}")
