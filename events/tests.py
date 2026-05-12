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


def _login_and_auth(client, email="org@t.com", pw="Testpass123!"):
    _register(client, email, pw, "Org", "User")
    r = client.post(BASE + "auth/login/", {"email": email, "password": pw}, format="json")
    client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
    return r.json()["access"]


def _create_event(client):
    return client.post(
        BASE + "events/",
        {
            "title": "Hackathon",
            "description": "Build stuff",
            "start_date": "2026-07-01",
            "end_date": "2026-07-03",
            "team_size_max": 4,
            "team_size_min": 1,
        },
        format="json",
    )


# ── Public read-only endpoints ──


class PublicReadTests(APITestCase):
    def test_list_events(self):
        r = self.client.get(BASE + "events/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_list_event_types(self):
        r = self.client.get(BASE + "event-types/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_list_event_topics(self):
        r = self.client.get(BASE + "event-topics/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_list_faq(self):
        r = self.client.get(BASE + "event-faq-questions/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)


# ── Auth-gated endpoints ──


class AuthGateTests(APITestCase):
    def test_edit_requests_requires_auth(self):
        r = self.client.get(BASE + "event-edit-requests/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_invitations_requires_auth(self):
        r = self.client.get(BASE + "event-invitations/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_requires_auth(self):
        r = self.client.post(BASE + "events/", {"title": "T"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


# ── Event CRUD ──


class EventCRUDTests(APITestCase):
    def setUp(self):
        _login_and_auth(self.client)

    def test_create_event(self):
        r = _create_event(self.client)
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()["title"], "Hackathon")
        self.assertIn("organizer", r.json())

    def test_retrieve_event(self):
        _create_event(self.client)
        r = self.client.get(BASE + "events/1/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_update_event(self):
        _create_event(self.client)
        r = self.client.patch(BASE + "events/1/", {"title": "Big Hackathon"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()["title"], "Big Hackathon")

    def test_delete_event(self):
        _create_event(self.client)
        r = self.client.delete(BASE + "events/1/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_get_deleted_event_404(self):
        _create_event(self.client)
        self.client.delete(BASE + "events/1/")
        r = self.client.get(BASE + "events/1/")
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_with_minimal_fields(self):
        r = self.client.post(
            BASE + "events/",
            {
                "title": "Minimal",
                "start_date": "2026-07-01",
                "end_date": "2026-07-02",
            },
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_create_missing_title(self):
        r = self.client.post(
            BASE + "events/",
            {"start_date": "2026-07-01", "end_date": "2026-07-02"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)


class EventPermissionTests(APITestCase):
    def setUp(self):
        _login_and_auth(self.client, "org@t.com")
        _create_event(self.client)
        _register(self.client, "other@t.com", "Testpass123!", "Other", "User")
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "other@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.other_token = r.json()["access"]

    def test_other_user_cannot_update(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.other_token)
        r = self.client.patch(BASE + "events/1/", {"title": "Hijacked"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_other_user_cannot_delete(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.other_token)
        r = self.client.delete(BASE + "events/1/")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauth_user_cannot_update(self):
        self.client.credentials()
        r = self.client.patch(BASE + "events/1/", {"title": "Hmm"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


# ── Event Types (staff-only write) ──


class EventTypeTests(APITestCase):
    def test_unauth_cannot_create(self):
        r = self.client.post(BASE + "event-types/", {"name": "Test"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_staff_can_create(self):
        User.objects.create_superuser(
            email="admin@t.com", password="Testpass123!",
            first_name="A", last_name="B",
        )
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "admin@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
        r = self.client.post(BASE + "event-types/", {"name": "Workshop", "slug": "workshop"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_staff_can_delete(self):
        User.objects.create_superuser(
            email="admin@t.com", password="Testpass123!",
            first_name="A", last_name="B",
        )
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "admin@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
        self.client.post(BASE + "event-types/", {"name": "Workshop", "slug": "workshop"}, format="json")
        r = self.client.delete(BASE + "event-types/1/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)


# ── FAQ ──


class FAQTests(APITestCase):
    def setUp(self):
        _login_and_auth(self.client)
        _create_event(self.client)

    def test_create_faq_as_organizer(self):
        r = self.client.post(
            BASE + "event-faq-questions/",
            {"event": 1, "question_text": "Q?", "answer_text": "A!"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_list_faq_public(self):
        self.client.post(
            BASE + "event-faq-questions/",
            {"event": 1, "question_text": "Q?", "answer_text": "A!"},
            format="json",
        )
        self.client.credentials()
        r = self.client.get(BASE + "event-faq-questions/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_non_organizer_cannot_update_faq(self):
        self.client.post(
            BASE + "event-faq-questions/",
            {"event": 1, "question_text": "Q?", "answer_text": "A!"},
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
            BASE + "event-faq-questions/1/",
            {"question_text": "Hacked?"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)


# ── Edit Requests ──


class EditRequestTests(APITestCase):
    def setUp(self):
        _login_and_auth(self.client)
        _create_event(self.client)

    def test_create_edit_request(self):
        r = self.client.post(
            BASE + "event-edit-requests/",
            {"event": 1, "title": "New Title", "description": "New desc"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_list_edit_requests_admin_only(self):
        self.client.post(
            BASE + "event-edit-requests/",
            {"event": 1, "title": "New Title"},
            format="json",
        )
        r = self.client.get(BASE + "event-edit-requests/")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_list_edit_requests(self):
        User.objects.create_superuser(
            email="admin@t.com", password="Testpass123!",
            first_name="A", last_name="B",
        )
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "admin@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
        r = self.client.get(BASE + "event-edit-requests/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_approve_edit_request(self):
        self.client.post(
            BASE + "event-edit-requests/",
            {"event": 1, "title": "Approved Title"},
            format="json",
        )
        User.objects.create_superuser(
            email="admin@t.com", password="Testpass123!",
            first_name="A", last_name="B",
        )
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "admin@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
        r = self.client.post(BASE + "event-edit-requests/1/approve/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_reject_edit_request(self):
        self.client.post(
            BASE + "event-edit-requests/",
            {"event": 1, "title": "Rejected Title"},
            format="json",
        )
        User.objects.create_superuser(
            email="admin2@t.com", password="Testpass123!",
            first_name="A", last_name="B",
        )
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "admin2@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
        r = self.client.post(BASE + "event-edit-requests/1/reject/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_approve_already_processed_returns_400(self):
        self.client.post(
            BASE + "event-edit-requests/",
            {"event": 1, "title": "Test"},
            format="json",
        )
        User.objects.create_superuser(
            email="admin3@t.com", password="Testpass123!",
            first_name="A", last_name="B",
        )
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "admin3@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
        self.client.post(BASE + "event-edit-requests/1/approve/")
        r = self.client.post(BASE + "event-edit-requests/1/approve/")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)


# ── Invitations ──


class InvitationTests(APITestCase):
    def setUp(self):
        _login_and_auth(self.client)
        _create_event(self.client)
        _register(self.client, "invitee@t.com", "Testpass123!", "Inv", "Tea")
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "invitee@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.invitee_token = r.json()["access"]

    def test_create_invitation(self):
        r = self.client.post(
            BASE + "event-invitations/",
            {"event": 1, "user": 2},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_list_invitations_no_auth(self):
        self.client.credentials()
        r = self.client.get(BASE + "event-invitations/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_accept_invitation(self):
        self.client.post(
            BASE + "event-invitations/",
            {"event": 1, "user": 2},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.invitee_token)
        r = self.client.post(BASE + "event-invitations/1/accept/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_decline_invitation(self):
        self.client.post(
            BASE + "event-invitations/",
            {"event": 1, "user": 2},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.invitee_token)
        r = self.client.post(BASE + "event-invitations/1/decline/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_double_accept_returns_400(self):
        self.client.post(
            BASE + "event-invitations/",
            {"event": 1, "user": 2},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.invitee_token)
        self.client.post(BASE + "event-invitations/1/accept/")
        r = self.client.post(BASE + "event-invitations/1/accept/")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_other_user_cannot_accept(self):
        self.client.post(
            BASE + "event-invitations/",
            {"event": 1, "user": 2},
            format="json",
        )
        _register(self.client, "intruder@t.com", "Testpass123!", "Int", "Ruder")
        r = self.client.post(
            BASE + "auth/login/",
            {"email": "intruder@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
        r = self.client.post(BASE + "event-invitations/1/accept/")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)
