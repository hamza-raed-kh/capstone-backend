from rest_framework import viewsets, permissions, exceptions
from django_filters.rest_framework import DjangoFilterBackend
from accounts.permissions import IsEventOrganizer
from teams.models import TeamParticipant
from .models import (
    TextQuestion, NumericQuestion, MultipleChoiceQuestion,
    Choice, TextAnswer, NumericAnswer, ChoiceAnswer,
)
from .serializers import (
    TextQuestionSerializer, NumericQuestionSerializer,
    MultipleChoiceQuestionSerializer, ChoiceSerializer,
    TextAnswerSerializer, NumericAnswerSerializer, ChoiceAnswerSerializer,
)


def _check_organizer(event, user):
    if event.organizer != user and not user.is_staff:
        raise exceptions.PermissionDenied(
            "Only the event organizer can manage questions."
        )


def _user_team_ids(user):
    return TeamParticipant.objects.filter(
        user=user, status=TeamParticipant.Status.ACCEPTED,
    ).values_list("team_id", flat=True)


def _check_team_member(team, user):
    if not TeamParticipant.objects.filter(
        team=team, user=user, status=TeamParticipant.Status.ACCEPTED,
    ).exists():
        raise exceptions.PermissionDenied("You are not a member of this team.")


class TextQuestionViewSet(viewsets.ModelViewSet):
    queryset = TextQuestion.objects.all()
    serializer_class = TextQuestionSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["event"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsEventOrganizer()]

    def perform_create(self, serializer):
        _check_organizer(serializer.validated_data["event"], self.request.user)
        serializer.save()


class NumericQuestionViewSet(viewsets.ModelViewSet):
    queryset = NumericQuestion.objects.all()
    serializer_class = NumericQuestionSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["event"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsEventOrganizer()]

    def perform_create(self, serializer):
        _check_organizer(serializer.validated_data["event"], self.request.user)
        serializer.save()


class MultipleChoiceQuestionViewSet(viewsets.ModelViewSet):
    queryset = MultipleChoiceQuestion.objects.all()
    serializer_class = MultipleChoiceQuestionSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["event"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsEventOrganizer()]

    def perform_create(self, serializer):
        _check_organizer(serializer.validated_data["event"], self.request.user)
        serializer.save()


class ChoiceViewSet(viewsets.ModelViewSet):
    queryset = Choice.objects.all()
    serializer_class = ChoiceSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), IsEventOrganizer()]

    def perform_create(self, serializer):
        question = serializer.validated_data["question"]
        _check_organizer(question.event, self.request.user)
        serializer.save()


class TextAnswerViewSet(viewsets.ModelViewSet):
    queryset = TextAnswer.objects.all()
    serializer_class = TextAnswerSerializer

    def get_queryset(self):
        user = self.request.user
        team_ids = _user_team_ids(user)
        qs = TextAnswer.objects.filter(team_id__in=team_ids)
        team = self.request.query_params.get("team")
        if team:
            qs = qs.filter(team_id=team)
        return qs

    def get_permissions(self):
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        team = serializer.validated_data["team"]
        _check_team_member(team, self.request.user)
        serializer.save()

    def perform_update(self, serializer):
        answer = self.get_object()
        _check_team_member(answer.team, self.request.user)
        serializer.save()

    def perform_destroy(self, instance):
        _check_team_member(instance.team, self.request.user)
        instance.delete()


class NumericAnswerViewSet(viewsets.ModelViewSet):
    queryset = NumericAnswer.objects.all()
    serializer_class = NumericAnswerSerializer

    def get_queryset(self):
        user = self.request.user
        team_ids = _user_team_ids(user)
        qs = NumericAnswer.objects.filter(team_id__in=team_ids)
        team = self.request.query_params.get("team")
        if team:
            qs = qs.filter(team_id=team)
        return qs

    def get_permissions(self):
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        team = serializer.validated_data["team"]
        _check_team_member(team, self.request.user)
        serializer.save()

    def perform_update(self, serializer):
        answer = self.get_object()
        _check_team_member(answer.team, self.request.user)
        serializer.save()

    def perform_destroy(self, instance):
        _check_team_member(instance.team, self.request.user)
        instance.delete()


class ChoiceAnswerViewSet(viewsets.ModelViewSet):
    queryset = ChoiceAnswer.objects.all()
    serializer_class = ChoiceAnswerSerializer

    def get_queryset(self):
        user = self.request.user
        team_ids = _user_team_ids(user)
        qs = ChoiceAnswer.objects.filter(team_id__in=team_ids)
        team = self.request.query_params.get("team")
        if team:
            qs = qs.filter(team_id=team)
        return qs

    def get_permissions(self):
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        team = serializer.validated_data["team"]
        _check_team_member(team, self.request.user)
        serializer.save()

    def perform_update(self, serializer):
        answer = self.get_object()
        _check_team_member(answer.team, self.request.user)
        serializer.save()

    def perform_destroy(self, instance):
        _check_team_member(instance.team, self.request.user)
        instance.delete()
