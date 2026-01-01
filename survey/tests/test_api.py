from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from survey.models import QuizAttempt, QuizQuestion


class QuizApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.q1 = QuizQuestion.objects.create(
            order=1,
            slug="freetext",
            text="Free text question",
            type=QuizQuestion.QuestionType.OPEN_TEXT,
            choices=[],
            is_required=True,
        )
        self.q2 = QuizQuestion.objects.create(
            order=2,
            slug="single",
            text="Single choice question",
            type=QuizQuestion.QuestionType.SINGLE_CHOICE,
            choices=["A", "B"],
            is_required=True,
        )

    def test_question_list_returns_sorted_questions(self):
        response = self.client.get(reverse("api-questions"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0]["slug"], "freetext")
        self.assertEqual(data[1]["slug"], "single")

    def test_create_attempt_persists_answers(self):
        payload = {
            "gender": "female",
            "migration_background": "with",
            "age_category": "26-35",
            "answers": [
                {"question_id": str(self.q1.id), "answer_text": "Hello world"},
                {"question_id": str(self.q2.id), "answer_list": ["A"]},
            ],
        }
        response = self.client.post(
            reverse("api-attempts"), data=payload, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(QuizAttempt.objects.count(), 1)
        attempt = QuizAttempt.objects.first()
        self.assertEqual(attempt.answers.count(), 2)
        self.assertEqual(attempt.answers.get(question=self.q1).answer_text, "Hello world")
        self.assertEqual(
            attempt.answers.get(question=self.q2).answer_list,
            ["A"],
        )

    def test_open_text_with_word_list(self):
        payload = {
            "gender": "male",
            "migration_background": "without",
            "age_category": "36-45",
            "answers": [
                {"question_id": str(self.q1.id), "answer_list": ["Test", "Term"]},
                {"question_id": str(self.q2.id), "answer_list": ["B"]},
            ],
        }
        response = self.client.post(
            reverse("api-attempts"), data=payload, format="json"
        )
        self.assertEqual(response.status_code, 201)
        attempt = QuizAttempt.objects.first()
        self.assertEqual(
            attempt.answers.get(question=self.q1).answer_list,
            ["Test", "Term"],
        )

    def test_missing_required_fails_validation(self):
        payload = {
            "gender": "female",
            "migration_background": "with",
            "age_category": "17-25",
            "answers": [
                {"question_id": str(self.q1.id), "answer_text": "Hello world"},
            ]
        }
        response = self.client.post(
            reverse("api-attempts"), data=payload, format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("missing_required", response.json())

    def test_missing_age_category_is_rejected(self):
        payload = {
            "gender": "female",
            "migration_background": "with",
            "answers": [
                {"question_id": str(self.q1.id), "answer_text": "Hello world"},
                {"question_id": str(self.q2.id), "answer_list": ["A"]},
            ],
        }
        response = self.client.post(
            reverse("api-attempts"), data=payload, format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("age_category", response.json())
