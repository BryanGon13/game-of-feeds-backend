from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from profiles.models import Profile


class RegistrationTests(APITestCase):
    def register(self, username='arya', password='valarmorghulis', confirm=None):
        return self.client.post(
            '/dj-rest-auth/registration/',
            {'username': username, 'password1': password, 'password2': confirm or password},
        )

    def test_registration_creates_the_user_and_their_profile(self):
        response = self.register()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username='arya')
        self.assertTrue(Profile.objects.filter(owner=user, username='arya').exists())

    def test_taken_username_is_rejected(self):
        User.objects.create_user(username='arya', password='pass')
        response = self.register()
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('username', response.data)

    def test_common_password_is_rejected(self):
        response = self.register(password='password123')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password1', response.data)

    def test_passwords_must_match(self):
        response = self.register(confirm='somethingelse1')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='jon', password='winteriscoming')

    def test_login_returns_the_user_with_profile_details(self):
        response = self.client.post(
            '/dj-rest-auth/login/', {'username': 'jon', 'password': 'winteriscoming'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user = response.data['user']
        self.assertEqual(user['username'], 'jon')
        self.assertEqual(user['profile_id'], self.user.profile.id)
        self.assertTrue(user['profile_image'].startswith('https://'))

    def test_wrong_password_is_rejected(self):
        response = self.client.post('/dj-rest-auth/login/', {'username': 'jon', 'password': 'no'})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_current_user_needs_a_login(self):
        self.assertEqual(
            self.client.get('/dj-rest-auth/user/').status_code, status.HTTP_403_FORBIDDEN
        )
        self.client.login(username='jon', password='winteriscoming')
        response = self.client.get('/dj-rest-auth/user/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'jon')
