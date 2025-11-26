from django.urls import path
from .views import (
    UserRegistrationView,
    MovieListView,
    MovieShowsView,
    BookShowView,
    MyBookingsView,
    CancelBookingView,
    index
)

urlpatterns = [
    # Frontend
    path('', index, name='index'),
    
    # Authentication
    path('signup/', UserRegistrationView.as_view(), name='signup'),
    
    # Movies and Shows
    path('movies/', MovieListView.as_view(), name='movie-list'),
    path('movies/<int:movie_id>/shows/', MovieShowsView.as_view(), name='movie-shows'),
    
    # Bookings
    path('shows/<int:show_id>/book/', BookShowView.as_view(), name='book-show'),
    path('my-bookings/', MyBookingsView.as_view(), name='my-bookings'),
    path('bookings/<int:booking_id>/cancel/', CancelBookingView.as_view(), name='cancel-booking'),
]
