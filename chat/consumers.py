import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError
from .models import Channel, Message
from teams.models import TeamParticipant
from events.models import Event

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.channel_id = self.scope["url_route"]["kwargs"]["channel_id"]
        self.room_group_name = f"chat_{self.channel_id}"

        user = await self.authenticate()
        if user is None:
            await self.close(code=4004)
            return

        self.scope["user"] = user

        can_access = await self.check_access(user)
        if not can_access:
            await self.close(code=4003)
            return

        await self.channel_layer.group_add(
            self.room_group_name, self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name, self.channel_name
        )

    async def receive(self, text_data):
        user = self.scope["user"]
        data = json.loads(text_data)
        content = data.get("content", "").strip()

        if not content:
            return

        can_send = await self.check_send_permission(user)
        if not can_send:
            await self.send(text_data=json.dumps({
                "type": "error",
                "error": "Only organizers and team leaders can post in announcement channels",
            }))
            return

        message = await self.save_message(user, content)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "id": message.id,
                "user": {
                    "id": user.id,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                },
                "content": message.content,
                "created_at": message.created_at.isoformat(),
            },
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            "type": "message",
            "id": event["id"],
            "user": event["user"],
            "content": event["content"],
            "created_at": event["created_at"],
        }))

    async def authenticate(self):
        token_str = None
        query_string = self.scope.get("query_string", b"").decode()
        for param in query_string.split("&"):
            if param.startswith("token="):
                token_str = param[6:]
                break

        if not token_str:
            return None

        try:
            token = AccessToken(token_str)
            user = await database_sync_to_async(User.objects.get)(id=token["user_id"])
            return user
        except (TokenError, User.DoesNotExist):
            return None

    async def check_access(self, user):
        try:
            channel = await database_sync_to_async(Channel.objects.select_related(
                "event", "team"
            ).get)(id=self.channel_id)
        except Channel.DoesNotExist:
            return False

        if channel.team is not None:
            return await database_sync_to_async(
                TeamParticipant.objects.filter(
                    team=channel.team, user=user, status=TeamParticipant.Status.ACCEPTED
                ).exists
            )()

        if channel.access == Channel.Access.PARTICIPANTS:
            return await database_sync_to_async(
                TeamParticipant.objects.filter(
                    team__event=channel.event, user=user,
                    status=TeamParticipant.Status.ACCEPTED,
                ).exists
            )()

        return True

    async def check_send_permission(self, user):
        try:
            channel = await database_sync_to_async(Channel.objects.get)(
                id=self.channel_id
            )
        except Channel.DoesNotExist:
            return False

        if channel.type != Channel.Type.ANNOUNCEMENT:
            return True

        event = await database_sync_to_async(Event.objects.get)(id=channel.event_id)
        if event.organizer_id == user.id:
            return True

        return await database_sync_to_async(
            TeamParticipant.objects.filter(
                team__event=channel.event,
                user=user,
                leader=True,
                status=TeamParticipant.Status.ACCEPTED,
            ).exists
        )()

    @database_sync_to_async
    def save_message(self, user, content):
        return Message.objects.create(
            channel_id=self.channel_id, user=user, content=content
        )
