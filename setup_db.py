#!/usr/bin/env python
"""
Database setup script for RentFlow
Creates database and runs migrations automatically
"""
import os
import sys
import subprocess
from pathlib import Path

# Add project to path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

# Load environment variables
from decouple import config

DB_NAME = config('DB_NAME', default='rentflow')
DB_USER = config('DB_USER', default='postgres')
DB_PASSWORD = config('DB_PASSWORD', default='postgres')
DB_HOST = config('DB_HOST', default='localhost')
DB_PORT = config('DB_PORT', default='5432')


def print_step(message):
    """Print colored step message"""
    print(f"\n{'='*60}")
    print(f"  {message}")
    print(f"{'='*60}\n")


def run_command(command, description):
    """Run a command and handle errors"""
    print(f"→ {description}...")
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        if result.stdout:
            print(result.stdout)
        print(f"✓ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error: {e.stderr}")
        return False


def create_database():
    """Create PostgreSQL database"""
    print_step("Step 1: Creating Database")
    
    # Set PGPASSWORD environment variable for authentication
    env = os.environ.copy()
    env['PGPASSWORD'] = DB_PASSWORD
    
    # Check if database exists
    check_cmd = f'psql -U {DB_USER} -h {DB_HOST} -p {DB_PORT} -lqt | cut -d \\| -f 1 | grep -qw {DB_NAME}'
    
    try:
        result = subprocess.run(
            check_cmd,
            shell=True,
            env=env,
            capture_output=True
        )
        
        if result.returncode == 0:
            print(f"✓ Database '{DB_NAME}' already exists")
            return True
    except:
        pass
    
    # Create database
    create_cmd = f'psql -U {DB_USER} -h {DB_HOST} -p {DB_PORT} -c "CREATE DATABASE {DB_NAME};"'
    
    try:
        result = subprocess.run(
            create_cmd,
            shell=True,
            env=env,
            check=True,
            capture_output=True,
            text=True
        )
        print(f"✓ Database '{DB_NAME}' created successfully")
        return True
    except subprocess.CalledProcessError as e:
        if "already exists" in e.stderr:
            print(f"✓ Database '{DB_NAME}' already exists")
            return True
        else:
            print(f"✗ Error creating database: {e.stderr}")
            return False


def run_migrations():
    """Run Django migrations"""
    print_step("Step 2: Running Migrations")
    
    commands = [
        ("python manage.py makemigrations", "Checking for new migrations"),
        ("python manage.py migrate", "Applying migrations"),
    ]
    
    for cmd, desc in commands:
        if not run_command(cmd, desc):
            return False
    
    return True


def create_superuser():
    """Prompt to create superuser"""
    print_step("Step 3: Create Superuser (Optional)")
    
    response = input("Do you want to create a superuser now? (y/n): ").lower()
    
    if response == 'y':
        print("\nCreating superuser...")
        print("Follow the prompts below:\n")
        os.system("python manage.py createsuperuser")
        return True
    else:
        print("Skipped. You can create a superuser later with:")
        print("  python manage.py createsuperuser")
        return True


def load_sample_data():
    """Optionally load sample data"""
    print_step("Step 4: Sample Data (Optional)")
    
    response = input("Do you want to load sample data for testing? (y/n): ").lower()
    
    if response == 'y':
        print("\nNote: Sample data loading not yet implemented.")
        print("You can manually add data through the web interface.")
    
    return True


def main():
    """Main setup function"""
    print("\n" + "="*60)
    print("  🏠 RentFlow Database Setup")
    print("="*60)
    print(f"\nDatabase Configuration:")
    print(f"  Name: {DB_NAME}")
    print(f"  User: {DB_USER}")
    print(f"  Host: {DB_HOST}")
    print(f"  Port: {DB_PORT}")
    
    input("\nPress Enter to continue...")
    
    # Step 1: Create database
    if not create_database():
        print("\n✗ Database creation failed. Please check your PostgreSQL connection.")
        print("\nTroubleshooting:")
        print("  1. Ensure PostgreSQL is running")
        print("  2. Check credentials in .env file")
        print("  3. Verify user has CREATE DATABASE permission")
        sys.exit(1)
    
    # Step 2: Run migrations
    if not run_migrations():
        print("\n✗ Migration failed. Please check the error messages above.")
        sys.exit(1)
    
    # Step 3: Create superuser
    create_superuser()
    
    # Step 4: Sample data
    load_sample_data()
    
    # Success message
    print_step("✓ Setup Complete!")
    print("Your RentFlow database is ready to use!\n")
    print("Next steps:")
    print("  1. Start the development server:")
    print("     python manage.py runserver")
    print("\n  2. Access the application:")
    print("     Web App:  http://localhost:8000/app/")
    print("     Landing:  http://localhost:8000/")
    print("     Admin:    http://localhost:8000/admin/")
    print("     API Docs: http://localhost:8000/api/docs/")
    print("\n  3. (Optional) Start Celery for notifications:")
    print("     celery -A config worker --loglevel=info")
    print("     celery -A config beat --loglevel=info")
    print("\n" + "="*60 + "\n")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n✗ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        sys.exit(1)
