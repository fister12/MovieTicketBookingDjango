# First Time Setup Script
# Run this script for initial project setup

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Ticket Booking System - First Setup" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (Test-Path "venv") {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
} else {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
}

# Activate virtual environment
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Install dependencies
Write-Host ""
Write-Host "Installing dependencies..." -ForegroundColor Yellow
& ".\venv\Scripts\pip.exe" install -r requirements.txt

# Run migrations
Write-Host ""
Write-Host "Running database migrations..." -ForegroundColor Yellow
& ".\venv\Scripts\python.exe" manage.py migrate

# Prompt for superuser creation
Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "Create Admin Superuser" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
$createSuperuser = Read-Host "Do you want to create a superuser now? (y/n)"

if ($createSuperuser -eq "y" -or $createSuperuser -eq "Y") {
    & ".\venv\Scripts\python.exe" manage.py createsuperuser
}

# Run tests
Write-Host ""
Write-Host "Running tests..." -ForegroundColor Yellow
& ".\venv\Scripts\python.exe" manage.py test bookings

# Success message
Write-Host ""
Write-Host "=====================================" -ForegroundColor Green
Write-Host "✓ Setup Complete!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Start the server: python manage.py runserver" -ForegroundColor White
Write-Host "2. Open Swagger: http://127.0.0.1:8000/swagger/" -ForegroundColor White
Write-Host "3. Open Admin: http://127.0.0.1:8000/admin/" -ForegroundColor White
Write-Host ""
Write-Host "Read README.md for detailed documentation" -ForegroundColor Yellow
Write-Host "Read QUICK_REFERENCE.md for quick API examples" -ForegroundColor Yellow
Write-Host ""
