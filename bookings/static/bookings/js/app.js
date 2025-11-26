// API Base URL
const API_BASE_URL = '';

// State
let currentMovie = null;
let currentShow = null;
let authToken = localStorage.getItem('authToken');
let currentUser = localStorage.getItem('currentUser');

// Initialize app
document.addEventListener('DOMContentLoaded', function() {
    initializeAuth();
    loadMovies();
    setupEventListeners();
});

// Setup Event Listeners
function setupEventListeners() {
    // Navigation
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const section = this.getAttribute('data-section');
            navigateToSection(section);
        });
    });

    // Back buttons
    document.getElementById('back-to-movies').addEventListener('click', () => navigateToSection('movies'));
    document.getElementById('back-to-shows').addEventListener('click', () => showMovieShows(currentMovie));

    // Auth modal
    document.getElementById('login-modal-btn').addEventListener('click', openAuthModal);
    document.getElementById('logout-btn').addEventListener('click', logout);
    document.querySelector('.close').addEventListener('click', closeAuthModal);

    // Tab switching
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const tab = this.getAttribute('data-tab');
            switchTab(tab);
        });
    });

    // Forms
    document.getElementById('login-form-element').addEventListener('submit', handleLogin);
    document.getElementById('register-form-element').addEventListener('submit', handleRegister);
    
    // Booking
    document.getElementById('book-seat-btn').addEventListener('click', bookSeat);

    // Close modal on outside click
    window.addEventListener('click', function(event) {
        const modal = document.getElementById('auth-modal');
        if (event.target === modal) {
            closeAuthModal();
        }
    });
}

// Navigation
function navigateToSection(section) {
    // Hide all sections
    document.querySelectorAll('main > section').forEach(s => s.style.display = 'none');
    
    // Update nav buttons
    document.querySelectorAll('.nav-btn').forEach(btn => btn.classList.remove('active'));
    
    if (section === 'movies') {
        document.getElementById('movies-section').style.display = 'block';
        document.querySelector('[data-section="movies"]').classList.add('active');
        loadMovies();
    } else if (section === 'my-bookings') {
        if (!authToken) {
            showToast('Please login to view your bookings', 'error');
            openAuthModal();
            return;
        }
        document.getElementById('my-bookings-section').style.display = 'block';
        document.querySelector('[data-section="my-bookings"]').classList.add('active');
        loadMyBookings();
    }
}

// Auth Functions
function initializeAuth() {
    if (authToken && currentUser) {
        showAuthenticatedState(currentUser);
    } else {
        showUnauthenticatedState();
    }
}

function showAuthenticatedState(username) {
    document.getElementById('login-modal-btn').style.display = 'none';
    document.getElementById('user-info').style.display = 'flex';
    document.getElementById('username').textContent = username;
}

function showUnauthenticatedState() {
    document.getElementById('login-modal-btn').style.display = 'block';
    document.getElementById('user-info').style.display = 'none';
}

function openAuthModal() {
    document.getElementById('auth-modal').style.display = 'block';
}

function closeAuthModal() {
    document.getElementById('auth-modal').style.display = 'none';
    document.getElementById('login-error').textContent = '';
    document.getElementById('register-error').textContent = '';
}

function switchTab(tab) {
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
    
    document.querySelector(`[data-tab="${tab}"]`).classList.add('active');
    document.getElementById(`${tab}-form`).classList.add('active');
}

async function handleLogin(e) {
    e.preventDefault();
    const username = document.getElementById('login-username').value;
    const password = document.getElementById('login-password').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/login/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password })
        });
        
        if (response.ok) {
            const data = await response.json();
            authToken = data.access;
            currentUser = username;
            localStorage.setItem('authToken', authToken);
            localStorage.setItem('currentUser', currentUser);
            
            showAuthenticatedState(username);
            closeAuthModal();
            showToast('Login successful!', 'success');
        } else {
            const error = await response.json();
            document.getElementById('login-error').textContent = error.detail || 'Login failed';
        }
    } catch (error) {
        document.getElementById('login-error').textContent = 'Network error. Please try again.';
    }
}

