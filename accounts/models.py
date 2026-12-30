from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    bio = models.CharField(max_length=200, blank=True)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    is_private = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username


class Follow(models.Model):
    ACCEPTED = "accepted"
    PENDING = "pending"
    STATUS_CHOICES = [(ACCEPTED, "Accepted"), (PENDING, "Pending")]

    follower = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="following_set"
    )
    following = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="follower_set"
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=ACCEPTED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("follower", "following")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.follower} -> {self.following} ({self.status})"


def can_view(user, target):
    """Private account sirf khud ko aur accepted followers ko dikhta hai."""
    if not target.profile.is_private:
        return True
    if not user.is_authenticated:
        return False
    if user == target:
        return True
    return Follow.objects.filter(
        follower=user, following=target, status=Follow.ACCEPTED
    ).exists()
