from rest_framework import serializers
from .models import (
    TextQuestion, NumericQuestion, MultipleChoiceQuestion,
    Choice, TextAnswer, NumericAnswer, ChoiceAnswer,
)


class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ("id", "question", "content")
        read_only_fields = ("id",)


class TextQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TextQuestion
        fields = ("id", "event", "content", "required", "position")
        read_only_fields = ("id",)


class NumericQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = NumericQuestion
        fields = ("id", "event", "content", "required", "position", "min", "max", "step")
        read_only_fields = ("id",)


class MultipleChoiceQuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True, read_only=True)

    class Meta:
        model = MultipleChoiceQuestion
        fields = ("id", "event", "content", "required", "position", "max_choices", "min_choices", "choices")
        read_only_fields = ("id",)


class TextAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = TextAnswer
        fields = ("id", "team", "question", "answer_text")
        read_only_fields = ("id",)


class NumericAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = NumericAnswer
        fields = ("id", "team", "question", "answer_num")
        read_only_fields = ("id",)


class ChoiceAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChoiceAnswer
        fields = ("id", "team", "choice")
        read_only_fields = ("id",)
