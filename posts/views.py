from datetime import timedelta

from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from accounts.models import Follow, can_view
from accounts.serializers import UserMiniSerializer

from .models import Comment, Like, Notification, Post, SavedPost, Story, notify
from .permissions import IsAuthorOrReadOnly
from .serializers import (
    CommentSerializer,
    NotificationSerializer,
    PostSerializer,
    PostWriteSerializer,
    StorySerializer,
)


def visible_posts(user):
    """Public posts + apne + accepted-follow wale private accounts ke posts."""
    public = Q(author__profile__is_private=False)
    if not user.is_authenticated:
        return Post.objects.filter(public)
    followed = Follow.objects.filter(
        follower=user, status=Follow.ACCEPTED
    ).values_list("following_id", flat=True)
    return Post.objects.filter(
        public | Q(author=user) | Q(author_id__in=followed)
    )


class PostViewSet(viewsets.ModelViewSet):
    search_fields = ["caption", "author__username"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        qs = visible_posts(self.request.user).select_related(
            "author__profile"
        ).prefetch_related("likes", "comments", "saved_by")
        author = self.request.query_params.get("author")
        if author:
            qs = qs.filter(author__username=author)
        return qs.distinct()

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return PostWriteSerializer
        return PostSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve", "explore", "liked_by"):
            return [AllowAny()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsAuthenticated(), IsAuthorOrReadOnly()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(detail=False, methods=["get"])
    def feed(self, request):
        followed = Follow.objects.filter(
            follower=request.user, status=Follow.ACCEPTED
        ).values_list("following_id", flat=True)
        posts = Post.objects.filter(
            Q(author=request.user) | Q(author_id__in=followed)
        ).select_related("author__profile")
        page = self.paginate_queryset(posts)
        return self.get_paginated_response(
            PostSerializer(page, many=True, context={"request": request}).data
        )

    @action(detail=False, methods=["get"])
    def explore(self, request):
        posts = Post.objects.filter(
            author__profile__is_private=False
        ).select_related("author__profile")
        if request.user.is_authenticated:
            posts = posts.exclude(author=request.user)
        page = self.paginate_queryset(posts)
        return self.get_paginated_response(
            PostSerializer(page, many=True, context={"request": request}).data
        )

    @action(detail=True, methods=["post"])
    def like(self, request, pk=None):
        post = self.get_object()
        like, created = Like.objects.get_or_create(post=post, user=request.user)
        if not created:
            like.delete()
            return Response({"liked": False, "likes_count": post.likes.count()})
        notify(post.author, request.user, Notification.LIKE, post)
        return Response({"liked": True, "likes_count": post.likes.count()})

    @action(detail=True, methods=["get"])
    def liked_by(self, request, pk=None):
        post = self.get_object()
        users = [like.user for like in post.likes.select_related("user__profile")]
        return Response(UserMiniSerializer(users, many=True).data)

    @action(detail=True, methods=["post"])
    def save(self, request, pk=None):
        post = self.get_object()
        saved, created = SavedPost.objects.get_or_create(
            post=post, user=request.user
        )
        if not created:
            saved.delete()
            return Response({"saved": False})
        return Response({"saved": True})

    @action(detail=False, methods=["get"])
    def saved(self, request):
        posts = Post.objects.filter(saved_by__user=request.user)
        page = self.paginate_queryset(posts)
        return self.get_paginated_response(
            PostSerializer(page, many=True, context={"request": request}).data
        )


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer

    def get_queryset(self):
        qs = Comment.objects.select_related("author__profile", "post")
        post_id = self.request.query_params.get("post")
        if post_id:
            qs = qs.filter(post_id=post_id)
        return qs

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsAuthenticated(), IsAuthorOrReadOnly()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        post = serializer.validated_data["post"]
        if not can_view(self.request.user, post.author):
            raise PermissionDenied("Ye account private hai.")
        comment = serializer.save(author=self.request.user)
        notify(post.author, self.request.user, Notification.COMMENT, post)
        return comment


class StoryViewSet(viewsets.ModelViewSet):
    serializer_class = StorySerializer

    def get_queryset(self):
        since = timezone.now() - timedelta(hours=24)
        qs = Story.objects.filter(created_at__gt=since).select_related(
            "author__profile"
        )
        user = self.request.user
        if not user.is_authenticated:
            return qs.filter(author__profile__is_private=False)
        followed = Follow.objects.filter(
            follower=user, status=Follow.ACCEPTED
        ).values_list("following_id", flat=True)
        return qs.filter(
            Q(author__profile__is_private=False)
            | Q(author=user)
            | Q(author_id__in=followed)
        ).distinct()

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        if self.action in ("update", "partial_update", "destroy"):
            return [IsAuthenticated(), IsAuthorOrReadOnly()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(
            recipient=self.request.user
        ).select_related("actor__profile", "post")

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        note = self.get_object()
        note.is_read = True
        note.save()
        return Response({"is_read": True})

    @action(detail=False, methods=["post"])
    def mark_all_read(self, request):
        self.get_queryset().update(is_read=True)
        return Response({"detail": "Sab read ho gaya."})

    @action(detail=False, methods=["get"])
    def unread_count(self, request):
        return Response({"count": self.get_queryset().filter(is_read=False).count()})
