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


def _auth(client, email="lead@t.com", pw="Testpass123!"):
    _register(client, email, pw, "Team", "Lead")
    r = client.post(BASE + "auth/login/", {"email": email, "password": pw}, format="json")
    client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])


def _create_event(client):
    return client.post(
        BASE + "events/",
        {
            "title": "Comp",
            "description": "desc",
            "start_date": "2026-07-01",
            "end_date": "2026-07-03",
            "team_size_max": 4,
            "team_size_min": 1,
        },
        format="json",
    )


def _create_team(client, event_id=1, name="Team Alpha"):
    return client.post(BASE + "teams/", {"name": name, "event": event_id}, format="json")


# ── Public read-only ──


class PublicReadTests(APITestCase):
    def test_list_teams(self):
        r = self.client.get(BASE + "teams/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_list_participants(self):
        _auth(self.client)
        r = self.client.get(BASE + "team-participants/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)


# ── Auth-gated ──


class AuthGateTests(APITestCase):
    def test_create_team_requires_auth(self):
        r = self.client.post(BASE + "teams/", {"name": "T"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_participant_requires_auth(self):
        r = self.client.post(
            BASE + "team-participants/",
            {"team": 1, "user": 1},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


# ── Team CRUD (with leader auto-assignment) ──


class TeamCRUDTests(APITestCase):
    def setUp(self):
        _auth(self.client)
        _create_event(self.client)

    def test_create_team(self):
        r = _create_team(self.client)
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()["name"], "Team Alpha")

    def test_create_team_auto_adds_leader(self):
        _create_team(self.client)
        r = self.client.get(BASE + "team-participants/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(r.json()["results"]), 1)
        self.assertTrue(r.json()["results"][0]["leader"])

    def test_retrieve_team(self):
        _create_team(self.client)
        r = self.client.get(BASE + "teams/1/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_update_by_leader(self):
        _create_team(self.client)
        r = self.client.patch(BASE + "teams/1/", {"name": "Team Beta"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()["name"], "Team Beta")

    def test_delete_by_leader(self):
        _create_team(self.client)
        r = self.client.delete(BASE + "teams/1/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_get_deleted_team_404(self):
        _create_team(self.client)
        self.client.delete(BASE + "teams/1/")
        r = self.client.get(BASE + "teams/1/")
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_team_without_event_fails(self):
        r = self.client.post(BASE + "teams/", {"name": "Orphan"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)


class TeamPermissionTests(APITestCase):
    def setUp(self):
        _auth(self.client, "lead@t.com")
        _create_event(self.client)
        _create_team(self.client)
        _register(self.client, "other@t.com", "Testpass123!", "Other", "User")
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "other@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.other_token = r.json()["access"]

    def test_other_user_cannot_update(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.other_token)
        r = self.client.patch(BASE + "teams/1/", {"name": "Hijacked"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_other_user_cannot_delete(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.other_token)
        r = self.client.delete(BASE + "teams/1/")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauth_cannot_update(self):
        self.client.credentials()
        r = self.client.patch(BASE + "teams/1/", {"name": "Nope"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


# ── Team Participants ──


class ParticipantTests(APITestCase):
    def setUp(self):
        _auth(self.client, "lead@t.com")
        _create_event(self.client)
        _create_team(self.client)
        _register(self.client, "member@t.com", "Testpass123!", "Tea", "Member")
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "member@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.member_token = r.json()["access"]

    def test_add_participant(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.member_token)
        r = self.client.post(
            BASE + "team-participants/",
            {"team": 1, "user": 2, "status": "accepted", "leader": False},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_list_participants_auth_required(self):
        self.client.credentials()
        r = self.client.get(BASE + "team-participants/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_participants(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.member_token)
        self.client.post(
            BASE + "team-participants/",
            {"team": 1, "user": 2, "status": "accepted", "leader": False},
            format="json",
        )
        r = self.client.get(BASE + "team-participants/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(r.json()["results"]), 2)

    def test_duplicate_participant_fails(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.member_token)
        self.client.post(
            BASE + "team-participants/",
            {"team": 1, "user": 2, "status": "accepted", "leader": False},
            format="json",
        )
        r = self.client.post(
            BASE + "team-participants/",
            {"team": 1, "user": 2, "status": "accepted", "leader": False},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
