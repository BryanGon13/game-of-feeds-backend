from django.db.models import Count
from rest_framework import generics, filters
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django_filters.rest_framework import DjangoFilterBackend
from game_of_feeds_backend.permissions import IsOwnerOrReadOnly
from .models import House, Profile
from .serializers import HouseSerializer, ProfileSerializer


class HouseList(generics.ListAPIView):
    """
    List the houses with how many members and posts each one has.
    """
    queryset = House.objects.annotate(
        members_count=Count('members', distinct=True),
        posts_count=Count('members__owner__posts', distinct=True),
    ).order_by('name')
    serializer_class = HouseSerializer


class ProfileList(generics.ListAPIView):
    """
    List all profiles.
    No create view as profile creation is handled by django signals.
    """
    queryset = Profile.objects.annotate(
        posts_count = Count('owner__posts', distinct=True),
        followers_count = Count('owner__followed', distinct=True),
        following_count = Count('owner__following', distinct=True)
    ).order_by('-created_at')
    serializer_class = ProfileSerializer
    filter_backends = [
        filters.OrderingFilter,
        DjangoFilterBackend,
    ]

    filterset_fields = [
        'owner__following__followed__profile',
        'owner__followed__owner__profile',
    ]

    ordering_fields = [
        'posts_count',
        'followers_count',
        'following_count',
        'owner__following__created_at',
        'owner__followed__created_at',
    ]


class ProfileDetail(generics.RetrieveUpdateAPIView):
    """
    Retrieve or update a profile if you're the owner.
    """
    permission_classes = [IsOwnerOrReadOnly]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    queryset = Profile.objects.annotate(
        posts_count = Count('owner__posts', distinct=True),
        followers_count = Count('owner__followed', distinct=True),
        following_count = Count('owner__following', distinct=True)
    ).order_by('-created_at')
    serializer_class = ProfileSerializer