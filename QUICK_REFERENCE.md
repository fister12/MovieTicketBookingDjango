# Quick Reference Guide

## Starting the Server

```bash
# Activate virtual environment (Windows)
.\venv\Scripts\Activate.ps1

# Run server
python manage.py runserver
```

Server will be available at: http://127.0.0.1:8000/

## Key URLs

- **Swagger Documentation**: http://127.0.0.1:8000/swagger/
- **Admin Panel**: http://127.0.0.1:8000/admin/
- **API Root**: http://127.0.0.1:8000/

## API Quick Reference

### 1. Register User
```bash
POST /signup/
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "testpass123",
  "password_confirm": "testpass123"
}
```

### 2. Login
```bash
POST /login/
{
  "username": "testuser",
  "password": "testpass123"
}
```
Returns: `{"access": "...", "refresh": "..."}`

### 3. List Movies
```bash
GET /movies/
```

### 4. List Shows for Movie
```bash
GET /movies/1/shows/
```

### 5. Book a Seat
```bash
POST /shows/1/book/
Authorization: Bearer YOUR_ACCESS_TOKEN
{
  "seat_number": 5
}
```

### 6. View My Bookings
```bash
GET /my-bookings/
Authorization: Bearer YOUR_ACCESS_TOKEN
```

### 7. Cancel Booking
```bash
POST /bookings/1/cancel/
Authorization: Bearer YOUR_ACCESS_TOKEN
```

## Adding Test Data via Django Shell

```bash
python manage.py shell
```

```python
from bookings.models import Movie, Show
from django.utils import timezone
from datetime import timedelta

# Create movies
movie1 = Movie.objects.create(title="Inception", duration_minutes=148)
movie2 = Movie.objects.create(title="The Matrix", duration_minutes=136)

# Create shows
Show.objects.create(
    movie=movie1,
    screen_name="Screen 1",
    date_time=timezone.now() + timedelta(days=1),
    total_seats=50
)

Show.objects.create(
    movie=movie1,
    screen_name="Screen 2",
    date_time=timezone.now() + timedelta(days=1, hours=3),
    total_seats=75
)

Show.objects.create(
    movie=movie2,
    screen_name="Screen 1",
    date_time=timezone.now() + timedelta(days=2),
    total_seats=100
)
```

## Running Tests

```bash
python manage.py test bookings
```

## Creating Admin User

```bash
python manage.py createsuperuser
```

## Common Management Commands

```bash
# Make migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run tests
python manage.py test

# Check for issues
python manage.py check

# Collect static files (for production)
python manage.py collectstatic
```

## Using Swagger UI

1. Open http://127.0.0.1:8000/swagger/
2. Register a user via `/signup/` endpoint
3. Login via `/login/` endpoint to get access token
4. Click **Authorize** button (top right)
5. Enter: `Bearer YOUR_ACCESS_TOKEN`
6. Click **Authorize**
7. Now you can test authenticated endpoints

## Testing Concurrency (Double Booking Prevention)

Open two terminal windows and run simultaneously:

**Terminal 1:**
```bash
curl -X POST http://127.0.0.1:8000/shows/1/book/ \
  -H "Authorization: Bearer TOKEN1" \
  -H "Content-Type: application/json" \
  -d '{"seat_number": 10}'
```

**Terminal 2:**
```bash
curl -X POST http://127.0.0.1:8000/shows/1/book/ \
  -H "Authorization: Bearer TOKEN2" \
  -H "Content-Type: application/json" \
  -d '{"seat_number": 10}'
```

One should succeed (201), the other should fail with "Seat already booked" (400).

## Project Structure

```
ticket_system/
├── bookings/               # Main app
│   ├── models.py          # Movie, Show, Booking
│   ├── serializers.py     # API serializers
│   ├── views.py           # API endpoints
│   ├── urls.py            # URL routing
│   ├── tests.py           # Unit tests
│   └── admin.py           # Admin panel config
├── ticket_system/         # Project config
│   ├── settings.py        # Settings + JWT config
│   └── urls.py            # Main URL routing
├── manage.py
├── requirements.txt
└── README.md
```

## Environment Variables (for Production)

Create a `.env` file:
```
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DATABASE_URL=postgres://user:pass@localhost/dbname
```

## Next Steps

1. ✅ Set up virtual environment
2. ✅ Install dependencies
3. ✅ Run migrations
4. ✅ Create superuser
5. ✅ Add test data (movies & shows)
6. ✅ Start server
7. ✅ Test API via Swagger
8. ✅ Run tests to verify
9. ⬜ Deploy to production
10. ⬜ Push to GitHub

## Troubleshooting

**Issue**: `OperationalError: no such table`
- **Solution**: Run `python manage.py migrate`

**Issue**: `Unauthorized` error
- **Solution**: Make sure you're passing Bearer token in Authorization header

**Issue**: `Seat already booked`
- **Solution**: This is expected! Choose a different seat or cancel the existing booking

**Issue**: Virtual environment not activating
- **Solution**: Use `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` on Windows

## API Response Examples

### Successful Booking
```json
{
  "id": 1,
  "user": "testuser",
  "show": {
    "id": 1,
    "movie": {
      "id": 1,
      "title": "Inception",
      "duration_minutes": 148
    },
    "screen_name": "Screen 1",
    "date_time": "2025-11-26T14:00:00Z",
    "total_seats": 50
  },
  "seat_number": 5,
  "status": "booked",
  "created_at": "2025-11-25T10:30:00Z"
}
```

### Error Response
```json
{
  "error": "Seat already booked."
}
```

## JWT Token Lifecycle

- **Access Token**: Valid for 1 hour
- **Refresh Token**: Valid for 1 day
- Use `/token/refresh/` to get new access token without re-login

```bash
POST /token/refresh/
{
  "refresh": "YOUR_REFRESH_TOKEN"
}
```

Returns: `{"access": "NEW_ACCESS_TOKEN"}`
