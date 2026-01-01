from typing import Dict, Iterable, List, Tuple
from uuid import UUID

from django.utils import timezone
from rest_framework import serializers

from .models import QuizAnswer, QuizAttempt, QuizQuestion


class QuizQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizQuestion
        fields = [
            "id",
            "order",
            "slug",
            "text",
            "type",
            "choices",
            "is_required",
            "min_value",
            "max_value",
            "allow_not_applicable",
        ]


class QuizAnswerInputSerializer(serializers.Serializer):
    question_id = serializers.UUIDField()
    answer_text = serializers.CharField(required=False, allow_blank=True)
    answer_value = serializers.IntegerField(required=False)
    answer_list = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        allow_empty=True,
    )


class QuizAttemptCreateSerializer(serializers.Serializer):
    gender = serializers.ChoiceField(
        choices=QuizAttempt.Gender.choices,
        required=True,
    )
    migration_background = serializers.ChoiceField(
        choices=QuizAttempt.MigrationBackground.choices,
        required=True,
    )
    age_category = serializers.ChoiceField(
        choices=QuizAttempt.AgeCategory.choices,
        required=True,
    )
    answers = QuizAnswerInputSerializer(many=True)

    def validate(self, attrs):
        answers: List[Dict] = attrs.get("answers", [])
        normalized: List[Tuple[QuizQuestion, Dict]] = []
        seen: set[UUID] = set()

        question_map: Dict[UUID, QuizQuestion] = {
            q.id: q for q in QuizQuestion.objects.all()
        }

        errors: Dict[int, str] = {}
        for idx, answer in enumerate(answers):
            question_id: UUID = answer.get("question_id")
            if question_id in seen:
                errors[idx] = "duplicate question_id"
                continue
            seen.add(question_id)

            question = question_map.get(question_id)
            if not question:
                errors[idx] = "unknown question_id"
                continue

            try:
                normalized_answer = self._validate_answer(question, answer)
                normalized.append((question, normalized_answer))
            except serializers.ValidationError as exc:
                errors[idx] = exc.detail

        missing_required = [
            str(q.id) for q in question_map.values() if q.is_required and q.id not in seen
        ]
        if missing_required:
            errors["missing_required"] = missing_required

        if errors:
            raise serializers.ValidationError(errors)

        self._normalized_answers = normalized
        return attrs

    def _validate_answer(
        self, question: QuizQuestion, data: Dict
    ) -> Dict[str, object]:
        answer_list = data.get("answer_list") or []
        raw_payload = {
            "answer_text": data.get("answer_text", ""),
            "answer_value": data.get("answer_value", None),
            "answer_list": answer_list,
        }

        if question.type == QuizQuestion.QuestionType.OPEN_TEXT:
            if answer_list:
                invalid = [item for item in answer_list if not item or " " in item]
                if invalid:
                    raise serializers.ValidationError(
                        "answer_list contains spaces or empty entries"
                    )
                return {
                    "answer_text": "",
                    "answer_list": answer_list,
                    "answer_value": None,
                    "raw_payload": raw_payload,
                }
            text = (data.get("answer_text") or "").strip()
            if question.is_required and not text:
                raise serializers.ValidationError("answer_text is required")
            return {
                "answer_text": text,
                "answer_list": [],
                "answer_value": None,
                "raw_payload": raw_payload,
            }

        if question.type == QuizQuestion.QuestionType.SINGLE_CHOICE:
            answer_list = data.get("answer_list") or []
            if len(answer_list) != 1:
                raise serializers.ValidationError("exactly one choice is required")
            self._validate_choices(question, answer_list)
            return {
                "answer_text": "",
                "answer_list": answer_list,
                "answer_value": None,
                "raw_payload": raw_payload,
            }

        if question.type == QuizQuestion.QuestionType.MULTI_CHOICE:
            answer_list = data.get("answer_list") or []
            if question.is_required and len(answer_list) == 0:
                raise serializers.ValidationError("at least one choice is required")
            self._validate_choices(question, answer_list)
            return {
                "answer_text": "",
                "answer_list": answer_list,
                "answer_value": None,
                "raw_payload": raw_payload,
            }

        if question.type == QuizQuestion.QuestionType.SCALE:
            value = data.get("answer_value")
            if value is None:
                raise serializers.ValidationError("answer_value is required")
            if value is not None:
                min_val = question.min_value or 0
                max_val = question.max_value or 10
                if value < min_val or value > max_val:
                    raise serializers.ValidationError(
                        f"answer_value must be between {min_val} and {max_val}"
                    )
            return {
                "answer_text": "",
                "answer_list": [],
                "answer_value": value,
                "raw_payload": raw_payload,
            }

        raise serializers.ValidationError("unknown question type")

    def _validate_choices(self, question: QuizQuestion, answer_list: Iterable[str]):
        invalid = [choice for choice in answer_list if choice not in question.choices]
        if invalid:
            raise serializers.ValidationError(f"invalid choice: {', '.join(invalid)}")

    def create(self, validated_data):
        request = self.context.get("request")
        user_agent = ""
        language = "de"
        if request:
            user_agent = (request.META.get("HTTP_USER_AGENT") or "")[:255]
            language = getattr(request, "LANGUAGE_CODE", "de")

        attempt = QuizAttempt.objects.create(
            gender=validated_data.get("gender"),
            migration_background=validated_data.get("migration_background"),
            age_category=validated_data.get("age_category"),
            user_agent=user_agent,
            language=language,
            submitted_at=timezone.now(),
        )

        for question, payload in getattr(self, "_normalized_answers", []):
            QuizAnswer.objects.create(
                attempt=attempt,
                question=question,
                answer_text=payload.get("answer_text", ""),
                answer_value=payload.get("answer_value"),
                answer_list=payload.get("answer_list", []),
                raw_payload=payload.get("raw_payload", {}),
            )

        return attempt


class QuizAttemptResponseSerializer(serializers.Serializer):
    attempt_id = serializers.UUIDField()
