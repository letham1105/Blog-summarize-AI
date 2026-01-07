from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status


class CustomUserAPITests(APITestCase):
    def test_create_user(self):
        User = get_user_model()
        user = User.objects.create_user(
            username="jkariuki",
            email="jkariuki@email.com",
            password="somepassword",
        )
        self.assertEqual(user.username, "jkariuki")
        self.assertEqual(user.email, "jkariuki@email.com")
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        with self.assertRaises(TypeError):
            User.objects.create_user()
        with self.assertRaises(TypeError):
            User.objects.create_user(email="")
        with self.assertRaises(ValueError):
            User.objects.create_user(email="", password="somepassword")

    def test_create_superuser(self):
        User = get_user_model()
        admin_user = User.objects.create_superuser(
            username="mzito", email="mzito@email.com", password="superpassword"
        )
        self.assertEqual(admin_user.username, "mzito")
        self.assertEqual(admin_user.email, "mzito@email.com")
        self.assertTrue(admin_user.is_active)
        self.assertTrue(admin_user.is_staff)
        self.assertTrue(admin_user.is_superuser)
        with self.assertRaises(ValueError):
            User.objects.create_superuser(
                email="zito@email.com", password="somepassword", is_superuser=False
            )


class SignupAPITests(APITestCase):
    def setUp(self):
        self.url = reverse("useraccounts:register")

    def test_signup_api(self):
        data = {
            "username": "testuser",
            "email": "testuser@email.com",
            "password1": "strongpassword",
            "password2": "strongpassword",
        }
        response = self.client.post(self.url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("username", response.data)
        self.assertIn("email", response.data)
        self.assertEqual(response.data["username"], "testuser")
        self.assertEqual(response.data["email"], "testuser@email.com")