from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import Follow, Profile
from posts.models import Post, Story

USERS = [
    ("gautam", "Gautam Yadav", "Python/Django developer | Madhubani", False),
    ("priya", "Priya Sharma", "Chai aur code", True),
    ("rohit", "Rohit Kumar", "Cricket lover", False),
    ("anjali", "Anjali Kumari", "Gaon ki hawa, sheher ke sapne", False),
]

POSTS = [
    ("gautam", "Aaj Django me naya project shuru kiya. Chaupal ban raha hai!"),
    ("rohit", "Subah ki sair, nadi kinare. Din ban gaya."),
    ("anjali", "Maa ke haath ka khana, isse best kuch nahi."),
    ("priya", "Private account se pehla post, sirf doston ke liye."),
    ("gautam", "API pehle, template baad me. Yahi sahi tareeka hai."),
]


class Command(BaseCommand):
    help = "Demo users aur posts banata hai (password sabka demo12345)"

    def handle(self, *args, **options):
        users = {}
        for username, name, bio, private in USERS:
            user, created = User.objects.get_or_create(
                username=username, defaults={"first_name": name}
            )
            if created:
                user.set_password("demo12345")
                user.save()
            Profile.objects.update_or_create(
                user=user, defaults={"bio": bio, "is_private": private}
            )
            users[username] = user

        for username, caption in POSTS:
            Post.objects.get_or_create(author=users[username], caption=caption)

        Follow.objects.get_or_create(
            follower=users["gautam"], following=users["rohit"],
            defaults={"status": Follow.ACCEPTED},
        )
        Follow.objects.get_or_create(
            follower=users["rohit"], following=users["gautam"],
            defaults={"status": Follow.ACCEPTED},
        )
        Story.objects.get_or_create(
            author=users["gautam"], text="Chaupal live hai!"
        )
        self.stdout.write(self.style.SUCCESS(
            "Demo data taiyaar. Login: gautam / demo12345"
        ))
