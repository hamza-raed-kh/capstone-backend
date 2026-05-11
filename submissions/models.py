from django.db import models


class TextQuestion(models.Model):
    event = models.ForeignKey(
        "events.Event", on_delete=models.CASCADE, related_name="text_questions"
    )
    content = models.CharField(max_length=500)
    required = models.BooleanField(default=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("position",)

    def __str__(self):
        return self.content[:50]


class NumericQuestion(models.Model):
    event = models.ForeignKey(
        "events.Event", on_delete=models.CASCADE, related_name="numeric_questions"
    )
    content = models.CharField(max_length=500)
    required = models.BooleanField(default=True)
    position = models.PositiveIntegerField(default=0)
    min = models.IntegerField(null=True, blank=True)
    max = models.IntegerField(null=True, blank=True)
    step = models.IntegerField(null=True, blank=True)

    class Meta:
        ordering = ("position",)

    def __str__(self):
        return self.content[:50]


class MultipleChoiceQuestion(models.Model):
    event = models.ForeignKey(
        "events.Event", on_delete=models.CASCADE, related_name="choice_questions"
    )
    content = models.CharField(max_length=500)
    required = models.BooleanField(default=True)
    position = models.PositiveIntegerField(default=0)
    max_choices = models.PositiveIntegerField(null=True, blank=True)
    min_choices = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        ordering = ("position",)

    def __str__(self):
        return self.content[:50]


class Choice(models.Model):
    question = models.ForeignKey(
        MultipleChoiceQuestion, on_delete=models.CASCADE, related_name="choices"
    )
    content = models.CharField(max_length=500)

    def __str__(self):
        return self.content[:50]


class TextAnswer(models.Model):
    team = models.ForeignKey(
        "teams.Team", on_delete=models.CASCADE, related_name="text_answers"
    )
    question = models.ForeignKey(
        TextQuestion, on_delete=models.CASCADE, related_name="answers"
    )
    answer_text = models.TextField()

    class Meta:
        unique_together = ("question", "team")

    def __str__(self):
        return f"Answer to '{self.question}' by team {self.team}"


class NumericAnswer(models.Model):
    team = models.ForeignKey(
        "teams.Team", on_delete=models.CASCADE, related_name="numeric_answers"
    )
    question = models.ForeignKey(
        NumericQuestion, on_delete=models.CASCADE, related_name="answers"
    )
    answer_num = models.IntegerField()

    class Meta:
        unique_together = ("question", "team")

    def __str__(self):
        return f"Answer to '{self.question}' by team {self.team}"


class ChoiceAnswer(models.Model):
    team = models.ForeignKey(
        "teams.Team", on_delete=models.CASCADE, related_name="choice_answers"
    )
    choice = models.ForeignKey(
        Choice, on_delete=models.CASCADE, related_name="answers"
    )

    class Meta:
        unique_together = ("choice", "team")

    def __str__(self):
        return f"Choice '{self.choice}' by team {self.team}"
