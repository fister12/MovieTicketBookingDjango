from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from datetime import datetime, timedelta
from django.utils import timezone

from .models import Movie, Show, Booking


class BookingTestCase(TestCase):
    """Test cases for the booking system."""

    def setUp(self):
        """Set up test data."""
        # Create test users
        self.user1 = User.objects.create_user(
            username='testuser1',
            email='test1@example.com',
            password='testpass123'
        )
        self.user2 = User.objects.create_user(
            username='testuser2',
            email='test2@example.com',
            password='testpass123'
        )

        # Create test movie
        self.movie = Movie.objects.create(
            title='Test Movie',
            duration_minutes=120
        )

        # Create test show
        self.show = Show.objects.create(
            movie=self.movie,
            screen_name='Screen 1',
            date_time=timezone.now() + timedelta(days=1),
            total_seats=100
        )

        # Set up API client
        self.client = APIClient()

    def get_auth_token(self, username, password):
        """Helper method to get JWT token for a user."""
        response = self.client.post('/login/', {
            'username': username,
            'password': password
        })
        return response.data['access']

    def test_user_registration(self):
        """Test user registration endpoint."""
        response = self.client.post('/signup/', {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'newpass123',
            'password_confirm': 'newpass123'
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_user_login(self):
        """Test user login and JWT token generation."""
        response = self.client.post('/login/', {
            'username': 'testuser1',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_list_movies_without_auth(self):
        """Test that movies can be listed without authentication."""
        response = self.client.get('/movies/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_booking_requires_authentication(self):
        """Test that booking requires authentication."""
        response = self.client.post(f'/shows/{self.show.id}/book/', {
            'seat_number': 1
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_successful_booking(self):
        """Test successful seat booking."""
        token = self.get_auth_token('testuser1', 'testpass123')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        response = self.client.post(f'/shows/{self.show.id}/book/', {
            'seat_number': 1
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Booking.objects.filter(
            user=self.user1,
            show=self.show,
            seat_number=1,
            status='booked'
        ).exists())

    def test_prevent_double_booking(self):
        """Test that the same seat cannot be booked twice."""
        # First user books seat 5
        token1 = self.get_auth_token('testuser1', 'testpass123')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token1}')
        
        response1 = self.client.post(f'/shows/{self.show.id}/book/', {
            'seat_number': 5
        })
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)

        # Second user tries to book the same seat
        token2 = self.get_auth_token('testuser2', 'testpass123')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token2}')
        
        response2 = self.client.post(f'/shows/{self.show.id}/book/', {
            'seat_number': 5
        })
        self.assertEqual(response2.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('already booked', response2.data['error'].lower())

    def test_invalid_seat_number(self):
        """Test that booking fails for invalid seat numbers."""
        token = self.get_auth_token('testuser1', 'testpass123')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Seat number exceeds total seats
        response = self.client.post(f'/shows/{self.show.id}/book/', {
            'seat_number': 150
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # Negative seat number
        response = self.client.post(f'/shows/{self.show.id}/book/', {
            'seat_number': -1
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_view_user_bookings(self):
        """Test that users can view their bookings."""
        token = self.get_auth_token('testuser1', 'testpass123')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Create a booking
        Booking.objects.create(
            user=self.user1,
            show=self.show,
            seat_number=10,
            status='booked'
        )

        response = self.client.get('/my-bookings/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['seat_number'], 10)

    def test_cancel_booking(self):
        """Test booking cancellation."""
        token = self.get_auth_token('testuser1', 'testpass123')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Create a booking
        booking = Booking.objects.create(
            user=self.user1,
            show=self.show,
            seat_number=20,
            status='booked'
        )

        # Cancel the booking
        response = self.client.post(f'/bookings/{booking.id}/cancel/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Verify booking is cancelled
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'cancelled')

    def test_cancel_other_user_booking(self):
        """Test that users cannot cancel other users' bookings."""
        # User1 creates a booking
        booking = Booking.objects.create(
            user=self.user1,
            show=self.show,
            seat_number=30,
            status='booked'
        )

        # User2 tries to cancel it
        token2 = self.get_auth_token('testuser2', 'testpass123')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token2}')

        response = self.client.post(f'/bookings/{booking.id}/cancel/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_rebook_cancelled_seat(self):
        """Test that a cancelled seat can be rebooked."""
        token = self.get_auth_token('testuser1', 'testpass123')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

        # Book a seat
        response1 = self.client.post(f'/shows/{self.show.id}/book/', {
            'seat_number': 40
        })
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        booking_id = response1.data['id']

        # Cancel the booking
        self.client.post(f'/bookings/{booking_id}/cancel/')

        # Rebook the same seat
        token2 = self.get_auth_token('testuser2', 'testpass123')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token2}')

        response2 = self.client.post(f'/shows/{self.show.id}/book/', {
            'seat_number': 40
        })
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
