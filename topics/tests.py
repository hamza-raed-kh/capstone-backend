from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()


class TopicReadTests(APITestCase):
    def test_list_public(self):
        r = self.client.get("/api/topics/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_list_unauthenticated(self):
        r = self.client.post("/api/topics/", {"name": "Test", "slug": "test"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


class TopicAdminTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            email="admin@t.com", password="Testpass123!",
            first_name="Admin", last_name="User",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self._get_token())

    def _get_token(self):
        r = self.client.post("/api/auth/login/",
                             {"email": "admin@t.com", "password": "Testpass123!"},
                             format="json")
        return r.json()["access"]

    def test_create_as_admin(self):
        r = self.client.post("/api/topics/", {"name": "AI", "slug": "ai"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()["name"], "AI")

    def test_retrieve(self):
        self.client.post("/api/topics/", {"name": "AI", "slug": "ai"}, format="json")
        r = self.client.get("/api/topics/1/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_update(self):
        self.client.post("/api/topics/", {"name": "AI", "slug": "ai"}, format="json")
        r = self.client.put("/api/topics/1/", {"name": "ML", "slug": "ml"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()["name"], "ML")

    def test_partial_update(self):
        self.client.post("/api/topics/", {"name": "AI", "slug": "ai"}, format="json")
        r = self.client.patch("/api/topics/1/", {"name": "ML"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()["name"], "ML")

    def test_delete(self):
        self.client.post("/api/topics/", {"name": "AI", "slug": "ai"}, format="json")
        r = self.client.delete("/api/topics/1/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_get_deleted_returns_404(self):
        self.client.post("/api/topics/", {"name": "AI", "slug": "ai"}, format="json")
        self.client.delete("/api/topics/1/")
        r = self.client.get("/api/topics/1/")
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)


class TopicAuthGuardTests(APITestCase):
    def setUp(self):
        User.objects.create_user(
            email="user@t.com", password="Testpass123!",
            first_name="Normal", last_name="User",
        )
        r = self.client.post("/api/auth/login/",
                             {"email": "user@t.com", "password": "Testpass123!"},
                             format="json")
        self.token = r.json()["access"]

    def test_regular_user_cannot_create(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.token)
        r = self.client.post("/api/topics/", {"name": "AI"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_regular_user_cannot_update(self):
        admin = User.objects.create_superuser(
            email="admin2@t.com", password="Testpass123!",
            first_name="A", last_name="B",
        )
        admin_r = self.client.post("/api/auth/login/",
                                    {"email": "admin2@t.com", "password": "Testpass123!"},
                                    format="json")
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + admin_r.json()["access"])
        self.client.post("/api/topics/", {"name": "AI"}, format="json")
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.token)
        r = self.client.patch("/api/topics/1/", {"name": "ML"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)
