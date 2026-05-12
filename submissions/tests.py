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


def _auth(client):
    _register(client, "user@t.com", "Testpass123!", "Test", "User")
    r = client.post(BASE + "auth/login/",
                    {"email": "user@t.com", "password": "Testpass123!"},
                    format="json")
    client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])


# ── Public question list endpoints ──


class PublicQuestionListTests(APITestCase):
    def test_list_text_questions(self):
        r = self.client.get(BASE + "text-questions/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_list_numeric_questions(self):
        r = self.client.get(BASE + "numeric-questions/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_list_choice_questions(self):
        r = self.client.get(BASE + "choice-questions/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_list_choices(self):
        r = self.client.get(BASE + "choices/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)


# ── Auth-gated answer endpoints ──


class AuthGateTests(APITestCase):
    def test_text_answers_requires_auth(self):
        r = self.client.get(BASE + "text-answers/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_numeric_answers_requires_auth(self):
        r = self.client.get(BASE + "numeric-answers/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_choice_answers_requires_auth(self):
        r = self.client.get(BASE + "choice-answers/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


# ── Auth answer list endpoints ──


class AnswerListTests(APITestCase):
    def setUp(self):
        _auth(self.client)

    def test_text_answers_list_auth(self):
        r = self.client.get(BASE + "text-answers/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_numeric_answers_list_auth(self):
        r = self.client.get(BASE + "numeric-answers/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_choice_answers_list_auth(self):
        r = self.client.get(BASE + "choice-answers/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)


# ── Organizer CRUD for questions ──


class OrganizerQuestionTests(APITestCase):
    def setUp(self):
        _register(self.client, "org@t.com", "Testpass123!", "Org", "User")
        r = self.client.post(BASE + "auth/login/",
                             {"email": "org@t.com", "password": "Testpass123!"},
                             format="json")
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
        r = self.client.post(
            BASE + "events/",
            {"title": "E", "start_date": "2026-07-01", "end_date": "2026-07-02"},
            format="json",
        )
        self.event_id = r.json()["id"]

    def test_organizer_create_text_question(self):
        r = self.client.post(
            BASE + "text-questions/",
            {"event": self.event_id, "content": "What is your name?", "required": True},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_organizer_create_numeric_question(self):
        r = self.client.post(
            BASE + "numeric-questions/",
            {"event": self.event_id, "content": "Age?", "min": 1, "max": 100},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_organizer_create_choice_question(self):
        r = self.client.post(
            BASE + "choice-questions/",
            {"event": self.event_id, "content": "Pick one"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_non_organizer_cannot_update_question(self):
        self.client.post(
            BASE + "text-questions/",
            {"event": self.event_id, "content": "Q?", "required": True},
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
            BASE + "text-questions/1/",
            {"content": "Hacked?"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_organizer_delete_text_question(self):
        self.client.post(
            BASE + "text-questions/",
            {"event": self.event_id, "content": "Q?", "required": True},
            format="json",
        )
        r = self.client.delete(BASE + "text-questions/1/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)
