# Chaupal

Ek chhota social media app — Django + Django REST Framework + JWT ke saath.
Photo post, like, comment, follow/unfollow, private account, stories,
notifications, explore/search, dark-light theme. Website ke template wahi
API use karte hain jo backend deta hai.

## Tech

- Django 5, Django REST Framework, SimpleJWT
- ModelViewSet (CRUD) + `@action` decorator (extra endpoints)
- Django templates + vanilla JS fetch, JWT localStorage me
- SQLite (default), PostgreSQL `DATABASE_URL` se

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

Browser me kholo: http://127.0.0.1:8000/

Demo login: **gautam / demo12345** (priya ka account private hai,
follow request bhej kar test karo)

## Tests

```bash
python manage.py test
```

## API endpoints

| Method | Endpoint | Kaam |
|---|---|---|
| POST | `/api/auth/register/` | Naya account |
| POST | `/api/auth/login/` | JWT access + refresh token |
| POST | `/api/auth/refresh/` | Token refresh |
| GET/PATCH | `/api/profiles/me/` | Apni profile |
| GET | `/api/profiles/?search=` | User search |
| GET | `/api/profiles/<username>/` | Profile + counts + locked flag |
| POST | `/api/profiles/<username>/follow/` | Follow / unfollow / request |
| GET | `/api/profiles/<username>/followers/` | Followers list |
| GET | `/api/profiles/<username>/following/` | Following list |
| GET | `/api/profiles/follow_requests/` | Aayi hui follow requests |
| POST | `/api/profiles/follow-requests/<id>/accept/` | Request accept |
| POST | `/api/profiles/follow-requests/<id>/reject/` | Request reject |
| POST | `/api/profiles/toggle_private/` | Private/public switch |
| GET/POST | `/api/posts/` | Post list / naya post |
| GET | `/api/posts/feed/` | Feed (apne + followed ke post) |
| GET | `/api/posts/explore/` | Explore (public post) |
| GET | `/api/posts/?author=<username>` | Kisi user ke post |
| POST | `/api/posts/<id>/like/` | Like toggle |
| GET | `/api/posts/<id>/liked_by/` | Kisne like kiya |
| POST | `/api/posts/<id>/save/` | Save toggle |
| GET | `/api/posts/saved/` | Saved posts |
| GET/POST | `/api/comments/?post=<id>` | Comments |
| GET/POST | `/api/stories/` | Stories (24 ghante) |
| GET | `/api/notifications/` | Notifications |
| GET | `/api/notifications/unread_count/` | Unread count |
| POST | `/api/notifications/mark_all_read/` | Sab read karo |

## Project structure

```
chaupal/
├── accounts/     # Profile, Follow, register, profile API
├── posts/        # Post, Like, Comment, Story, Notification API
├── templates/    # Pages (data API se aata hai)
├── static/       # CSS + JS (api.js helper)
└── config/       # Settings, urls
```

## Author

**Gautam Yadav** — Python/Django Developer

- Portfolio: https://gautamyadav-portfolio.netlify.app/
- GitHub: https://github.com/GautamNarayanYadav
- LinkedIn: https://in.linkedin.com/in/gautam-yadav-a142681b8
