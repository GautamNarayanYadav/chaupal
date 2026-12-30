# Chaupal

A small social media app built with Django, Django REST Framework and JWT.
Photo posts, likes, comments, follow/unfollow, private accounts, stories,
notifications, explore/search and a dark-light theme. The website templates
use the same API that the backend provides.

## Tech

- Django 5, Django REST Framework, SimpleJWT
- ModelViewSet (CRUD) + `@action` decorator (extra endpoints)
- Django templates + vanilla JS fetch, JWT stored in localStorage
- SQLite (default), PostgreSQL through `DATABASE_URL`

## Local setup

```bash
git clone https://github.com/GautamNarayanYadav/chaupal.git
cd chaupal
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo      # demo users + posts
python manage.py runserver
```

Open in your browser: http://127.0.0.1:8000/

Demo login: **gautam / demo12345** (Priya's account is private — send her a
follow request to test the flow)

## Tests

```bash
python manage.py test
```

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register/` | Create a new account |
| POST | `/api/auth/login/` | JWT access + refresh token |
| POST | `/api/auth/refresh/` | Refresh token |
| GET/PATCH | `/api/profiles/me/` | Your own profile |
| GET | `/api/profiles/?search=` | Search users |
| GET | `/api/profiles/<username>/` | Profile + counts + locked flag |
| POST | `/api/profiles/<username>/follow/` | Follow / unfollow / send request |
| GET | `/api/profiles/<username>/followers/` | Followers list |
| GET | `/api/profiles/<username>/following/` | Following list |
| GET | `/api/profiles/follow_requests/` | Incoming follow requests |
| POST | `/api/profiles/follow-requests/<id>/accept/` | Accept a request |
| POST | `/api/profiles/follow-requests/<id>/reject/` | Reject a request |
| POST | `/api/profiles/toggle_private/` | Private/public switch |
| GET/POST | `/api/posts/` | List posts / create a post |
| GET | `/api/posts/feed/` | Feed (your posts + followed users) |
| GET | `/api/posts/explore/` | Explore (public posts) |
| GET | `/api/posts/?author=<username>` | Posts by a user |
| POST | `/api/posts/<id>/like/` | Like toggle |
| GET | `/api/posts/<id>/liked_by/` | Who liked the post |
| POST | `/api/posts/<id>/save/` | Save toggle |
| GET | `/api/posts/saved/` | Saved posts |
| GET/POST | `/api/comments/?post=<id>` | Comments with nested replies (send `parent` id to reply) |
| GET/POST | `/api/stories/` | Stories (24 hours) |
| GET | `/api/notifications/` | Notifications |
| GET | `/api/notifications/unread_count/` | Unread count |
| POST | `/api/notifications/mark_all_read/` | Mark all as read |

## Project structure

```
chaupal/
├── accounts/     # Profile, Follow, register, profile API
├── posts/        # Post, Like, Comment, Story, Notification API
├── templates/    # Pages (data comes from the API)
├── static/       # CSS + JS (api.js helper)
└── config/       # Settings, urls
```

## Author

**Gautam Yadav** — Python/Django Developer

- Portfolio: https://gautamyadav-portfolio.netlify.app/
- GitHub: https://github.com/GautamNarayanYadav
- LinkedIn: https://in.linkedin.com/in/gautam-yadav-a142681b8
