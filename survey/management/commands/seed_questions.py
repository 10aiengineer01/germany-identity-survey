from django.core.management.base import BaseCommand

from survey.models import QuizQuestion


QUESTIONS = [
    {
        "order": 1,
        "slug": "word-cloud-germany",
        "text": "Was fällt dir spontan ein, wenn du an \"Deutschland\" denkst? (Stereotype, Geschichtsfakten, ...)",
        "type": QuizQuestion.QuestionType.OPEN_TEXT,
        "choices": [],
        "is_required": True,
        "min_value": None,
        "max_value": None,
        "allow_not_applicable": False,
    },
    {
        "order": 2,
        "slug": "openly-from-germany",
        "text": "Zeigst du im Ausland offen, dass du aus Deutschland kommst?",
        "type": QuizQuestion.QuestionType.SINGLE_CHOICE,
        "choices": [
            "Ja, schon",
            "In bestimmten Situationen: ja (wenn man direkt gefragt wird z. B.)",
            "Eher nicht",
            "Eher nicht (weil ich mich nicht mit der Aussage verbinde)",
        ],
        "is_required": True,
        "min_value": None,
        "max_value": None,
        "allow_not_applicable": False,
    },
    {
        "order": 3,
        "slug": "pride-germany-scale",
        "text": "Wie wohl fühlst du dich bei der Aussage: \"Ich bin stolz deutsch zu sein / aus Deutschland zu kommen.\" (1-10)",
        "type": QuizQuestion.QuestionType.SCALE,
        "choices": [],
        "is_required": True,
        "min_value": 1,
        "max_value": 10,
        "allow_not_applicable": False,
    },
    {
        "order": 4,
        "slug": "pride-what",
        "text": "Auf was kann man in Deutschland stolz sein? (Mehrfachauswahl)",
        "type": QuizQuestion.QuestionType.MULTI_CHOICE,
        "choices": [
            "Geschichte",
            "Demokratie (GG)",
            "sportliche Erfolge",
            "Wirtschaft",
            "Technik",
            "Natur",
            "Kultur",
            "Nichts davon",
        ],
        "is_required": True,
        "min_value": None,
        "max_value": None,
        "allow_not_applicable": False,
    },
    {
        "order": 5,
        "slug": "pride-allowed",
        "text": "Darf man in Deutschland stolz auf das Land sein? (allgemein)",
        "type": QuizQuestion.QuestionType.SINGLE_CHOICE,
        "choices": [
            "Ja",
            "Nein",
            "Unsicher",
        ],
        "is_required": True,
        "min_value": None,
        "max_value": None,
        "allow_not_applicable": False,
    },
    {
        "order": 6,
        "slug": "identity-drivers",
        "text": "Was prägt deiner Meinung nach die deutsche Identität am meisten? (Mehrfachauswahl)",
        "type": QuizQuestion.QuestionType.MULTI_CHOICE,
        "choices": [
            "Zweiter Weltkrieg & Holocaust",
            "Wiedervereinigung (Demokratie)",
            "Fußball WM 2006 \"Sommermärchen\"",
            "Wirtschaftswunder",
            "Flüchtlingsaufnahme 2015",
        ],
        "is_required": True,
        "min_value": None,
        "max_value": None,
        "allow_not_applicable": False,
    },
    {
        "order": 7,
        "slug": "national-pride-comparison",
        "text": "Wie unterscheidet sich Deutschland im Thema Nationalstolz zu anderen Ländern?",
        "type": QuizQuestion.QuestionType.SINGLE_CHOICE,
        "choices": [
            "Sehr stark/kritisch",
            "In etwa gleich",
            "Weniger kritisch",
        ],
        "is_required": True,
        "min_value": None,
        "max_value": None,
        "allow_not_applicable": False,
    },
    {
        "order": 8,
        "slug": "national-identity-importance",
        "text": "Wie wichtig ist es für dich persönlich, eine nationale Identität zu haben? (1-10)",
        "type": QuizQuestion.QuestionType.SCALE,
        "choices": [],
        "is_required": True,
        "min_value": 1,
        "max_value": 10,
        "allow_not_applicable": False,
    },
    {
        "order": 9,
        "slug": "meaning-of-home",
        "text": "Was bedeutet für dich Heimat? (Mehrfachauswahl)",
        "type": QuizQuestion.QuestionType.MULTI_CHOICE,
        "choices": [
            "Familie & Freunde",
            "Sprache",
            "Kultur/Tradition",
            "Landschaft/Natur",
            "Werte & Zusammenhalt",
        ],
        "is_required": True,
        "min_value": None,
        "max_value": None,
        "allow_not_applicable": False,
    },
    {
        "order": 10,
        "slug": "self-love-respect",
        "text": "\"Nur wenn wir uns selbst lieben, können wir auch anderen Kulturen mit Wertschätzung begegnen!\" Wie denkst du darüber?",
        "type": QuizQuestion.QuestionType.SINGLE_CHOICE,
        "choices": [
            "Ich stimme der Aussage zu",
            "Ich stimme der Aussage eher zu",
            "Ich stimme der Aussage eher nicht zu",
            "Ich stimme der Aussage nicht zu",
        ],
        "is_required": True,
        "min_value": None,
        "max_value": None,
        "allow_not_applicable": False,
    },
]


class Command(BaseCommand):
    help = "Create or update the question catalog."

    def handle(self, *args, **options):
        created_or_updated = 0
        for question in QUESTIONS:
            _, created = QuizQuestion.objects.update_or_create(
                slug=question["slug"],
                defaults=question,
            )
            created_or_updated += 1
        self.stdout.write(
            self.style.SUCCESS(f"{created_or_updated} questions created/updated.")
        )
