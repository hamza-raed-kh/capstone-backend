from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    TextQuestionViewSet, NumericQuestionViewSet,
    MultipleChoiceQuestionViewSet, ChoiceViewSet,
    TextAnswerViewSet, NumericAnswerViewSet, ChoiceAnswerViewSet,
)

router = DefaultRouter()
router.register("text-questions", TextQuestionViewSet)
router.register("numeric-questions", NumericQuestionViewSet)
router.register("choice-questions", MultipleChoiceQuestionViewSet)
router.register("choices", ChoiceViewSet)
router.register("text-answers", TextAnswerViewSet)
router.register("numeric-answers", NumericAnswerViewSet)
router.register("choice-answers", ChoiceAnswerViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
