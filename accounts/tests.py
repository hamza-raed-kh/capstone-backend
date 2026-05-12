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


def _login(client, email, pw):
    return client.post(BASE + "auth/login/", {"email": email, "password": pw}, format="json")


def _auth(client, email="a@t.com", pw="Testpass123!"):
    _register(client, email, pw, "A", "U")
    r = _login(client, email, pw)
    token = r.json()["access"]
    client.credentials(HTTP_AUTHORIZATION="Bearer " + token)
    return token


# ── Public endpoints ──


class PublicEndpointTests(APITestCase):
    def test_followers_list_public(self):
        _register(self.client, "a@t.com", "Testpass123!", "A", "U")
        r = self.client.get(BASE + "users/1/followers/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_following_list_public(self):
        _register(self.client, "a@t.com", "Testpass123!", "A", "U")
        r = self.client.get(BASE + "users/1/following/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_followers_nonexistent_user_404(self):
        r = self.client.get(BASE + "users/999/followers/")
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)


# ── Auth-gated (no token → 401) ──


class AuthGateTests(APITestCase):
    def test_me_requires_auth(self):
        r = self.client.get(BASE + "users/me/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_follow_requires_auth(self):
        r = self.client.post(BASE + "users/1/follow/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_block_requires_auth(self):
        r = self.client.post(BASE + "users/1/block/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_blocked_list_requires_auth(self):
        r = self.client.get(BASE + "users/blocked/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


# ── Registration ──


class RegistrationTests(APITestCase):
    def test_register_success(self):
        r = _register(self.client, "a@t.com", "Testpass123!", "Alice", "Smith")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()["email"], "a@t.com")

    def test_register_two_users(self):
        _register(self.client, "a@t.com", "Testpass123!", "Alice", "Smith")
        r = _register(self.client, "b@t.com", "Testpass123!", "Bob", "Jones")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_register_duplicate_email(self):
        _register(self.client, "a@t.com", "Testpass123!", "A", "S")
        r = _register(self.client, "a@t.com", "Testpass123!", "B", "J")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_weak_password(self):
        r = _register(self.client, "a@t.com", "short", "A", "S")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_missing_first_name(self):
        r = self.client.post(
            BASE + "auth/register/",
            {"email": "a@t.com", "password": "Testpass123!"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_register_missing_last_name(self):
        r = self.client.post(
            BASE + "auth/register/",
            {"email": "a@t.com", "password": "Testpass123!", "first_name": "A"},
            format="json",
        )
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)


# ── Login & Token ──


class LoginTests(APITestCase):
    def setUp(self):
        _register(self.client, "a@t.com", "Testpass123!", "A", "U")

    def test_login_success(self):
        r = _login(self.client, "a@t.com", "Testpass123!")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertIn("access", r.json())
        self.assertIn("refresh", r.json())

    def test_login_wrong_password(self):
        r = _login(self.client, "a@t.com", "wrong")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_nonexistent_user(self):
        r = _login(self.client, "nobody@t.com", "Testpass123!")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_refresh(self):
        r = _login(self.client, "a@t.com", "Testpass123!")
        refresh = r.json()["refresh"]
        r2 = self.client.post(BASE + "auth/token/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(r2.status_code, status.HTTP_200_OK)
        self.assertIn("access", r2.json())

    def test_token_refresh_invalid(self):
        r = self.client.post(BASE + "auth/token/refresh/", {"refresh": "garbage"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_deactivated_user(self):
        _auth(self.client, "a@t.com", "Testpass123!")
        self.client.delete(BASE + "users/me/")
        self.client.credentials()
        r = _login(self.client, "a@t.com", "Testpass123!")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


# ── Profile (me) ──


class ProfileTests(APITestCase):
    def setUp(self):
        _auth(self.client)

    def test_me_get(self):
        r = self.client.get(BASE + "users/me/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()["email"], "a@t.com")

    def test_me_patch(self):
        r = self.client.patch(BASE + "users/me/", {"bio": "Hello"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()["bio"], "Hello")

    def test_me_patch_first_name(self):
        r = self.client.patch(BASE + "users/me/", {"first_name": "Alicia"}, format="json")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()["first_name"], "Alicia")

    def test_me_delete(self):
        r = self.client.delete(BASE + "users/me/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_me_get_after_delete(self):
        self.client.delete(BASE + "users/me/")
        r = self.client.get(BASE + "users/me/")
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)


# ── Follow ──


class FollowTests(APITestCase):
    def setUp(self):
        _auth(self.client, "alice@t.com")
        _register(self.client, "bob@t.com", "Testpass123!", "Bob", "Jones")
        self.bob_id = 2

    def test_follow(self):
        r = self.client.post(BASE + f"users/{self.bob_id}/follow/")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_follow_duplicate(self):
        self.client.post(BASE + f"users/{self.bob_id}/follow/")
        r = self.client.post(BASE + f"users/{self.bob_id}/follow/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_unfollow(self):
        self.client.post(BASE + f"users/{self.bob_id}/follow/")
        r = self.client.delete(BASE + f"users/{self.bob_id}/follow/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_unfollow_not_following(self):
        r = self.client.delete(BASE + f"users/{self.bob_id}/follow/")
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)

    def test_follow_self_returns_400(self):
        r = self.client.post(BASE + "users/1/follow/")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_follow_nonexistent_user(self):
        r = self.client.post(BASE + "users/999/follow/")
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)

    def test_followers_list_after_follow(self):
        self.client.post(BASE + f"users/{self.bob_id}/follow/")
        r = self.client.get(BASE + f"users/{self.bob_id}/followers/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(r.json()["results"]), 1)

    def test_following_list(self):
        self.client.post(BASE + f"users/{self.bob_id}/follow/")
        r = self.client.get(BASE + "users/1/following/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(r.json()["results"]), 1)

    def test_reciprocal_follow(self):
        self.client.post(BASE + f"users/{self.bob_id}/follow/")
        self.client.credentials()
        _auth(self.client, "bob@t.com")
        r = self.client.post(BASE + "users/1/follow/")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)


# ── Block ──


class BlockTests(APITestCase):
    def setUp(self):
        _auth(self.client, "alice@t.com")
        _register(self.client, "bob@t.com", "Testpass123!", "Bob", "Jones")
        self.bob_id = 2

    def test_block(self):
        r = self.client.post(BASE + f"users/{self.bob_id}/block/")
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_block_duplicate(self):
        self.client.post(BASE + f"users/{self.bob_id}/block/")
        r = self.client.post(BASE + f"users/{self.bob_id}/block/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_blocked_list(self):
        self.client.post(BASE + f"users/{self.bob_id}/block/")
        r = self.client.get(BASE + "users/blocked/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(r.json()["results"]), 1)

    def test_unblock(self):
        self.client.post(BASE + f"users/{self.bob_id}/block/")
        r = self.client.delete(BASE + f"users/{self.bob_id}/block/")
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_unblock_not_blocked(self):
        r = self.client.delete(BASE + f"users/{self.bob_id}/block/")
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)

    def test_block_self_returns_400(self):
        r = self.client.post(BASE + "users/1/block/")
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_block_nonexistent_user(self):
        r = self.client.post(BASE + "users/999/block/")
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)

    def test_block_auto_unfollows(self):
        self.client.post(BASE + f"users/{self.bob_id}/follow/")
        self.client.post(BASE + f"users/{self.bob_id}/block/")
        r = self.client.get(BASE + "users/1/following/")
        self.assertEqual(len(r.json()["results"]), 0)
