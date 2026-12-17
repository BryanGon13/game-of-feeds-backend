import io
import random
from datetime import timedelta
from pathlib import Path

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageOps

from comments.models import Comment
from followers.models import Follower
from likes.models import Like
from posts.models import Post
from profiles.models import House

from . import demo_cast as cast
from .demo_content import COMMENTS, DEMO_EMAIL_DOMAIN, HOUSES, MEMBERS, POSTS

PHOTO_TYPES = {'.jpg', '.jpeg', '.png', '.webp'}
MAX_SIDE = 2000  # the API allows 4096, but 2000 is plenty and keeps uploads small


def prepare_photo(path):
    """Shrinks and re-saves a photo as a JPEG under the API's 2MB / 4096px limits."""
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image).convert('RGB')
        image.thumbnail((MAX_SIDE, MAX_SIDE))
        for quality in (85, 75, 65):
            buffer = io.BytesIO()
            image.save(buffer, 'JPEG', quality=quality, optimize=True)
            if buffer.tell() < 1.9 * 1024 * 1024:
                break
    return SimpleUploadedFile(f'{path.stem}.jpg', buffer.getvalue(), content_type='image/jpeg')


class Command(BaseCommand):
    help = 'Fill the site with demo members, posts, comments, likes and follows.'

    def add_arguments(self, parser):
        source = parser.add_mutually_exclusive_group(required=True)
        source.add_argument(
            '--cast',
            action='store_true',
            help='The Game of Feeds characters, using pictures already in Cloudinary (demo_cast.py)',
        )
        source.add_argument('--photos', help='Folder with the photos to post')
        source.add_argument(
            '--from-cloudinary',
            metavar='FOLDER',
            nargs='?',
            const='',
            help='Reuse images already in Cloudinary (optionally only those in FOLDER) instead of uploading',
        )
        parser.add_argument(
            '--password',
            default='ravens-demo',
            help='Password for every demo member, including the public "demo" login',
        )
        parser.add_argument(
            '--reset', action='store_true', help='Delete the existing demo content first'
        )
        parser.add_argument('--seed', type=int, default=7, help='Random seed (same seed, same result)')

    def handle(self, *args, **options):
        photos = [] if options['cast'] else self.find_photos(options)

        demo_users = User.objects.filter(email__endswith=f'@{DEMO_EMAIL_DOMAIN}')
        if options['reset']:
            count = demo_users.count()
            demo_users.delete()  # their posts, comments, likes and follows go with them
            self.stdout.write(f'Deleted {count} demo members and everything they posted.')
        elif Post.objects.filter(owner__in=demo_users).exists():
            raise CommandError('Demo content already exists. Run again with --reset to replace it.')

        rng = random.Random(options['seed'])
        with transaction.atomic():
            houses = self.create_houses()
            if options['cast']:
                members = self.create_cast(houses, options['password'], rng)
                post_count = len(cast.POSTS)
            else:
                members = self.create_members(houses, options['password'])
                posts = self.create_posts(members, photos, rng)
                self.create_social(members, posts, rng)
                post_count = len(posts)

        self.stdout.write(self.style.SUCCESS(
            f'Done: {len(members)} members, {post_count} posts. '
            f'Demo login: demo / {options["password"]}'
        ))

    def find_photos(self, options):
        if options['from_cloudinary'] is not None:
            photos = self.cloudinary_images(options['from_cloudinary'])
            if not photos:
                raise CommandError('No images found in Cloudinary')
            return photos
        folder = Path(options['photos']).expanduser()
        photos = sorted(p for p in folder.iterdir() if p.suffix.lower() in PHOTO_TYPES) if folder.is_dir() else []
        if not photos:
            raise CommandError(f'No photos (.jpg, .png, .webp) found in {folder}')
        return photos

    def cloudinary_images(self, folder):
        """Public ids of images already uploaded to Cloudinary (skipping the default avatar)"""
        import cloudinary.api

        ids, cursor = [], None
        while True:
            options = {'type': 'upload', 'resource_type': 'image', 'max_results': 100}
            if folder:
                options['prefix'] = folder.rstrip('/') + '/'
            if cursor:
                options['next_cursor'] = cursor
            page = cloudinary.api.resources(**options)
            ids += [r['public_id'] for r in page['resources'] if 'default_profile' not in r['public_id']]
            cursor = page.get('next_cursor')
            if not cursor:
                return sorted(ids)

    def create_cast(self, houses, password, rng):
        members = {}
        for username, (name, house, bio, avatar) in cast.CAST.items():
            user = self.demo_user(username, password)
            profile = user.profile
            profile.display_name = name
            profile.bio = bio
            profile.house = houses[house] if house else None
            if avatar:
                profile.profile_image = avatar
            profile.save()
            members[username] = user

        now = timezone.now()
        posts = []
        newest_first = list(reversed(cast.POSTS))
        for index, (author, image, title, caption) in enumerate(newest_first):
            post = Post.objects.create(
                owner=members[author], title=title, caption=caption, image=image
            )
            age = timedelta(hours=index * 19 + rng.randint(0, 9), minutes=rng.randint(0, 59))
            Post.objects.filter(pk=post.pk).update(created_at=now - age)
            posts.append(post)

        people = list(members.values())
        by_name = {u.username: u for u in people}
        for post in posts:
            others = [u for u in people if u != post.owner]
            for user in rng.sample(others, rng.randint(2, len(others))):
                Like.objects.get_or_create(owner=user, post=post)
            options = [(name, text) for name, text in cast.COMMENTS if by_name[name] != post.owner]
            for name, text in rng.sample(options, rng.randint(1, 3)):
                Comment.objects.create(owner=by_name[name], post=post, content=text)
        for user in people:
            others = [u for u in people if u != user]
            for followed in rng.sample(others, rng.randint(3, 5)):
                Follower.objects.get_or_create(owner=user, followed=followed)
        return people

    def demo_user(self, username, password):
        user, _ = User.objects.get_or_create(
            username=username, defaults={'email': f'{username}@{DEMO_EMAIL_DOMAIN}'}
        )
        if not user.email.endswith(f'@{DEMO_EMAIL_DOMAIN}'):
            # Never take over (or reset the password of) a real person's account
            raise CommandError(f'"{username}" is already a real account. Rename it first.')
        user.set_password(password)
        user.save()
        return user

    def create_houses(self):
        houses = {}
        for name, description in HOUSES.items():
            house, _ = House.objects.get_or_create(name=name)
            if not house.description:
                house.description = description
                house.save()
            houses[name] = house
        return houses

    def create_members(self, houses, password):
        members = []
        for username, display_name, house, bio in MEMBERS:
            user = self.demo_user(username, password)
            profile = user.profile  # created automatically with the user
            profile.display_name = display_name
            profile.bio = bio
            profile.house = houses[house]
            profile.save()
            members.append(user)
        return members

    def create_posts(self, members, photos, rng):
        authors = members[1:]  # the public demo account starts with no posts of its own
        now = timezone.now()
        posts = []
        for index, photo in enumerate(photos):
            title, caption = POSTS[index % len(POSTS)]
            if isinstance(photo, Path):
                self.stdout.write(f'Uploading {photo.name}…')
                image = prepare_photo(photo)
            else:
                image = photo  # already in Cloudinary: just point at it
            post = Post.objects.create(
                owner=authors[index % len(authors)],
                title=title,
                caption=caption,
                image=image,
            )
            # Spread the posts over the last few weeks so the feed has a history
            age = timedelta(hours=index * rng.randint(5, 14), minutes=rng.randint(0, 59))
            Post.objects.filter(pk=post.pk).update(created_at=now - age)
            posts.append(post)
        return posts

    def create_social(self, members, posts, rng):
        for post in posts:
            others = [m for m in members if m != post.owner]
            for user in rng.sample(others, rng.randint(2, len(others))):
                Like.objects.get_or_create(owner=user, post=post)
            for user in rng.sample(others, rng.randint(0, 3)):
                Comment.objects.create(owner=user, post=post, content=rng.choice(COMMENTS))
        for user in members:
            others = [m for m in members if m != user]
            for followed in rng.sample(others, rng.randint(3, 5)):
                Follower.objects.get_or_create(owner=user, followed=followed)
