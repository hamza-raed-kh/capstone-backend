from rest_framework import viewsets, permissions
from accounts.permissions import IsEventOrganizer
from .models import (
    TextQuestion, NumericQuestion, MultipleChoiceQuestion,
    Choice, TextAnswer, NumericAnswer, ChoiceAnswer,
)
from .serializers import (
    TextQuestionSerializer, NumericQuestionSerializer,
    MultipleChoiceQuestionSerializer, ChoiceSerializer,
    TextAnswerSerializer, NumericAnswerSerializer, ChoiceAnswerSerializer,
)


class TextQuestionViewSet(viewsets.ModelViewSet):
    queryset = TextQuestion.objects.all()
    serializer_class = TextQuestionSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsEventOrganizer()]


class NumericQuestionViewSet(viewsets.ModelViewSet):
    queryset = NumericQuestion.objects.all()
    serializer_class = NumericQuestionSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsEventOrganizer()]


class MultipleChoiceQuestionViewSet(viewsets.ModelViewSet):
    queryset = MultipleChoiceQuestion.objects.all()
    serializer_class = MultipleChoiceQuestionSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsEventOrganizer()]


class ChoiceViewSet(viewsets.ModelViewSet):
    queryset = Choice.objects.all()
    serializer_class = ChoiceSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsEventOrganizer()]


class TextAnswerViewSet(viewsets.ModelViewSet):
    queryset = TextAnswer.objects.all()
    serializer_class = TextAnswerSerializer

    def get_permissions(self):
        if self.action == "create":
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]


class NumericAnswerViewSet(viewsets.ModelViewSet):
    queryset = NumericAnswer.objects.all()
    serializer_class = NumericAnswerSerializer

    def get_permissions(self):
        if self.action == "create":
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]


class ChoiceAnswerViewSet(viewsets.ModelViewSet):
    queryset = ChoiceAnswer.objects.all()
    serializer_class = ChoiceAnswerSerializer

    def get_permissions(self):
        if self.action == "create":
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]
