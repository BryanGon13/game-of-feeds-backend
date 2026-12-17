from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from posts.models import Post

from .models import House, Profile

class ProfileDetailViewTests(APITestCase):
    def setUp(self):
        self.adam = User.objects.create_user(username='adam', password='pass')
        self.adam_profile = Profile.objects.get(owner=self.adam)

    def test_can_retrieve_profile_with_valid_id(self):
        response = self.client.get(f'/profiles/{self.adam_profile.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_owner_can_update_own_profile(self):
        self.client.login(username='adam', password='pass')
        url = f'/profiles/{self.adam_profile.id}/'
        data = {'bio': 'Updated bio'}
        response = self.client.patch(url, data, format='json')  # PATCH instead of PUT
        self.adam_profile.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.adam_profile.bio, 'Updated bio')   

    def test_user_cannot_update_other_profile(self):
        bryan = User.objects.create_user(username='bryan', password='pass')
        self.client.login(username='bryan', password='pass')
        url = f'/profiles/{self.adam_profile.id}/'
        data = {'bio': 'Hacked bio!'}
        response = self.client.put(url, data)
        self.adam_profile.refresh_from_db()
        self.assertNotEqual(self.adam_profile.bio, 'Hacked bio!')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

class ProfileListViewTests(APITestCase):
    def setUp(self):
        User.objects.create_user(username='adam', password='pass')
        User.objects.create_user(username='bryan', password='pass')

    def test_can_list_profiles(self):
        response = self.client.get('/profiles/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 2)

class HouseListViewTests(APITestCase):
    def setUp(self):
        self.stark = House.objects.create(name='Stark', description='Winter is near')
        self.lannister = House.objects.create(name='Lannister')
        for username in ['jon', 'arya']:
            user = User.objects.create_user(username=username, password='pass')
            user.profile.house = self.stark
            user.profile.save()
            Post.objects.create(owner=user, caption='hello')
            Post.objects.create(owner=user, caption='again')

    def test_lists_houses_by_name_with_member_and_post_counts(self):
        response = self.client.get('/houses/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        houses = response.data['results'] if 'results' in response.data else response.data
        self.assertEqual(
            [(h['name'], h['members_count'], h['posts_count']) for h in houses],
            [('Lannister', 0, 0), ('Stark', 2, 4)],
        )
        self.assertEqual(houses[1]['description'], 'Winter is near')