async function handleRegister(e) {
    e.preventDefault();
    const username = document.getElementById('register-username').value;
    const email = document.getElementById('register-email').value;
    const password = document.getElementById('register-password').value;
    const passwordConfirm = document.getElementById('register-password-confirm').value;
    
    if (password !== passwordConfirm) {
        document.getElementById('register-error').textContent = 'Passwords do not match';
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/signup/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                username,
                email,
                password,
                password_confirm: passwordConfirm
            })
        });
        
        if (response.ok) {
            showToast('Registration successful! Please login.', 'success');
            switchTab('login');
            document.getElementById('register-form-element').reset();
        } else {
            const error = await response.json();
            document.getElementById('register-error').textContent = 
                Object.values(error).flat().join(', ');
        }
    } catch (error) {
        document.getElementById('register-error').textContent = 'Network error. Please try again.';
    }
}

function logout() {
    authToken = null;
    currentUser = null;
    localStorage.removeItem('authToken');
    localStorage.removeItem('currentUser');
    showUnauthenticatedState();
    showToast('Logged out successfully', 'success');
    navigateToSection('movies');
}

// Movies Functions
async function loadMovies() {
    const moviesList = document.getElementById('movies-list');
    moviesList.innerHTML = '<p class="loading">Loading movies...</p>';
    
    try {
        const response = await fetch(`${API_BASE_URL}/movies/`);
        const movies = await response.json();
        
        if (movies.length === 0) {
            moviesList.innerHTML = '<p class="loading">No movies available. Add movies via the admin panel.</p>';
            return;
        }
        
        moviesList.innerHTML = '';
        movies.forEach(movie => {
            const movieCard = document.createElement('div');
            movieCard.className = 'movie-card';
            movieCard.innerHTML = `
                <h3>${movie.title}</h3>
                <p>Duration: ${movie.duration_minutes} minutes</p>
            `;
            movieCard.addEventListener('click', () => showMovieShows(movie));
            moviesList.appendChild(movieCard);
        });
    } catch (error) {
        moviesList.innerHTML = '<p class="loading">Error loading movies. Please try again.</p>';
    }
}

async function showMovieShows(movie) {
    currentMovie = movie;
    
    document.getElementById('movies-section').style.display = 'none';
    document.getElementById('shows-section').style.display = 'block';
    document.getElementById('movie-title').textContent = `Shows for ${movie.title}`;
    
    const showsList = document.getElementById('shows-list');
    showsList.innerHTML = '<p class="loading">Loading shows...</p>';
    
    try {
        const response = await fetch(`${API_BASE_URL}/movies/${movie.id}/shows/`);
        const shows = await response.json();
        
        if (shows.length === 0) {
            showsList.innerHTML = '<p class="loading">No shows available for this movie.</p>';
            return;
        }
        
        showsList.innerHTML = '';
        shows.forEach(show => {
            const showCard = document.createElement('div');
            showCard.className = 'show-card';
            const dateTime = new Date(show.date_time);
            showCard.innerHTML = `
                <div class="show-info">
                    <h4>${show.screen_name}</h4>
                    <p>${dateTime.toLocaleString()}</p>
                    <p>Total Seats: ${show.total_seats}</p>
                </div>
                <button class="btn btn-primary" onclick="showBookingForm(${JSON.stringify(show).replace(/"/g, '&quot;')})">Book Now</button>
            `;
            showsList.appendChild(showCard);
        });
    } catch (error) {
        showsList.innerHTML = '<p class="loading">Error loading shows. Please try again.</p>';
    }
}

