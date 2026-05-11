from django.contrib import admin
from .models import Team, TeamParticipant

admin.site.register(Team)
admin.site.register(TeamParticipant)
