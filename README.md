# Ticket Booking System API

A Django REST Framework-based API for booking movie tickets with JWT authentication, Swagger documentation, and comprehensive test coverage.

## Features

- **User Authentication**: Secure JWT-based authentication with access and refresh tokens
- **Movie & Show Management**: View available movies and their showtimes
- **Seat Booking**: Book seats with concurrency control to prevent double bookings
- **Booking Management**: View your bookings and cancel them when needed
- **Security**: User-specific booking access control
- **API Documentation**: Interactive Swagger UI for easy API exploration
- **Concurrency Handling**: Transaction-based booking with `select_for_update` to handle concurrent requests
- **Comprehensive Tests**: Unit tests covering all major booking scenarios

## Technology Stack

- **Django 5.2.8**: High-level Python web framework
- **Django REST Framework**: Powerful toolkit for building Web APIs
- **djangorestframework-simplejwt**: JWT authentication
- **drf-yasg**: Automated Swagger/OpenAPI documentation
- **SQLite**: Database (easily swappable for PostgreSQL/MySQL)

## Project Structure

```
ticket_system/
├── bookings/               # Main application
│   ├── models.py          # Movie, Show, Booking models
│   ├── serializers.py     # DRF serializers
│   ├── views.py           # API views
│   ├── urls.py            # App-level URL routing
│   ├── tests.py           # Unit tests
│   └── admin.py           # Django admin configuration
├── ticket_system/         # Project settings
│   ├── settings.py        # Django settings with JWT config
│   ├── urls.py            # Project-level URL routing
│   └── wsgi.py
├── manage.py
├── requirements.txt
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git

### Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd "New folder (3)"
   ```

2. **Create and activate virtual environment**:
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser (for admin access)**:
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to create an admin account.

6. **Run the development server**:
   ```bash
   python manage.py runserver
   ```

   The API will be available at `http://127.0.0.1:8000/`

## API Documentation

### Swagger UI

Once the server is running, access the interactive API documentation at:

- **Swagger UI**: http://127.0.0.1:8000/swagger/
- **ReDoc**: http://127.0.0.1:8000/redoc/

The Swagger UI provides a visual interface to:
- Explore all available endpoints
- Test API calls directly from the browser
- View request/response schemas
- Authenticate using JWT tokens

### Admin Panel

Access the Django admin panel at:
- **Admin**: http://127.0.0.1:8000/admin/

Use your superuser credentials to manage movies, shows, and bookings.

## API Endpoints

### Authentication

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| POST | `/signup/` | Register a new user | No |
| POST | `/login/` | Get JWT access and refresh tokens | No |
| POST | `/token/refresh/` | Refresh access token | No |

### Movies & Shows

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| GET | `/movies/` | List all movies | No |
| GET | `/movies/<id>/shows/` | List shows for a specific movie | No |

### Bookings

| Method | Endpoint | Description | Authentication |
|--------|----------|-------------|----------------|
| POST | `/shows/<id>/book/` | Book a seat for a show | Required |
| GET | `/my-bookings/` | Get all your bookings | Required |
| POST | `/bookings/<id>/cancel/` | Cancel a booking | Required |

## How to Use the API

### 1. Register a New User

```bash
curl -X POST http://127.0.0.1:8000/signup/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "secure_password123",
    "password_confirm": "secure_password123"
  }'
```

### 2. Login and Get JWT Token

```bash
curl -X POST http://127.0.0.1:8000/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "secure_password123"
  }'
```

**Response**:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

Save the `access` token - you'll need it for authenticated requests.

### 3. List Available Movies

```bash
curl -X GET http://127.0.0.1:8000/movies/
```

### 4. View Shows for a Movie

```bash
curl -X GET http://127.0.0.1:8000/movies/1/shows/
```

### 5. Book a Seat (Requires Authentication)

```bash
curl -X POST http://127.0.0.1:8000/shows/1/book/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "seat_number": 5
  }'
```

### 6. View Your Bookings

