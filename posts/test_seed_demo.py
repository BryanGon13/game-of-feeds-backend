import tempfile
from pathlib import Path
from unittest import mock

from cloudinary import CloudinaryResource
from django.contrib.auth.models import User
from django.core.management import CommandError, call_command
from django.db.models import F
from django.test import TestCase
from PIL import Image

from comments.models import Comment
from followers.models import Follower
from likes.models import Like
from posts.models import Post
from profiles.models import House


def fake_upload(file, **options):
    """Stands in for Cloudinary so tests never upload anything"""
    return CloudinaryResource(f'demo/{file.name}', type='upload', resource_type='image')


@mock.patch('cloudinary.uploader.upload_resource', side_effect=fake_upload)
class SeedDemoTests(TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        for i in range(6):
            Image.new('RGB', (5000, 3000), (i * 40, 80, 120)).save(Path(self.folder.name) / f'{i}.png')

    def tearDown(self):
        self.folder.cleanup()

    def seed(self, *extra):
        call_command('seed_demo', '--photos', self.folder.name, *extra, stdout=open('/dev/null', 'w'))

    def test_creates_members_posts_and_activity(self, upload):
        self.seed()
        self.assertEqual(User.objects.filter(email__endswith='@demo.gameoffeeds.app').count(), 8)
        self.assertEqual(Post.objects.count(), 6)
        self.assertEqual(upload.call_count, 6)
        self.assertTrue(Like.objects.exists())
        self.assertTrue(Follower.objects.exists())
        self.assertEqual(House.objects.count(), 7)
        self.assertTrue(all(h.description for h in House.objects.all()))
        self.assertTrue(Comment.objects.exists())

    def test_demo_login_works_and_has_a_house(self, upload):
        self.seed('--password', 'test-pass-123')
        self.assertTrue(self.client.login(username='demo', password='test-pass-123'))
        self.assertEqual(User.objects.get(username='demo').profile.house.name, 'Stark')

    def test_photos_are_shrunk_under_the_api_limits(self, upload):
        self.seed()
        sent = upload.call_args_list[0].args[0]
        sent.seek(0)
        with Image.open(sent) as image:
            self.assertLessEqual(max(image.size), 2000)
        self.assertLess(sent.size, 2 * 1024 * 1024)

    def test_refuses_to_run_twice_without_reset(self, upload):
        self.seed()
        with self.assertRaises(CommandError):
            self.seed()

    def test_reset_replaces_the_demo_content_and_keeps_real_users(self, upload):
        real = User.objects.create_user(username='bryan', password='x')
        self.seed()
        self.seed('--reset')
        self.assertEqual(Post.objects.count(), 6)
        self.assertTrue(User.objects.filter(pk=real.pk).exists())

    def test_never_touches_a_real_account_with_the_same_name(self, upload):
        User.objects.create_user(username='demo', email='someone@example.com', password='theirs')
        with self.assertRaises(CommandError):
            self.seed()
        self.assertTrue(self.client.login(username='demo', password='theirs'))

    def test_can_reuse_images_already_in_cloudinary(self, upload):
        listing = {
            'resources': [{'public_id': 'old/a'}, {'public_id': 'default_profile_x'}, {'public_id': 'old/b'}],
        }
        with mock.patch('cloudinary.api.resources', return_value=listing) as resources:
            call_command('seed_demo', '--from-cloudinary', 'old', stdout=open('/dev/null', 'w'))
        self.assertEqual(resources.call_args.kwargs['prefix'], 'old/')
        self.assertEqual(upload.call_count, 0)  # nothing uploaded again
        self.assertEqual(sorted(str(p.image) for p in Post.objects.all()), ['old/a', 'old/b'])

    def test_cast_uses_cloudinary_images_and_gives_everyone_a_profile(self, upload):
        from posts.management.commands import demo_cast

        call_command('seed_demo', '--cast', '--password', 'pw-123', stdout=open('/dev/null', 'w'))
        self.assertEqual(upload.call_count, 0)  # pictures are already in Cloudinary
        self.assertEqual(Post.objects.count(), len(demo_cast.POSTS))
        jon = User.objects.get(username='jon.snow')
        self.assertEqual(jon.profile.house.name, 'Stark')
        self.assertEqual(str(jon.profile.profile_image), 'egvc4jwdwlviuhqe7zm8')
        self.assertIsNone(User.objects.get(username='night.king').profile.house)
        self.assertTrue(self.client.login(username='demo', password='pw-123'))
        newest = Post.objects.order_by('-created_at').first()
        self.assertEqual(newest.title, demo_cast.POSTS[-1][2])
        self.assertTrue(Comment.objects.exists())
        self.assertFalse(Comment.objects.filter(owner=F('post__owner')).exists())

    def test_needs_photos(self, upload):
        with tempfile.TemporaryDirectory() as empty, self.assertRaises(CommandError):
            call_command('seed_demo', '--photos', empty)
