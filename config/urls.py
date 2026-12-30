from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView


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
    # API (each app keeps its own urls.py)
    path('api/', include('accounts.urls')),
    path('api/', include('posts.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
