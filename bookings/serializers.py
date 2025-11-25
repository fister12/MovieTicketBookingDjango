from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Movie, Show, Booking


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    password = serializers.CharField(write_only=True, min_length=8, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, min_length=8, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'password_confirm', 'first_name', 'last_name']
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': False},
            'last_name': {'required': False},
        }

    def validate(self, data):
        """Validate that passwords match."""
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError({"password": "Passwords must match."})
        return data

    def create(self, validated_data):
        """Create a new user with encrypted password."""
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        return user


class MovieSerializer(serializers.ModelSerializer):
    """Serializer for Movie model."""
    class Meta:
        model = Movie
        fields = ['id', 'title', 'duration_minutes']


class ShowSerializer(serializers.ModelSerializer):
    """Serializer for Show model."""
    movie = MovieSerializer(read_only=True)
    movie_id = serializers.PrimaryKeyRelatedField(
        queryset=Movie.objects.all(),
        source='movie',
        write_only=True
    )

    class Meta:
        model = Show
        fields = ['id', 'movie', 'movie_id', 'screen_name', 'date_time', 'total_seats']


class BookingSerializer(serializers.ModelSerializer):
    """Serializer for Booking model."""
    user = serializers.StringRelatedField(read_only=True)
    show = ShowSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = ['id', 'user', 'show', 'seat_number', 'status', 'created_at']
        read_only_fields = ['user', 'status', 'created_at']


class CreateBookingSerializer(serializers.ModelSerializer):
    """Serializer for creating a new booking."""
    class Meta:
        model = Booking
        fields = ['seat_number']

    def validate_seat_number(self, value):
        """Validate that seat number is positive."""
        if value <= 0:
            raise serializers.ValidationError("Seat number must be positive.")
        return value
