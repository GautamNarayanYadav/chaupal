from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CommentViewSet, NotificationViewSet, PostViewSet, StoryViewSet

router = DefaultRouter()
router.register('posts', PostViewSet, basename='post')
router.register('comments', CommentViewSet, basename='comment')
router.register('stories', StoryViewSet, basename='story')
router.register('notifications', NotificationViewSet, basename='notification')

urlpatterns = [
    path('', include(router.urls)),
]
