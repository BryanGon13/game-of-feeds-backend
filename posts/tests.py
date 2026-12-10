from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from profiles.models import House
from .models import Post


class PostListViewTests(APITestCase):
    def setUp(self):
        self.adam = User.objects.create_user(username='adam', password='pass')

    def test_can_list_posts(self):
        Post.objects.create(owner=self.adam, caption='a caption')
        response = self.client.get('/posts/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['caption'], 'a caption')

    def test_logged_in_user_can_create_post(self):
        self.client.login(username='adam', password='pass')
        response = self.client.post('/posts/', {'caption': 'a caption'})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Post.objects.count(), 1)
        self.assertEqual(Post.objects.get().owner, self.adam)

    def test_logged_out_user_cannot_create_post(self):
        response = self.client.post('/posts/', {'caption': 'a caption'})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Post.objects.count(), 0)

    def test_posts_are_listed_newest_first(self):
        Post.objects.create(owner=self.adam, caption='first')
        Post.objects.create(owner=self.adam, caption='second')
        response = self.client.get('/posts/')
        captions = [post['caption'] for post in response.data['results']]
        self.assertEqual(captions, ['second', 'first'])


class PostTitleTests(APITestCase):
    def setUp(self):
        self.adam = User.objects.create_user(username='adam', password='pass')

    def test_title_is_optional(self):
        post = Post.objects.create(owner=self.adam, caption='no title')
        response = self.client.get(f'/posts/{post.id}/')
        self.assertEqual(response.data['title'], '')

    def test_can_create_post_with_title(self):
        self.client.login(username='adam', password='pass')
        response = self.client.post(
            '/posts/', {'title': 'Dragonstone at Dusk', 'caption': 'Fire and blood'}
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        detail = self.client.get(f"/posts/{response.data['id']}/")
        self.assertEqual(detail.data['title'], 'Dragonstone at Dusk')

    def test_title_longer_than_80_characters_is_rejected(self):
        self.client.login(username='adam', password='pass')
        response = self.client.post('/posts/', {'title': 'x' * 81, 'caption': ''})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)


class PostFilterAndSearchTests(APITestCase):
    def setUp(self):
        self.stark = House.objects.create(name='Stark')
        self.targaryen = House.objects.create(name='Targaryen')

        self.jon = User.objects.create_user(username='jon', password='pass')
        self.jon.profile.house = self.stark
        self.jon.profile.save()
        self.dany = User.objects.create_user(username='daenerys', password='pass')
        self.dany.profile.house = self.targaryen
        self.dany.profile.save()
        self.hodor = User.objects.create_user(username='hodor', password='pass')

        Post.objects.create(owner=self.jon, title='The Wall', caption='Cold up here')
        Post.objects.create(owner=self.dany, title='Dragonstone', caption='A dragon at dusk')
        Post.objects.create(owner=self.hodor, caption='Hodor')

    def owners(self, response):
        return sorted(post['owner'] for post in response.data['results'])

    def test_filter_by_house(self):
        response = self.client.get(f'/posts/?owner__profile__house={self.stark.id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.owners(response), ['jon'])

    def test_search_matches_captions(self):
        response = self.client.get('/posts/?search=dragon')
        self.assertEqual(self.owners(response), ['daenerys'])

    def test_search_matches_titles(self):
        response = self.client.get('/posts/?search=wall')
        self.assertEqual(self.owners(response), ['jon'])

    def test_search_matches_usernames(self):
        response = self.client.get('/posts/?search=hod')
        self.assertEqual(self.owners(response), ['hodor'])

    def test_search_and_house_filter_work_together(self):
        response = self.client.get(
            f'/posts/?search=dragon&owner__profile__house={self.stark.id}'
        )
        self.assertEqual(response.data['count'], 0)

    def test_posts_include_the_authors_house(self):
        response = self.client.get('/posts/')
        houses = {post['owner']: post['house_name'] for post in response.data['results']}
        self.assertEqual(houses, {'jon': 'Stark', 'daenerys': 'Targaryen', 'hodor': None})


class PostDetailViewTests(APITestCase):
    def setUp(self):
        self.adam = User.objects.create_user(username='adam', password='pass')
        self.bryan = User.objects.create_user(username='bryan', password='pass')
        self.post1 = Post.objects.create(owner=self.adam, caption='test caption')
        self.post2 = Post.objects.create(owner=self.bryan, caption='test another caption')

    def test_can_retrieve_post_using_valid_id(self):
        response = self.client.get(f'/posts/{self.post1.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['caption'], 'test caption')

    def test_cannot_retrieve_post_using_invalid_id(self):
        response = self.client.get('/posts/999/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_user_can_update_own_post(self):
        self.client.login(username='adam', password='pass')
        response = self.client.put(
            f'/posts/{self.post1.id}/', {'title': 'New title', 'caption': 'test a new caption'}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.post1.refresh_from_db()
        self.assertEqual(self.post1.caption, 'test a new caption')
        self.assertEqual(self.post1.title, 'New title')

    def test_user_cannot_update_post_they_dont_own(self):
        self.client.login(username='bryan', password='pass')
        response = self.client.put(f'/posts/{self.post1.id}/', {'caption': 'hacked'})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.post1.refresh_from_db()
        self.assertEqual(self.post1.caption, 'test caption')

    def test_user_can_delete_own_post(self):
        self.client.login(username='adam', password='pass')
        response = self.client.delete(f'/posts/{self.post1.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Post.objects.filter(pk=self.post1.id).exists())

    def test_user_cannot_delete_post_they_dont_own(self):
        self.client.login(username='bryan', password='pass')
        response = self.client.delete(f'/posts/{self.post1.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Post.objects.filter(pk=self.post1.id).exists())

    def test_logged_out_user_cannot_delete_posts(self):
        response = self.client.delete(f'/posts/{self.post1.id}/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
