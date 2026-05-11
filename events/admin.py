from django.contrib import admin
from .models import EventType, Event, EventTopic, EventEditRequest, EventInvitation, FAQQuestion

admin.site.register(EventType)
admin.site.register(Event)
admin.site.register(EventTopic)
admin.site.register(EventEditRequest)
admin.site.register(EventInvitation)
admin.site.register(FAQQuestion)
