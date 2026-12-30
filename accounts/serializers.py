from django.contrib.auth.models import User
from rest_framework import serializers

from .choices import FOLLOW_ACCEPTED, FOLLOW_PENDING
from .helpers import can_view
from .models import Follow, Profile


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        Profile.objects.create(user=user)
        return user


class UserMiniSerializer(serializers.ModelSerializer):
    avatar = serializers.ImageField(source='profile.avatar', read_only=True)
    is_private = serializers.BooleanField(source='profile.is_private', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'avatar', 'is_private']


class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    posts_count = serializers.SerializerMethodField()
    followers_count = serializers.SerializerMethodField()
    following_count = serializers.SerializerMethodField()
    is_following = serializers.SerializerMethodField()
    is_requested = serializers.SerializerMethodField()
    is_locked = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = [
            'id',
            'username',
            'first_name',
            'bio',
            'avatar',
            'is_private',
            'posts_count',
            'followers_count',
            'following_count',
            'is_following',
            'is_requested',
            'is_locked',
        ]

    def _follow(self, profile, status):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return Follow.objects.filter(follower=request.user, following=profile.user, status=status).exists()

    def get_posts_count(self, profile):
        return profile.user.posts.count()

    def get_followers_count(self, profile):
        return Follow.objects.filter(following=profile.user, status=FOLLOW_ACCEPTED).count()

    def get_following_count(self, profile):
        return Follow.objects.filter(follower=profile.user, status=FOLLOW_ACCEPTED).count()

    def get_is_following(self, profile):
        return self._follow(profile, FOLLOW_ACCEPTED)

    def get_is_requested(self, profile):
        return self._follow(profile, FOLLOW_PENDING)

    def get_is_locked(self, profile):
        request = self.context.get('request')
        user = request.user if request else None
        from django.contrib.auth.models import AnonymousUser

        return not can_view(user or AnonymousUser(), profile.user)


class FollowSerializer(serializers.ModelSerializer):
    follower = UserMiniSerializer(read_only=True)
    following = UserMiniSerializer(read_only=True)

    class Meta:
        model = Follow
        fields = ['id', 'follower', 'following', 'status', 'created_at']
