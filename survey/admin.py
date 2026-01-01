from django.contrib import admin

from .models import QuizAnswer, QuizAttempt, QuizQuestion


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ("order", "slug", "type", "is_required")
    ordering = ("order",)
    search_fields = ("slug", "text")


class QuizAnswerInline(admin.TabularInline):
    model = QuizAnswer
    extra = 0
    readonly_fields = ("question", "answer_text", "answer_value", "answer_list")


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at", "gender", "migration_background")
    ordering = ("-created_at",)
    inlines = [QuizAnswerInline]


@admin.register(QuizAnswer)
class QuizAnswerAdmin(admin.ModelAdmin):
    list_display = ("attempt", "question")
    ordering = ("-id",)
