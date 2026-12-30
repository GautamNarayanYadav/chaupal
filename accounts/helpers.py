from .choices import FOLLOW_ACCEPTED
from .models import Follow


def can_view(user, target):
    '''A private account is visible only to its owner and accepted followers.'''
    if not target.profile.is_private:
        return True
    if not user.is_authenticated:
        return False
    if user == target:
        return True
    return Follow.objects.filter(follower=user, following=target, status=FOLLOW_ACCEPTED).exists()
