from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404, render
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Movie, Show, Booking
from .serializers import (
    UserRegistrationSerializer,
    MovieSerializer,
    ShowSerializer,
    BookingSerializer,
    CreateBookingSerializer
)


class UserRegistrationView(generics.CreateAPIView):
    """API endpoint for user registration."""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(
        operation_description="Register a new user account",
        responses={
            201: UserRegistrationSerializer,
            400: "Bad Request - Validation errors"
        }
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class MovieListView(generics.ListAPIView):
    """API endpoint to list all movies."""
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(
        operation_description="Get list of all movies",
        responses={200: MovieSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class MovieShowsView(generics.ListAPIView):
    """API endpoint to list all shows for a specific movie."""
    serializer_class = ShowSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        movie_id = self.kwargs['movie_id']
        return Show.objects.filter(movie_id=movie_id)

    @swagger_auto_schema(
        operation_description="Get all shows for a specific movie",
        responses={200: ShowSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class BookShowView(APIView):
    """API endpoint to book a seat for a show."""
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        operation_description="Book a seat for a specific show. Requires JWT authentication.",
        request_body=CreateBookingSerializer,
        responses={
            201: BookingSerializer,
            400: "Bad Request - Seat already booked or invalid seat number",
            404: "Not Found - Show does not exist"
        },
        security=[{'Bearer': []}]
    )
    def post(self, request, show_id):
        """Create a new booking for the authenticated user."""
        show = get_object_or_404(Show, id=show_id)
        serializer = CreateBookingSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        seat_number = serializer.validated_data['seat_number']

        # Validate seat number is within show capacity
        if seat_number > show.total_seats:
            return Response(
                {"error": f"Seat number must be between 1 and {show.total_seats}."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Use transaction and select_for_update for concurrency control
        try:
            with transaction.atomic():
                # Lock the show row to prevent race conditions
                show = Show.objects.select_for_update().get(id=show_id)

                # Check if seat is already booked
                existing_booking = Booking.objects.filter(
                    show=show,
                    seat_number=seat_number,
                    status='booked'
                ).exists()

                if existing_booking:
                    return Response(
                        {"error": "Seat already booked."},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                # Create the booking
                booking = Booking.objects.create(
                    user=request.user,
                    show=show,
                    seat_number=seat_number,
                    status='booked'
                )

                response_serializer = BookingSerializer(booking)
                return Response(response_serializer.data, status=status.HTTP_201_CREATED)

        except Show.DoesNotExist:
            return Response(
                {"error": "Show not found."},
                status=status.HTTP_404_NOT_FOUND
            )


class MyBookingsView(generics.ListAPIView):
    """API endpoint to list all bookings for the authenticated user."""
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)

    @swagger_auto_schema(
        operation_description="Get all bookings for the authenticated user. Requires JWT authentication.",
        responses={200: BookingSerializer(many=True)},
        security=[{'Bearer': []}]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class CancelBookingView(APIView):
    """API endpoint to cancel a booking."""
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        operation_description="Cancel a booking. Only the user who made the booking can cancel it. Requires JWT authentication.",
        responses={
            200: "Booking cancelled successfully",
            403: "Forbidden - You can only cancel your own bookings",
            404: "Not Found - Booking does not exist",
            400: "Bad Request - Booking is already cancelled"
        },
        security=[{'Bearer': []}]
    )
    def post(self, request, booking_id):
        """Cancel a booking if it belongs to the authenticated user."""
        booking = get_object_or_404(Booking, id=booking_id)

        # Security check: Verify booking belongs to the user
        if booking.user != request.user:
            return Response(
                {"error": "You can only cancel your own bookings."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Check if already cancelled
        if booking.status == 'cancelled':
            return Response(
                {"error": "Booking is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Cancel the booking
        booking.status = 'cancelled'
        booking.save()

        return Response(
            {"message": "Booking cancelled successfully."},
            status=status.HTTP_200_OK
        )


def index(request):
    """Render the frontend application."""
    return render(request, 'bookings/index.html')
