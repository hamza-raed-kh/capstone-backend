from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()

BASE = "/api/"


def _register(client, email, pw, fn, ln):
    return client.post(
        BASE + "auth/register/",
        {"email": email, "password": pw, "first_name": fn, "last_name": ln},
        format="json",
    )


def _auth(client, email="org@t.com", pw="Testpass123!"):
    _register(client, email, pw, "Org", "User")
    r = client.post(BASE + "auth/login/",
                    {"email": email, "password": pw},
                    format="json")
    client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])


def _create_event(client):
    return client.post(
        BASE + "events/",
        {
            "title": "Event",
            "description": "desc",
            "start_date": "2026-07-01",
            "end_date": "2026-07-03",
            "team_size_max": 4,
            "team_size_min": 1,
        },
        format="json",
    )


# ── Public read-only ──


class PublicReadTests(APITestCase):
    def test_list_channels(self):
        r = self.client.get(BASE + "chat-channels/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_list_messages(self):
        r = self.client.get(BASE + "chat-messages/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)


# ── Auth-gated ──


class AuthGateTests(APITestCase):
    def test_create_channel_requires_auth(self):
        r = self.client.post(
            BASE + "chat-channels/",
            {"name": "General", "visibility": "public", "type": "normal"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_send_message_requires_auth(self):
        r = self.client.post(
            BASE + "chat-messages/",
            {"content": "hi", "channel": 1},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


# ── Channel CRUD ──


class ChannelTests(APITestCase):
    def setUp(self):
        _auth(self.client)
        _create_event(self.client)

    def test_create_channel(self):
        r = self.client.post(
            BASE + "chat-channels/",
            {"name": "General", "event": 1, "visibility": "public", "type": "normal"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()["name"], "General")

    def test_create_channel_invalid_type(self):
        r = self.client.post(
            BASE + "chat-channels/",
            {"name": "Bad", "event": 1, "visibility": "public", "type": "invalid"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_channel_without_event_fails(self):
        r = self.client.post(
            BASE + "chat-channels/",
            {"name": "Bad", "visibility": "public", "type": "normal"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_channel(self):
        self.client.post(
            BASE + "chat-channels/",
            {"name": "General", "event": 1, "visibility": "public", "type": "normal"},
            format="json",
        )
        r = self.client.get(BASE + "chat-channels/1/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_delete_channel_by_organizer(self):
        self.client.post(
            BASE + "chat-channels/",
            {"name": "General", "event": 1, "visibility": "public", "type": "normal"},
            format="json",
        )
        r = self.client.delete(BASE + "chat-channels/1/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_non_organizer_cannot_update_channel(self):
        self.client.credentials()
        _auth(self.client, "org2@t.com")
        _create_event(self.client)
        self.client.post(
            BASE + "chat-channels/",
            {"name": "General", "event": 2, "visibility": "public", "type": "normal"},
            format="json",
        )
        _register(self.client, "x@t.com", "Testpass123!", "X", "Y")
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "x@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
        r = self.client.patch(
            BASE + "chat-channels/1/",
            {"name": "Hacked"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)


# ── Messages ──


class MessageTests(APITestCase):
    def setUp(self):
        _auth(self.client)
        _create_event(self.client)
        self.client.post(
            BASE + "chat-channels/",
            {"name": "General", "event": 1, "visibility": "public", "type": "normal"},
            format="json",
        )

    def test_send_message(self):
        r = self.client.post(
            BASE + "chat-messages/",
            {"content": "Hello!", "channel": 1},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()["content"], "Hello!")

    def test_send_message_auto_sets_user(self):
        r = self.client.post(
            BASE + "chat-messages/",
            {"content": "Hello!", "channel": 1},
            format="json",
        )
        self.assertEqual(r.json()["user"]["id"], 1)

    def test_list_messages(self):
        self.client.post(
            BASE + "chat-messages/",
            {"content": "Msg1", "channel": 1},
            format="json",
        )
        r = self.client.get(BASE + "chat-messages/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(r.json()["results"]), 1)

    def test_list_messages_public(self):
        self.client.post(
            BASE + "chat-messages/",
            {"content": "Msg1", "channel": 1},
            format="json",
        )
        self.client.credentials()
        r = self.client.get(BASE + "chat-messages/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_list_messages_by_channel(self):
        self.client.post(
            BASE + "chat-messages/",
            {"content": "Msg1", "channel": 1},
            format="json",
        )
        r = self.client.get(BASE + "chat-messages/?channel=1")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
