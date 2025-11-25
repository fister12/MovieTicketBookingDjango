from django.db import models
from django.contrib.auth.models import User


class Movie(models.Model):
    """Model representing a movie."""
    title = models.CharField(max_length=200)
    duration_minutes = models.IntegerField()

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['title']


class Show(models.Model):
    """Model representing a movie show."""
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='shows')
    screen_name = models.CharField(max_length=100)
    date_time = models.DateTimeField()
    total_seats = models.IntegerField()

    def __str__(self):
        return f"{self.movie.title} - {self.screen_name} - {self.date_time}"

    class Meta:
        ordering = ['date_time']


class Booking(models.Model):
    """Model representing a seat booking."""
    STATUS_CHOICES = [
        ('booked', 'Booked'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    show = models.ForeignKey(Show, on_delete=models.CASCADE, related_name='bookings')
    seat_number = models.IntegerField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='booked')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Booking {self.id} - {self.user.username} - Seat {self.seat_number}"

    class Meta:
        ordering = ['-created_at']
        # Ensure unique constraint for active bookings only
        constraints = [
            models.UniqueConstraint(
                fields=['show', 'seat_number'],
                condition=models.Q(status='booked'),
                name='unique_active_booking_per_seat'
            )
        ]