function showBookingForm(show) {
    if (!authToken) {
        showToast('Please login to book tickets', 'error');
        openAuthModal();
        return;
    }
    
    currentShow = show;
    
    document.getElementById('shows-section').style.display = 'none';
    document.getElementById('booking-section').style.display = 'block';
    
    const dateTime = new Date(show.date_time);
    document.getElementById('booking-info').innerHTML = `
        <h3>${currentMovie.title}</h3>
        <p><strong>Screen:</strong> ${show.screen_name}</p>
        <p><strong>Date & Time:</strong> ${dateTime.toLocaleString()}</p>
        <p><strong>Available Seats:</strong> 1 to ${show.total_seats}</p>
    `;
    
    document.getElementById('seat-number').max = show.total_seats;
    document.getElementById('seat-number').value = '';
}

async function bookSeat() {
    const seatNumber = document.getElementById('seat-number').value;
    
    if (!seatNumber || seatNumber < 1 || seatNumber > currentShow.total_seats) {
        showToast(`Please enter a valid seat number (1-${currentShow.total_seats})`, 'error');
        return;
    }
    
    const btn = document.getElementById('book-seat-btn');
    btn.disabled = true;
    btn.textContent = 'Booking...';
    
    try {
        const response = await fetch(`${API_BASE_URL}/shows/${currentShow.id}/book/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({ seat_number: parseInt(seatNumber) })
        });
        
        if (response.ok) {
            showToast('Seat booked successfully!', 'success');
            navigateToSection('my-bookings');
        } else {
            const error = await response.json();
            showToast(error.error || 'Booking failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    } finally {
        btn.disabled = false;
        btn.textContent = 'Book Seat';
    }
}

// My Bookings
async function loadMyBookings() {
    const bookingsList = document.getElementById('bookings-list');
    bookingsList.innerHTML = '<p class="loading">Loading your bookings...</p>';
    
    try {
        const response = await fetch(`${API_BASE_URL}/my-bookings/`, {
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            const bookings = await response.json();
            
            if (bookings.length === 0) {
                bookingsList.innerHTML = '<p class="loading">No bookings found. Book a movie to get started!</p>';
                return;
            }
            
            bookingsList.innerHTML = '';
            bookings.forEach(booking => {
                const bookingCard = document.createElement('div');
                bookingCard.className = `booking-card ${booking.status}`;
                const dateTime = new Date(booking.show.date_time);
                const createdAt = new Date(booking.created_at);
                
                bookingCard.innerHTML = `
                    <div class="booking-header">
                        <h3>${booking.show.movie.title}</h3>
                        <span class="status-badge status-${booking.status}">${booking.status.toUpperCase()}</span>
                    </div>
                    <div class="booking-details">
                        <p><strong>Screen:</strong> ${booking.show.screen_name}</p>
                        <p><strong>Seat Number:</strong> ${booking.seat_number}</p>
                        <p><strong>Show Time:</strong> ${dateTime.toLocaleString()}</p>
                        <p><strong>Booked On:</strong> ${createdAt.toLocaleString()}</p>
                    </div>
                    ${booking.status === 'booked' ? 
                        `<button class="btn btn-danger" onclick="cancelBooking(${booking.id})">Cancel Booking</button>` 
                        : ''}
                `;
                bookingsList.appendChild(bookingCard);
            });
        } else if (response.status === 401) {
            logout();
            showToast('Session expired. Please login again.', 'error');
        } else {
            bookingsList.innerHTML = '<p class="loading">Error loading bookings. Please try again.</p>';
        }
    } catch (error) {
        bookingsList.innerHTML = '<p class="loading">Network error. Please try again.</p>';
    }
}

async function cancelBooking(bookingId) {
    if (!confirm('Are you sure you want to cancel this booking?')) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/bookings/${bookingId}/cancel/`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        if (response.ok) {
            showToast('Booking cancelled successfully', 'success');
            loadMyBookings();
        } else {
            const error = await response.json();
            showToast(error.error || 'Cancellation failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
    }
}

// Toast Notification
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type}`;
    toast.style.display = 'block';
    
    setTimeout(() => {
        toast.style.display = 'none';
    }, 3000);
}