```bash
curl -X GET http://127.0.0.1:8000/my-bookings/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 7. Cancel a Booking

```bash
curl -X POST http://127.0.0.1:8000/bookings/1/cancel/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Using JWT Authentication in Swagger

1. Go to http://127.0.0.1:8000/swagger/
2. Click the **Authorize** button (top right)
3. Enter your token in the format: `Bearer YOUR_ACCESS_TOKEN`
4. Click **Authorize**
5. Now you can test authenticated endpoints directly from Swagger

## Business Rules

1. **Seat Validation**: Seat numbers must be between 1 and the show's total seats
2. **No Double Booking**: An active booking prevents the same seat from being booked again
3. **User-Specific Cancellation**: Only the user who made a booking can cancel it
4. **Cancelled Seats**: Cancelled seats become available for rebooking
5. **Concurrency Control**: Uses database transactions with `select_for_update` to prevent race conditions

## Running Tests

Run the comprehensive test suite:

```bash
python manage.py test bookings
```

### Test Coverage

The test suite includes:
- User registration and login
- Movie listing (with and without authentication)
- Successful seat booking
- Prevention of double bookings
- Invalid seat number validation
- User-specific booking views
- Booking cancellation
- Security checks (cannot cancel other users' bookings)
- Rebooking cancelled seats

Expected output:
```
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
............
----------------------------------------------------------------------
Ran 12 tests in X.XXXs

OK
Destroying test database for alias 'default'...
```

## Database Models

### Movie
- `title`: Movie title (max 200 characters)
- `duration_minutes`: Duration in minutes

### Show
- `movie`: Foreign key to Movie
- `screen_name`: Screen identifier (max 100 characters)
- `date_time`: Show date and time
- `total_seats`: Total available seats

### Booking
- `user`: Foreign key to User
- `show`: Foreign key to Show
- `seat_number`: Seat number
- `status`: 'booked' or 'cancelled'
- `created_at`: Auto-generated timestamp
- **Constraint**: Unique combination of show + seat_number for active bookings

## Adding Sample Data

You can add sample data through the Django admin panel or Django shell:

```bash
python manage.py shell
```

```python
from bookings.models import Movie, Show
from django.utils import timezone
from datetime import timedelta

# Create a movie
movie = Movie.objects.create(
    title="Inception",
    duration_minutes=148
)

# Create a show
show = Show.objects.create(
    movie=movie,
    screen_name="Screen 1",
    date_time=timezone.now() + timedelta(days=1),
    total_seats=50
)
```

## Error Handling

The API returns clean, meaningful error messages:

- **400 Bad Request**: Invalid data (e.g., seat already booked, invalid seat number)
- **401 Unauthorized**: Missing or invalid JWT token
- **403 Forbidden**: Attempting to access another user's booking
- **404 Not Found**: Resource doesn't exist
- **201 Created**: Successful booking creation
- **200 OK**: Successful retrieval or update

## Security Features

1. **JWT Authentication**: Secure token-based authentication
2. **Password Hashing**: User passwords are securely hashed
3. **User Isolation**: Users can only view and cancel their own bookings
4. **CSRF Protection**: Django's built-in CSRF protection
5. **Input Validation**: All inputs are validated through serializers

## Deployment Considerations

Before deploying to production:

1. **Change SECRET_KEY**: Generate a new secret key
2. **Set DEBUG = False**: Disable debug mode
3. **Configure ALLOWED_HOSTS**: Add your domain
4. **Use Production Database**: Switch from SQLite to PostgreSQL/MySQL
5. **Enable HTTPS**: Use SSL/TLS certificates
6. **Set up CORS**: Configure CORS if using a separate frontend
7. **Use Environment Variables**: Store sensitive data in environment variables

## Future Enhancements

- Email notifications for bookings
- Payment integration
- Seat map visualization
- Booking history and analytics
- Multi-language support
- Rate limiting for API endpoints
- Celery for asynchronous tasks

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Support

For issues or questions, please open an issue on the GitHub repository.

---

**Built with ❤️ using Django REST Framework**
