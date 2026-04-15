# Quick Start Script for Windows PowerShell
# University Smart Enrollment Portal

Write-Host "===================================" -ForegroundColor Cyan
Write-Host "  Enrollment Portal Quick Start" -ForegroundColor Cyan
Write-Host "===================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found! Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

# Check if in correct directory
if (-not (Test-Path "manage.py")) {
    Write-Host "✗ manage.py not found!" -ForegroundColor Red
    Write-Host "Please run this script from the project root directory" -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ In correct directory" -ForegroundColor Green
Write-Host ""

# Check if virtual environment is activated
Write-Host "Checking virtual environment..." -ForegroundColor Yellow
if ($env:VIRTUAL_ENV) {
    Write-Host "✓ Virtual environment active: $env:VIRTUAL_ENV" -ForegroundColor Green
} else {
    Write-Host "⚠ No virtual environment active" -ForegroundColor Yellow
    Write-Host "  Recommended: Create and activate venv before continuing" -ForegroundColor Yellow
}
Write-Host ""

# Check dependencies
Write-Host "Checking dependencies..." -ForegroundColor Yellow
if (Test-Path "requirements.txt") {
    Write-Host "✓ requirements.txt found" -ForegroundColor Green
    
    # Check if packages are installed
    $packagesInstalled = $true
    try {
        python -c "import django; import catboost; import pandas; import numpy" 2>&1 | Out-Null
        Write-Host "✓ Key packages installed" -ForegroundColor Green
    } catch {
        Write-Host "⚠ Some packages missing" -ForegroundColor Yellow
        $packagesInstalled = $false
    }
} else {
    Write-Host "✗ requirements.txt not found!" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Check database
Write-Host "Checking database settings..." -ForegroundColor Yellow
if (Test-Path "smart_enrollment\settings.py") {
    Write-Host "✓ settings.py found" -ForegroundColor Green
    Write-Host "  Make sure MySQL is running and database exists" -ForegroundColor Yellow
} else {
    Write-Host "✗ settings.py not found!" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Menu
Write-Host "What would you like to do?" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Install/Update dependencies" -ForegroundColor White
Write-Host "2. Run database migrations" -ForegroundColor White
Write-Host "3. Create superuser" -ForegroundColor White
Write-Host "4. Start development server" -ForegroundColor White
Write-Host "5. Export training data (CSV)" -ForegroundColor White
Write-Host "6. Train CatBoost model" -ForegroundColor White
Write-Host "7. Run all setup steps (1-3)" -ForegroundColor White
Write-Host "8. Exit" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Enter your choice (1-8)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "Installing dependencies..." -ForegroundColor Yellow
        pip install -r requirements.txt
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ Dependencies installed successfully!" -ForegroundColor Green
        } else {
            Write-Host "✗ Installation failed" -ForegroundColor Red
        }
    }
    
    "2" {
        Write-Host ""
        Write-Host "Running migrations..." -ForegroundColor Yellow
        python manage.py migrate
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ Migrations completed!" -ForegroundColor Green
        } else {
            Write-Host "✗ Migrations failed - check database connection" -ForegroundColor Red
        }
    }
    
    "3" {
        Write-Host ""
        Write-Host "Creating superuser..." -ForegroundColor Yellow
        python manage.py createsuperuser
        Write-Host ""
    }
    
    "4" {
        Write-Host ""
        Write-Host "Starting development server..." -ForegroundColor Yellow
        Write-Host "Server will be available at: http://127.0.0.1:8000/" -ForegroundColor Green
        Write-Host "Admin panel: http://127.0.0.1:8000/admin/" -ForegroundColor Green
        Write-Host "API docs: http://127.0.0.1:8000/api/" -ForegroundColor Green
        Write-Host ""
        Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
        Write-Host ""
        python manage.py runserver
    }
    
    "5" {
        Write-Host ""
        Write-Host "Exporting training data..." -ForegroundColor Yellow
        python manage.py export_training_csv
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ Data exported to training_data.csv" -ForegroundColor Green
            Write-Host "  Edit this file to add dropout labels" -ForegroundColor Yellow
        } else {
            Write-Host "✗ Export failed" -ForegroundColor Red
        }
    }
    
    "6" {
        Write-Host ""
        Write-Host "Training CatBoost model..." -ForegroundColor Yellow
        if (-not (Test-Path "training_data.csv")) {
            Write-Host "✗ training_data.csv not found!" -ForegroundColor Red
            Write-Host "  Run option 5 first to export data" -ForegroundColor Yellow
        } else {
            python train_dropout_model.py
            if ($LASTEXITCODE -eq 0) {
                Write-Host "✓ Model training completed!" -ForegroundColor Green
                Write-Host "  Model saved to: enrollment_app/risk_model.cbm" -ForegroundColor Green
            } else {
                Write-Host "✗ Training failed" -ForegroundColor Red
            }
        }
    }
    
    "7" {
        Write-Host ""
        Write-Host "Running complete setup..." -ForegroundColor Cyan
        Write-Host ""
        
        # Step 1
        Write-Host "[1/3] Installing dependencies..." -ForegroundColor Yellow
        pip install -r requirements.txt
        Write-Host ""
        
        # Step 2
        Write-Host "[2/3] Running migrations..." -ForegroundColor Yellow
        python manage.py migrate
        Write-Host ""
        
        # Step 3
        Write-Host "[3/3] Creating superuser..." -ForegroundColor Yellow
        python manage.py createsuperuser
        Write-Host ""
        
        Write-Host "✓ Setup complete!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Next steps:" -ForegroundColor Cyan
        Write-Host "  - Start server: python manage.py runserver" -ForegroundColor White
        Write-Host "  - Visit admin: http://127.0.0.1:8000/admin/" -ForegroundColor White
        Write-Host "  - Add some student data" -ForegroundColor White
    }
    
    "8" {
        Write-Host ""
        Write-Host "Goodbye!" -ForegroundColor Cyan
        exit 0
    }
    
    default {
        Write-Host ""
        Write-Host "Invalid choice!" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "===================================" -ForegroundColor Cyan
Write-Host "Press any key to continue..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

