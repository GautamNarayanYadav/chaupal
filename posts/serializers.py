from rest_framework import serializers

from accounts.serializers import UserMiniSerializer

from .models import Comment, Notification, Post, Story


class PostSerializer(serializers.ModelSerializer):
    author = UserMiniSerializer(read_only=True)
    likes_count = serializers.SerializerMethodField()
    comments_count = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    is_saved = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            'id',
            'author',
            'image',
            'caption',
            'created_at',
            'likes_count',
            'comments_count',
            'is_liked',
            'is_saved',
        ]

    def get_likes_count(self, post):
        return post.likes.count()

    def get_comments_count(self, post):
        return post.comments.count()

    def _mine(self, related):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return related.filter(user=request.user).exists()

    def get_is_liked(self, post):
        return self._mine(post.likes)

    def get_is_saved(self, post):
        return self._mine(post.saved_by)


class PostWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ['id', 'image', 'caption']

    def validate(self, attrs):
        image = attrs.get('image', getattr(self.instance, 'image', None))
        caption = attrs.get('caption', getattr(self.instance, 'caption', ''))
        if not image and not (caption or '').strip():
            raise serializers.ValidationError('Add a photo or write something.')
        return attrs


class CommentSerializer(serializers.ModelSerializer):
    author = UserMiniSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'post', 'author', 'body', 'created_at']
        read_only_fields = ['author']


class StorySerializer(serializers.ModelSerializer):
    author = UserMiniSerializer(read_only=True)

    class Meta:
        model = Story
        fields = ['id', 'author', 'image', 'text', 'created_at']
        read_only_fields = ['author']


class NotificationSerializer(serializers.ModelSerializer):
    actor = UserMiniSerializer(read_only=True)

    class Meta:
        model = Notification
        fields = ['id', 'actor', 'type', 'post', 'is_read', 'created_at']
