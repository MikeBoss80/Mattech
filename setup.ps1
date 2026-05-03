#!/usr/bin/env pwsh
# Quick setup script for MatTech platform

Write-Host "🚀 MatTech Platform Setup" -ForegroundColor Green
Write-Host "=========================" -ForegroundColor Green
Write-Host ""

# Check if virtual environment exists
if (-Not (Test-Path "venv")) {
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment
Write-Host "🔄 Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Install dependencies
Write-Host "📥 Installing dependencies..." -ForegroundColor Yellow
pip install --upgrade pip
pip install -r requirements/development.txt

# Check if .env exists
if (-Not (Test-Path ".env")) {
    Write-Host "📝 Creating .env file..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "⚠️  Please edit .env file with your database credentials" -ForegroundColor Red
}

# Create logs directory
if (-Not (Test-Path "logs")) {
    New-Item -ItemType Directory -Path "logs"
}

# Create media directory
if (-Not (Test-Path "media")) {
    New-Item -ItemType Directory -Path "media"
}

# Create static directory
if (-Not (Test-Path "static")) {
    New-Item -ItemType Directory -Path "static"
}

Write-Host ""
Write-Host "✅ Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Edit .env with your database credentials" -ForegroundColor White
Write-Host "2. Create PostgreSQL database: mattech_db" -ForegroundColor White
Write-Host "3. Run: python manage.py migrate" -ForegroundColor White
Write-Host "4. Run: python manage.py createsuperuser" -ForegroundColor White
Write-Host "5. Run: python manage.py runserver" -ForegroundColor White
Write-Host ""
