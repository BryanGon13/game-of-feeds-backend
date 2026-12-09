from dj_rest_auth.serializers import UserDetailsSerializer
from rest_framework import serializers
from cloudinary import CloudinaryImage


class CurrentUserSerializer(UserDetailsSerializer):
    profile_id = serializers.ReadOnlyField(source='profile.id')
    profile_image = serializers.SerializerMethodField()

    def get_profile_image(self, obj):
        default_url = 'https://res.cloudinary.com/dctqmaht5/image/upload/v1752109202/default_profile_idzhze.jpg'
        image = obj.profile.profile_image
        stored = str(image) if image else ''
        if not stored or stored in (
            'default_profile_idzhze',
            'game_of_feeds/default_profile_idzhze',
        ):
            return default_url
        # Right after sign-up the profile holds a plain string (the
        # Cloudinary public id), not an image object, so it has no .url
        if isinstance(image, str):
            return CloudinaryImage(image).build_url(secure=True)
        return image.url.replace('http://', 'https://', 1)

    class Meta(UserDetailsSerializer.Meta):
        fields = UserDetailsSerializer.Meta.fields + (
            'profile_id', 'profile_image'
        )