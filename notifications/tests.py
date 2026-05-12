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
    _register(client, "u@t.com", "Testpass123!", "Test", "User")
    r = client.post(BASE + "auth/login/",
                    {"email": "u@t.com", "password": "Testpass123!"},
                    format="json")
    client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])


class AuthGateTests(APITestCase):
    def test_notifications_requires_auth(self):
        r = self.client.get(BASE + "notifications/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_notification_recipients_requires_auth(self):
        r = self.client.get(BASE + "notification-recipients/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


class ListTests(APITestCase):
    def setUp(self):
        _auth(self.client)

    def test_list_notifications(self):
        r = self.client.get(BASE + "notifications/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_list_notification_recipients(self):
        r = self.client.get(BASE + "notification-recipients/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)


class AdminCRUDTests(APITestCase):
    def setUp(self):
        User.objects.create_superuser(
            email="admin@t.com", password="Testpass123!",
            first_name="A", last_name="B",
        )
        r = self.client.post(BASE + "auth/login/",
                             {"email": "admin@t.com", "password": "Testpass123!"},
                             format="json")
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.json()["access"])
        _register(self.client, "u@t.com", "Testpass123!", "T", "U")

    def test_admin_create_notification(self):
        r = self.client.post(
            BASE + "notifications/",
            {"type": "system", "content": "Hello", "actor": 1},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_admin_update_notification(self):
        self.client.post(
            BASE + "notifications/",
            {"type": "system", "content": "Hello", "actor": 1},
            format="json",
        )
        r = self.client.patch(
            BASE + "notifications/1/",
            {"content": "Updated"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_admin_delete_notification(self):
        self.client.post(
            BASE + "notifications/",
            {"type": "system", "content": "Hello", "actor": 1},
            format="json",
        )
        r = self.client.delete(BASE + "notifications/1/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_non_admin_cannot_create_notification(self):
        self.client.credentials()
        _auth(self.client)
        r = self.client.post(
            BASE + "notifications/",
            {"type": "system", "content": "Hello", "actor": 1},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)
