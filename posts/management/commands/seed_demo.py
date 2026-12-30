from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.choices import FOLLOW_ACCEPTED
from accounts.models import Follow, Profile
from posts.models import Post, Story

USERS = [
    ('gautam', 'Gautam Yadav', 'Python/Django developer | Madhubani', False),
    ('priya', 'Priya Sharma', 'Tea and code', True),
    ('rohit', 'Rohit Kumar', 'Cricket lover', False),
    ('anjali', 'Anjali Kumari', 'Village air, city dreams', False),
]

POSTS = [
    ('gautam', 'Started a new Django project today. Chaupal is coming up!'),
    ('rohit', 'A morning walk by the river. What a start to the day.'),
    ('anjali', 'Nothing beats a home-cooked meal by Mom.'),
    ('priya', 'First post from my private account, for friends only.'),
    ('gautam', 'API first, templates later. That is the right way.'),
]


class Command(BaseCommand):
    help = 'Create demo users and posts (password for all: demo12345)'

    def handle(self, *args, **options):
        users = {}
        for username, name, bio, private in USERS:
            user, created = User.objects.get_or_create(username=username, defaults={'first_name': name})
            if created:
                user.set_password('demo12345')
                user.save()
            Profile.objects.update_or_create(user=user, defaults={'bio': bio, 'is_private': private})
            users[username] = user

        for username, caption in POSTS:
            Post.objects.get_or_create(author=users[username], caption=caption)

        Follow.objects.get_or_create(
            follower=users['gautam'],
            following=users['rohit'],
            defaults={'status': FOLLOW_ACCEPTED},
        )
        Follow.objects.get_or_create(
            follower=users['rohit'],
            following=users['gautam'],
            defaults={'status': FOLLOW_ACCEPTED},
        )
        Story.objects.get_or_create(author=users['gautam'], text='Chaupal is live!')
        self.stdout.write(self.style.SUCCESS('Demo data is ready. Login: gautam / demo12345'))
