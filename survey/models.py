import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _


class QuizQuestion(models.Model):
    class QuestionType(models.TextChoices):
        OPEN_TEXT = "open_text", _("Open text")
        SINGLE_CHOICE = "single_choice", _("Single choice")
        MULTI_CHOICE = "multi_choice", _("Multiple choice")
        SCALE = "scale", _("Scale")

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.PositiveSmallIntegerField(unique=True)
    slug = models.SlugField(unique=True)
    text = models.TextField()
    type = models.CharField(max_length=20, choices=QuestionType.choices)
    choices = models.JSONField(default=list, blank=True)
    is_required = models.BooleanField(default=True)
    min_value = models.IntegerField(null=True, blank=True)
    max_value = models.IntegerField(null=True, blank=True)
    allow_not_applicable = models.BooleanField(default=False)

    class Meta:
        ordering = ["order"]

    def __str__(self) -> str:  # pragma: no cover - debug helper
        return f"{self.order}: {self.text[:40]}"


class QuizAttempt(models.Model):
    class Gender(models.TextChoices):
        FEMALE = "female", _("weiblich")
        MALE = "male", _("maennlich")
        DIVERSE = "diverse", _("divers/andere")

    class MigrationBackground(models.TextChoices):
        WITH = "with", _("mit_migrationshintergrund_bis_2_gen")
        WITHOUT = "without", _("ohne_migrationshintergrund")

    class AgeCategory(models.TextChoices):
        AGE_0_16 = "0-16", _("0-16")
        AGE_17_25 = "17-25", _("17-25")
        AGE_26_35 = "26-35", _("26-35")
        AGE_36_45 = "36-45", _("36-45")
        AGE_46_55 = "46-55", _("46-55")
        AGE_56_70 = "56-70", _("56-70")
        AGE_71_80 = "71-80", _("71-80")
        AGE_80_PLUS = "80+", _("80+")

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    gender = models.CharField(
        max_length=12,
        choices=Gender.choices,
    )
    migration_background = models.CharField(
        max_length=12,
        choices=MigrationBackground.choices,
    )
    age_category = models.CharField(
        max_length=8,
        choices=AgeCategory.choices,
    )
    user_agent = models.CharField(max_length=255, blank=True)
    language = models.CharField(max_length=8, default="de")

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:  # pragma: no cover - debug helper
        return f"Attempt {self.id}"


class QuizAnswer(models.Model):
    attempt = models.ForeignKey(
        QuizAttempt, related_name="answers", on_delete=models.CASCADE
    )
    question = models.ForeignKey(
        QuizQuestion, related_name="answers", on_delete=models.PROTECT
    )
    answer_text = models.TextField(blank=True)
    answer_value = models.IntegerField(null=True, blank=True)
    answer_list = models.JSONField(default=list, blank=True)
    raw_payload = models.JSONField(default=dict, blank=True)

    class Meta:
        unique_together = ("attempt", "question")
        indexes = [
            models.Index(fields=["attempt"]),
            models.Index(fields=["question"]),
        ]

    def __str__(self) -> str:  # pragma: no cover - debug helper
        return f"Answer to {self.question_id}"
