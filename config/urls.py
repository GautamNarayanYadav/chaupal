from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from accounts.views import ProfileViewSet, RegisterView
from posts.views import (
    CommentViewSet,
    NotificationViewSet,
    PostViewSet,
    StoryViewSet,
)

router = DefaultRouter()
router.register('profiles', ProfileViewSet, basename='profile')
router.register('posts', PostViewSet, basename='post')
router.register('comments', CommentViewSet, basename='comment')
router.register('stories', StoryViewSet, basename='story')
router.register('notifications', NotificationViewSet, basename='notification')


def page(template):
    return TemplateView.as_view(template_name=template)


urlpatterns = [
    path('admin/', admin.site.urls),
    # Pages (templates are only a shell; data comes from the API)
    path('', page('feed.html'), name='feed'),
    path('login/', page('login.html'), name='login'),
    path('register/', page('register.html'), name='register-page'),
    path('explore/', page('explore.html'), name='explore'),
    path('create/', page('create.html'), name='create'),
    path('notifications/', page('notifications.html'), name='notifications-page'),
    path('profile/<str:username>/', page('profile.html'), name='profile-page'),
    path('post/<int:pk>/', page('post_detail.html'), name='post-detail-page'),
    # API
    path('api/', include(router.urls)),
    path('api/auth/register/', RegisterView.as_view(), name='api-register'),
    path('api/auth/login/', TokenObtainPairView.as_view(), name='api-login'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='api-refresh'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
