# RentFlow Database Setup Script for Windows
# Run this script to automatically set up your database

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  🏠 RentFlow Database Setup" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

# Load environment variables from .env
$envFile = Get-Content .env
$DB_NAME = "rentflow"
$DB_USER = "postgres"
$DB_PASSWORD = "Mulenga@2004"
$DB_HOST = "localhost"
$DB_PORT = "5432"

foreach ($line in $envFile) {
    if ($line -match "^DB_NAME=(.+)$") { $DB_NAME = $matches[1] }
    if ($line -match "^DB_USER=(.+)$") { $DB_USER = $matches[1] }
    if ($line -match "^DB_PASSWORD=(.+)$") { $DB_PASSWORD = $matches[1] }
    if ($line -match "^DB_HOST=(.+)$") { $DB_HOST = $matches[1] }
    if ($line -match "^DB_PORT=(.+)$") { $DB_PORT = $matches[1] }
}

Write-Host "Database Configuration:" -ForegroundColor Yellow
Write-Host "  Name: $DB_NAME"
Write-Host "  User: $DB_USER"
Write-Host "  Host: $DB_HOST"
Write-Host "  Port: $DB_PORT`n"

# Set PostgreSQL password environment variable
$env:PGPASSWORD = $DB_PASSWORD

# Step 1: Create Database
Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  Step 1: Creating Database" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

Write-Host "→ Checking if database exists..." -ForegroundColor Yellow

# Check if database exists
$checkDb = psql -U $DB_USER -h $DB_HOST -p $DB_PORT -lqt 2>&1 | Select-String -Pattern $DB_NAME

if ($checkDb) {
    Write-Host "✓ Database '$DB_NAME' already exists" -ForegroundColor Green
} else {
    Write-Host "→ Creating database '$DB_NAME'..." -ForegroundColor Yellow
    
    $createResult = psql -U $DB_USER -h $DB_HOST -p $DB_PORT -c "CREATE DATABASE $DB_NAME;" 2>&1
    
    if ($LASTEXITCODE -eq 0 -or $createResult -match "already exists") {
        Write-Host "✓ Database '$DB_NAME' created successfully" -ForegroundColor Green
    } else {
        Write-Host "✗ Error creating database:" -ForegroundColor Red
        Write-Host $createResult -ForegroundColor Red
        Write-Host "`nTroubleshooting:" -ForegroundColor Yellow
        Write-Host "  1. Ensure PostgreSQL is running"
        Write-Host "  2. Check credentials in .env file"
        Write-Host "  3. Verify user has CREATE DATABASE permission"
        exit 1
    }
}

# Step 2: Run Migrations
Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  Step 2: Running Migrations" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

Write-Host "→ Checking for new migrations..." -ForegroundColor Yellow
python manage.py makemigrations

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Migration check completed" -ForegroundColor Green
} else {
    Write-Host "✗ Error checking migrations" -ForegroundColor Red
    exit 1
}

Write-Host "`n→ Applying migrations..." -ForegroundColor Yellow
python manage.py migrate

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Migrations applied successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Error applying migrations" -ForegroundColor Red
    exit 1
}

# Step 3: Create Superuser
Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  Step 3: Create Superuser (Optional)" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

$createUser = Read-Host "Do you want to create a superuser now? (y/n)"

if ($createUser -eq "y") {
    Write-Host "`nCreating superuser..." -ForegroundColor Yellow
    Write-Host "Follow the prompts below:`n" -ForegroundColor Yellow
    python manage.py createsuperuser
} else {
    Write-Host "Skipped. You can create a superuser later with:" -ForegroundColor Yellow
    Write-Host "  python manage.py createsuperuser" -ForegroundColor Cyan
}

# Success Message
Write-Host "`n============================================================" -ForegroundColor Green
Write-Host "  ✓ Setup Complete!" -ForegroundColor Green
Write-Host "============================================================`n" -ForegroundColor Green

Write-Host "Your RentFlow database is ready to use!`n" -ForegroundColor Green

Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Start the development server:" -ForegroundColor White
Write-Host "     python manage.py runserver" -ForegroundColor Cyan

Write-Host "`n  2. Access the application:" -ForegroundColor White
Write-Host "     Web App:  http://localhost:8000/app/" -ForegroundColor Cyan
Write-Host "     Landing:  http://localhost:8000/" -ForegroundColor Cyan
Write-Host "     Admin:    http://localhost:8000/admin/" -ForegroundColor Cyan
Write-Host "     API Docs: http://localhost:8000/api/docs/" -ForegroundColor Cyan

Write-Host "`n  3. (Optional) Start Celery for notifications:" -ForegroundColor White
Write-Host "     celery -A config worker --loglevel=info" -ForegroundColor Cyan
Write-Host "     celery -A config beat --loglevel=info" -ForegroundColor Cyan

Write-Host "`n============================================================`n" -ForegroundColor Cyan

# Clean up
Remove-Item Env:\PGPASSWORD
