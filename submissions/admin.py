from django.contrib import admin
from .models import (
    TextQuestion, NumericQuestion, MultipleChoiceQuestion,
    Choice, TextAnswer, NumericAnswer, ChoiceAnswer,
)

admin.site.register(TextQuestion)
admin.site.register(NumericQuestion)
admin.site.register(MultipleChoiceQuestion)
admin.site.register(Choice)
admin.site.register(TextAnswer)
admin.site.register(NumericAnswer)
admin.site.register(ChoiceAnswer)
