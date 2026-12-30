from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.models import Follow, Profile

from .models import Notification, Post, Story


def make_user(username, private=False):
    user = User.objects.create_user(username=username, password="demo12345")
    Profile.objects.create(user=user, is_private=private)
    return user


class ChaupalTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.gautam = make_user("gautam")
        self.rohit = make_user("rohit")
        self.priya = make_user("priya", private=True)

    def login(self, username):
        res = self.client.post(
            "/api/auth/login/",
            {"username": username, "password": "demo12345"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + res.data["access"])
        return res

    def test_register_creates_profile(self):
        res = self.client.post(
            "/api/auth/register/",
            {"username": "naya", "password": "demo12345"},
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        self.assertTrue(Profile.objects.filter(user__username="naya").exists())

    def test_login_gives_jwt(self):
        res = self.login("gautam")
        self.assertEqual(res.status_code, 200)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)

    def test_me_endpoint(self):
        self.login("gautam")
        res = self.client.get("/api/profiles/me/")
        self.assertEqual(res.data["username"], "gautam")

    def test_post_create_needs_login(self):
        res = self.client.post("/api/posts/", {"caption": "hi"}, format="json")
        self.assertEqual(res.status_code, 401)

    def test_post_create_and_list(self):
        self.login("gautam")
        res = self.client.post(
            "/api/posts/", {"caption": "Pehla post"}, format="json"
        )
        self.assertEqual(res.status_code, 201)
        res = self.client.get("/api/posts/")
        self.assertEqual(res.data["count"], 1)

    def test_cannot_edit_others_post(self):
        post = Post.objects.create(author=self.rohit, caption="rohit ka")
        self.login("gautam")
        res = self.client.patch(
            f"/api/posts/{post.id}/", {"caption": "badla"}, format="json"
        )
        self.assertEqual(res.status_code, 403)

    def test_like_toggle_and_notification(self):
        post = Post.objects.create(author=self.rohit, caption="photo")
        self.login("gautam")
        res = self.client.post(f"/api/posts/{post.id}/like/")
        self.assertTrue(res.data["liked"])
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.rohit, type=Notification.LIKE
            ).exists()
        )
        res = self.client.post(f"/api/posts/{post.id}/like/")
        self.assertFalse(res.data["liked"])

    def test_comment_creates_notification(self):
        post = Post.objects.create(author=self.rohit, caption="photo")
        self.login("gautam")
        res = self.client.post(
            "/api/comments/", {"post": post.id, "body": "Badhiya!"}, format="json"
        )
        self.assertEqual(res.status_code, 201)
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.rohit, type=Notification.COMMENT
            ).exists()
        )

    def test_follow_public_account(self):
        self.login("gautam")
        res = self.client.post("/api/profiles/rohit/follow/")
        self.assertTrue(res.data["following"])
        res = self.client.post("/api/profiles/rohit/follow/")
        self.assertFalse(res.data["following"])

    def test_follow_private_goes_to_request(self):
        self.login("gautam")
        res = self.client.post("/api/profiles/priya/follow/")
        self.assertTrue(res.data["requested"])
        self.assertFalse(res.data["following"])

    def test_private_posts_hidden_from_non_follower(self):
        Post.objects.create(author=self.priya, caption="secret")
        self.login("gautam")
        res = self.client.get("/api/posts/?author=priya")
        self.assertEqual(res.data["count"], 0)

    def test_accept_request_shows_private_posts(self):
        Post.objects.create(author=self.priya, caption="secret")
        follow = Follow.objects.create(
            follower=self.gautam, following=self.priya, status=Follow.PENDING
        )
        self.login("priya")
        res = self.client.post(
            f"/api/profiles/follow-requests/{follow.id}/accept/"
        )
        self.assertEqual(res.status_code, 200)
        self.login("gautam")
        res = self.client.get("/api/posts/?author=priya")
        self.assertEqual(res.data["count"], 1)

    def test_feed_only_followed_and_own(self):
        Post.objects.create(author=self.rohit, caption="rohit")
        Post.objects.create(author=self.priya, caption="priya")
        Follow.objects.create(
            follower=self.gautam, following=self.rohit, status=Follow.ACCEPTED
        )
        self.login("gautam")
        res = self.client.get("/api/posts/feed/")
        captions = [p["caption"] for p in res.data["results"]]
        self.assertEqual(captions, ["rohit"])

    def test_save_toggle_and_saved_list(self):
        post = Post.objects.create(author=self.rohit, caption="save karo")
        self.login("gautam")
        res = self.client.post(f"/api/posts/{post.id}/save/")
        self.assertTrue(res.data["saved"])
        res = self.client.get("/api/posts/saved/")
        self.assertEqual(res.data["count"], 1)

    def test_old_story_not_shown(self):
        story = Story.objects.create(author=self.rohit, text="purani")
        Story.objects.filter(id=story.id).update(
            created_at=timezone.now() - timedelta(hours=25)
        )
        Story.objects.create(author=self.rohit, text="nayi")
        self.login("gautam")
        res = self.client.get("/api/stories/")
        texts = [s["text"] for s in res.data["results"]]
        self.assertEqual(texts, ["nayi"])

    def test_profile_counts_and_locked(self):
        Post.objects.create(author=self.priya, caption="x")
        self.login("gautam")
        res = self.client.get("/api/profiles/priya/")
        self.assertEqual(res.data["posts_count"], 1)
        self.assertTrue(res.data["is_locked"])

    def test_toggle_private_accepts_pending(self):
        Follow.objects.create(
            follower=self.gautam, following=self.priya, status=Follow.PENDING
        )
        self.login("priya")
        res = self.client.post("/api/profiles/toggle_private/")
        self.assertFalse(res.data["is_private"])
        self.assertTrue(
            Follow.objects.filter(
                follower=self.gautam, status=Follow.ACCEPTED
            ).exists()
        )

    def test_unread_count_and_mark_all_read(self):
        Notification.objects.create(
            recipient=self.gautam, actor=self.rohit, type=Notification.FOLLOW
        )
        self.login("gautam")
        res = self.client.get("/api/notifications/unread_count/")
        self.assertEqual(res.data["count"], 1)
        self.client.post("/api/notifications/mark_all_read/")
        res = self.client.get("/api/notifications/unread_count/")
        self.assertEqual(res.data["count"], 0)
