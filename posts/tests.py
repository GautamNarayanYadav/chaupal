from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.choices import FOLLOW_ACCEPTED, FOLLOW_PENDING
from accounts.models import Follow, Profile

from .choices import NOTIFICATION_COMMENT, NOTIFICATION_FOLLOW, NOTIFICATION_LIKE, NOTIFICATION_REPLY
from .models import Comment, Notification, Post, Story


def make_user(username, private=False):
    user = User.objects.create_user(username=username, password='demo12345')
    Profile.objects.create(user=user, is_private=private)
    return user


class ChaupalTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.gautam = make_user('gautam')
        self.rohit = make_user('rohit')
        self.priya = make_user('priya', private=True)

    def login(self, username):
        res = self.client.post(
            '/api/auth/login/',
            {'username': username, 'password': 'demo12345'},
            format='json',
        )
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + res.data['access'])
        return res

    def test_register_creates_profile(self):
        res = self.client.post(
            '/api/auth/register/',
            {'username': 'newuser', 'password': 'demo12345'},
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        self.assertTrue(Profile.objects.filter(user__username='newuser').exists())

    def test_login_gives_jwt(self):
        res = self.login('gautam')
        self.assertEqual(res.status_code, 200)
        self.assertIn('access', res.data)
        self.assertIn('refresh', res.data)

    def test_me_endpoint(self):
        self.login('gautam')
        res = self.client.get('/api/profiles/me/')
        self.assertEqual(res.data['username'], 'gautam')

    def test_post_create_needs_login(self):
        res = self.client.post('/api/posts/', {'caption': 'hi'}, format='json')
        self.assertEqual(res.status_code, 401)

    def test_post_create_and_list(self):
        self.login('gautam')
        res = self.client.post('/api/posts/', {'caption': 'First post'}, format='json')
        self.assertEqual(res.status_code, 201)
        res = self.client.get('/api/posts/')
        self.assertEqual(res.data['count'], 1)

    def test_text_only_post_without_photo(self):
        self.login('gautam')
        res = self.client.post('/api/posts/', {'caption': 'Only text, no photo'}, format='json')
        self.assertEqual(res.status_code, 201)
        self.assertFalse(res.data['image'])
        self.assertEqual(res.data['caption'], 'Only text, no photo')

    def test_empty_post_is_rejected(self):
        self.login('gautam')
        res = self.client.post('/api/posts/', {'caption': '   '}, format='json')
        self.assertEqual(res.status_code, 400)
        self.assertEqual(Post.objects.count(), 0)

    def test_author_posts_list_for_more_posts(self):
        Post.objects.create(author=self.rohit, caption='first')
        Post.objects.create(author=self.rohit, caption='second')
        Post.objects.create(author=self.gautam, caption='mine')
        self.login('gautam')
        res = self.client.get('/api/posts/?author=rohit')
        captions = [p['caption'] for p in res.data['results']]
        self.assertEqual(sorted(captions), ['first', 'second'])

    def test_cannot_edit_others_post(self):
        post = Post.objects.create(author=self.rohit, caption='rohit post')
        self.login('gautam')
        res = self.client.patch(f'/api/posts/{post.id}/', {'caption': 'changed'}, format='json')
        self.assertEqual(res.status_code, 403)

    def test_like_toggle_and_notification(self):
        post = Post.objects.create(author=self.rohit, caption='photo')
        self.login('gautam')
        res = self.client.post(f'/api/posts/{post.id}/like/')
        self.assertTrue(res.data['liked'])
        self.assertTrue(Notification.objects.filter(recipient=self.rohit, type=NOTIFICATION_LIKE).exists())
        res = self.client.post(f'/api/posts/{post.id}/like/')
        self.assertFalse(res.data['liked'])

    def test_comment_creates_notification(self):
        post = Post.objects.create(author=self.rohit, caption='photo')
        self.login('gautam')
        res = self.client.post('/api/comments/', {'post': post.id, 'body': 'Great!'}, format='json')
        self.assertEqual(res.status_code, 201)
        self.assertTrue(Notification.objects.filter(recipient=self.rohit, type=NOTIFICATION_COMMENT).exists())

    def test_follow_public_account(self):
        self.login('gautam')
        res = self.client.post('/api/profiles/rohit/follow/')
        self.assertTrue(res.data['following'])
        res = self.client.post('/api/profiles/rohit/follow/')
        self.assertFalse(res.data['following'])

    def test_follow_private_goes_to_request(self):
        self.login('gautam')
        res = self.client.post('/api/profiles/priya/follow/')
        self.assertTrue(res.data['requested'])
        self.assertFalse(res.data['following'])

    def test_private_posts_hidden_from_non_follower(self):
        Post.objects.create(author=self.priya, caption='secret')
        self.login('gautam')
        res = self.client.get('/api/posts/?author=priya')
        self.assertEqual(res.data['count'], 0)

    def test_accept_request_shows_private_posts(self):
        Post.objects.create(author=self.priya, caption='secret')
        follow = Follow.objects.create(follower=self.gautam, following=self.priya, status=FOLLOW_PENDING)
        self.login('priya')
        res = self.client.post(f'/api/profiles/follow-requests/{follow.id}/accept/')
        self.assertEqual(res.status_code, 200)
        self.login('gautam')
        res = self.client.get('/api/posts/?author=priya')
        self.assertEqual(res.data['count'], 1)

    def test_feed_only_followed_and_own(self):
        Post.objects.create(author=self.rohit, caption='rohit')
        Post.objects.create(author=self.priya, caption='priya')
        Follow.objects.create(follower=self.gautam, following=self.rohit, status=FOLLOW_ACCEPTED)
        self.login('gautam')
        res = self.client.get('/api/posts/feed/')
        captions = [p['caption'] for p in res.data['results']]
        self.assertEqual(captions, ['rohit'])

    def test_save_toggle_and_saved_list(self):
        post = Post.objects.create(author=self.rohit, caption='save this')
        self.login('gautam')
        res = self.client.post(f'/api/posts/{post.id}/save/')
        self.assertTrue(res.data['saved'])
        res = self.client.get('/api/posts/saved/')
        self.assertEqual(res.data['count'], 1)

    def test_old_story_not_shown(self):
        story = Story.objects.create(author=self.rohit, text='old story')
        Story.objects.filter(id=story.id).update(created_at=timezone.now() - timedelta(hours=25))
        Story.objects.create(author=self.rohit, text='new story')
        self.login('gautam')
        res = self.client.get('/api/stories/')
        texts = [s['text'] for s in res.data['results']]
        self.assertEqual(texts, ['new story'])

    def test_profile_counts_and_locked(self):
        Post.objects.create(author=self.priya, caption='x')
        self.login('gautam')
        res = self.client.get('/api/profiles/priya/')
        self.assertEqual(res.data['posts_count'], 1)
        self.assertTrue(res.data['is_locked'])

    def test_toggle_private_accepts_pending(self):
        Follow.objects.create(follower=self.gautam, following=self.priya, status=FOLLOW_PENDING)
        self.login('priya')
        res = self.client.post('/api/profiles/toggle_private/')
        self.assertFalse(res.data['is_private'])
        self.assertTrue(Follow.objects.filter(follower=self.gautam, status=FOLLOW_ACCEPTED).exists())

    def test_unread_count_and_mark_all_read(self):
        Notification.objects.create(recipient=self.gautam, actor=self.rohit, type=NOTIFICATION_FOLLOW)
        self.login('gautam')
        res = self.client.get('/api/notifications/unread_count/')
        self.assertEqual(res.data['count'], 1)
        self.client.post('/api/notifications/mark_all_read/')
        res = self.client.get('/api/notifications/unread_count/')
        self.assertEqual(res.data['count'], 0)

    def test_reply_nested_in_list_and_notifies_parent_author(self):
        post = Post.objects.create(author=self.gautam, caption='photo')
        parent = Comment.objects.create(post=post, author=self.rohit, body='Nice view')
        self.login('gautam')
        res = self.client.post(
            '/api/comments/',
            {'post': post.id, 'parent': parent.id, 'body': '@rohit thanks!'},
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data['parent'], parent.id)
        self.assertTrue(
            Notification.objects.filter(recipient=self.rohit, type=NOTIFICATION_REPLY).exists()
        )
        res = self.client.get(f'/api/comments/?post={post.id}')
        self.assertEqual(res.data['count'], 1)
        top = res.data['results'][0]
        self.assertEqual(top['id'], parent.id)
        self.assertEqual(len(top['replies']), 1)
        self.assertEqual(top['replies'][0]['body'], '@rohit thanks!')

    def test_reply_parent_from_other_post_is_rejected(self):
        post = Post.objects.create(author=self.rohit, caption='one')
        other = Post.objects.create(author=self.rohit, caption='two')
        parent = Comment.objects.create(post=other, author=self.rohit, body='elsewhere')
        self.login('gautam')
        res = self.client.post(
            '/api/comments/',
            {'post': post.id, 'parent': parent.id, 'body': 'wrong thread'},
            format='json',
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(Comment.objects.filter(body='wrong thread').count(), 0)

    def test_reply_to_reply_attaches_to_top_comment(self):
        post = Post.objects.create(author=self.rohit, caption='photo')
        parent = Comment.objects.create(post=post, author=self.rohit, body='top')
        reply = Comment.objects.create(post=post, author=self.gautam, parent=parent, body='first')
        self.login('rohit')
        res = self.client.post(
            '/api/comments/',
            {'post': post.id, 'parent': reply.id, 'body': 'second'},
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data['parent'], parent.id)
        res = self.client.get(f'/api/comments/?post={post.id}')
        self.assertEqual(len(res.data['results'][0]['replies']), 2)

    def test_delete_own_reply(self):
        post = Post.objects.create(author=self.rohit, caption='photo')
        parent = Comment.objects.create(post=post, author=self.rohit, body='top')
        self.login('gautam')
        res = self.client.post(
            '/api/comments/',
            {'post': post.id, 'parent': parent.id, 'body': 'my reply'},
            format='json',
        )
        reply_id = res.data['id']
        self.login('rohit')
        res = self.client.delete(f'/api/comments/{reply_id}/')
        self.assertEqual(res.status_code, 403)
        self.login('gautam')
        res = self.client.delete(f'/api/comments/{reply_id}/')
        self.assertEqual(res.status_code, 204)
        self.assertFalse(Comment.objects.filter(id=reply_id).exists())
