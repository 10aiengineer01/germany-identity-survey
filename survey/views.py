import json
import math
from collections import Counter
from typing import Dict, List

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count
from django.http import HttpResponseForbidden
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import TemplateView
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import QuizAnswer, QuizAttempt, QuizQuestion
from .serializers import (
    QuizAttemptCreateSerializer,
    QuizAttemptResponseSerializer,
    QuizQuestionSerializer,
)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class IndexView(TemplateView):
    template_name = "survey/index.html"


class QuestionListAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        questions = QuizQuestion.objects.all()
        serializer = QuizQuestionSerializer(questions, many=True)
        return Response(serializer.data)


class AttemptCreateAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = QuizAttemptCreateSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        attempt = serializer.save()
        response_serializer = QuizAttemptResponseSerializer(
            {"attempt_id": attempt.id}
        )
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = "/accounts/login/"
    redirect_field_name = "next"

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            return HttpResponseForbidden("Only admins may access the dashboard.")
        return super().handle_no_permission()

    def test_func(self):
        user = self.request.user
        return user.is_active and (user.is_staff or user.is_superuser)


class AdminDashboardView(StaffRequiredMixin, TemplateView):
    template_name = "survey/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        charts = self._collect_question_charts()
        word_cloud_items, word_responses = self._collect_word_cloud_with_responses()
        ctx["demographics"] = self._collect_demographics()
        ctx["charts"] = charts
        chart_payload = self._build_chart_payload(charts)
        if word_responses is not None:
            chart_payload["word-cloud"] = {
                "type": "word",
                "title": "Word cloud",
                "responses": word_responses,
            }
        ctx["chart_data_json"] = json.dumps(chart_payload, ensure_ascii=False)
        ctx["word_cloud"] = word_cloud_items
        ctx["totals"] = {
            "attempts": QuizAttempt.objects.count(),
            "answers": QuizAnswer.objects.count(),
        }
        return ctx

    def post(self, request, *args, **kwargs):
        action = request.POST.get("action")
        message = ""
        if action == "delete_all":
            QuizAttempt.objects.all().delete()
            message = "All records deleted."
        ctx = self.get_context_data()
        ctx["message"] = message
        return self.render_to_response(ctx)

    def _collect_demographics(self) -> Dict[str, Dict[str, int]]:
        return {
            "gender": dict(
                QuizAttempt.objects.values_list("gender")
                .annotate(c=Count("gender"))
                .order_by()
            ),
            "migration": dict(
                QuizAttempt.objects.values_list("migration_background")
                .annotate(c=Count("migration_background"))
                .order_by()
            ),
            "age": dict(
                QuizAttempt.objects.values_list("age_category")
                .annotate(c=Count("age_category"))
                .order_by()
            ),
        }

    def _collect_question_charts(self) -> List[Dict]:
        charts = []
        questions = QuizQuestion.objects.all()
        for q in questions:
            if q.type in (
                QuizQuestion.QuestionType.SINGLE_CHOICE,
                QuizQuestion.QuestionType.MULTI_CHOICE,
            ):
                counter = Counter()
                for ans in q.answers.all().values_list("answer_list", flat=True):
                    if not ans:
                        continue
                    counter.update(ans if isinstance(ans, list) else [ans])
                total_raw = sum(counter.values())
                denom = total_raw or 1  # avoid division by zero in percent calc
                data = []
                for choice in q.choices:
                    count = counter.get(choice, 0)
                    percent = round((count / denom) * 100, 1)
                    data.append(
                        {
                            "label": choice,
                            "count": count,
                            "percent": percent,
                            "percent_value": f"{percent:.1f}".replace(",", "."),
                        }
                    )
                max_count_raw = max([item["count"] for item in data], default=0)
                max_count = max_count_raw or 1
                tick_step = max(1, math.ceil(max_count / 4))
                y_ticks = [tick_step * i for i in range(5)]
                if y_ticks[-1] < max_count_raw:
                    y_ticks[-1] = max_count_raw
                for item in data:
                    item["bar_height"] = round((item["count"] / max_count) * 100, 2)
                charts.append(
                        {
                            "question": q,
                            "type": "choice",
                            "data": data,
                            "max_count": max_count,
                            "y_ticks": y_ticks,
                            "total": total_raw if total_raw > 0 else 0,
                        }
                    )
            elif q.type == QuizQuestion.QuestionType.SCALE:
                distribution = Counter()
                values = []
                for val in q.answers.all().values_list("answer_value", flat=True):
                    if val is None:
                        continue
                    distribution.update([val])
                    values.append(val)
                total_raw = sum(distribution.values())
                denom = total_raw or 1
                dist_list = []
                for k, v in sorted(distribution.items()):
                    percent = round((v / denom) * 100, 1)
                    dist_list.append(
                        {
                            "label": str(k),
                            "count": v,
                            "percent": percent,
                            "percent_value": f"{percent:.1f}".replace(",", "."),
                        }
                    )
                avg = round(sum(values) / len(values), 2) if values else None
                charts.append(
                    {
                        "question": q,
                        "type": "scale",
                        "data": dist_list,
                        "avg": avg,
                        "total": total_raw if total_raw > 0 else 0,
                    }
                )
        return charts

    def _collect_word_cloud_with_responses(self):
        try:
            word_question = QuizQuestion.objects.get(slug="word-cloud-germany")
        except QuizQuestion.DoesNotExist:
            return [], None
        counter = Counter()
        responses: List[Dict] = []
        for ans in word_question.answers.select_related("attempt").all():
            words = ans.answer_list or []
            if not words:
                continue
            dem = {
                "gender": ans.attempt.gender,
                "migration": ans.attempt.migration_background,
                "age": ans.attempt.age_category,
            }
            for w in words:
                counter.update([w])
                responses.append({"label": w, "dem": dem})
        if not counter:
            return [], responses
        max_count = max(counter.values())
        word_items = []
        for word, count in counter.most_common(50):
            size = 14 + int((count / max_count) * 26)
            word_items.append({"word": word, "count": count, "size": size})
        return word_items, responses

    def _build_chart_payload(self, charts: List[Dict]) -> Dict:
        payload = {}
        for item in charts:
            question = item["question"]
            qid = str(question.id)
            responses = self._build_responses_for_question(question)
            payload[qid] = {
                "type": item["type"],
                "title": f"{question.order}. {question.text}",
                "labels": [d["label"] for d in item["data"]],
                "counts": [d["count"] for d in item["data"]],
                "percents": [d["percent_value"] for d in item["data"]],
                "total": item.get("total", 0) or 0,
                "responses": responses,
            }
            if "avg" in item:
                payload[qid]["avg"] = item["avg"] if item["avg"] is not None else None
        return payload

    def _build_responses_for_question(self, question: QuizQuestion) -> List[Dict]:
        """Serialize individual answers with demographics for client-side filtering."""
        responses: List[Dict] = []
        answers = question.answers.select_related("attempt").all()
        for ans in answers:
            attempt = ans.attempt
            dem = {
                "gender": attempt.gender,
                "migration": attempt.migration_background,
                "age": attempt.age_category,
            }
            if question.type in (
                QuizQuestion.QuestionType.SINGLE_CHOICE,
                QuizQuestion.QuestionType.MULTI_CHOICE,
            ):
                for val in ans.answer_list or []:
                    responses.append({"label": val, "dem": dem})
            elif question.type == QuizQuestion.QuestionType.SCALE:
                if ans.answer_value is None:
                    continue
                responses.append({"label": str(ans.answer_value), "value": ans.answer_value, "dem": dem})
        return responses
