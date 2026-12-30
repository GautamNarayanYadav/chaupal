from django.db.models import Q

from accounts.choices import FOLLOW_ACCEPTED
from accounts.models import Follow

from .models import Notification, Post


def notify(recipient, actor, type, post=None):
    if recipient == actor:
        return
    Notification.objects.create(recipient=recipient, actor=actor, type=type, post=post)


def visible_posts(user):
    '''Public posts, your own posts, and posts from private accounts you follow.'''
    public = Q(author__profile__is_private=False)
    if not user.is_authenticated:
        return Post.objects.filter(public)
    followed = Follow.objects.filter(follower=user, status=FOLLOW_ACCEPTED).values_list(
        'following_id', flat=True
    )
    return Post.objects.filter(public | Q(author=user) | Q(author_id__in=followed))
