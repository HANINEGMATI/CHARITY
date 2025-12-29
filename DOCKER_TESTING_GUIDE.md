# Testing ML Integration with Docker 🐳

## Quick Start Testing

### Option 1: Test Inside Running Container (Recommended)

```bash
# 1. Build and start the container
docker-compose up -d --build

# 2. Run the test script inside the container
docker-compose exec web python manage.py shell < test_prediction.py

# 3. View the logs
docker-compose logs web

# 4. Access the dashboard in your browser
# Go to: http://localhost:8000/ml/dashboard/
```

### Option 2: Interactive Testing

```bash
# 1. Start the container
docker-compose up -d

# 2. Open Django shell inside container
docker-compose exec web python manage.py shell

# 3. Run commands manually:
```

```python
from ml.utils import make_prediction

data = {
    "titre_clean": "association caritative pour enfants",
    "nature": "Association",
    "groupement": "Non",
    "position": "Locale",
    "type_voie": "Rue",
    "statut_commune_unite_urbaine": "Urbaine",
    "taille_unite_urbaine": 120000,
    "age": 10,
    "days_to_publication": 3,
    "titre_length": 38,
}

result = make_prediction(data)
print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result.get('confidence')}")
```

### Option 3: One-Command Test

```bash
# Run test and see output immediately
docker-compose exec web python -c "
from ml.utils import make_prediction
data = {
    'titre_clean': 'association caritative pour enfants',
    'nature': 'Association',
    'groupement': 'Non',
    'position': 'Locale',
    'type_voie': 'Rue',
    'statut_commune_unite_urbaine': 'Urbaine',
    'taille_unite_urbaine': 120000,
    'age': 10,
    'days_to_publication': 3,
    'titre_length': 38,
}
result = make_prediction(data)
print('Prediction:', result['prediction'])
print('Confidence:', result.get('confidence'))
"
```

## Complete Testing Workflow

### Step 1: Initial Setup

```bash
# Make sure you're in the project directory
cd c:\Users\admin\Desktop\3ia\machine\Projet\charity-platform

# Check if .env file exists
ls .env  # or dir .env on Windows

# Build the Docker image
docker-compose build
```

### Step 2: Start Services

```bash
# Start in detached mode
docker-compose up -d

# OR start with logs visible
docker-compose up

# Check if container is running
docker-compose ps
```

### Step 3: Run Database Migrations

```bash
# Run migrations inside container
docker-compose exec web python manage.py makemigrations
docker-compose exec web python manage.py migrate

# Create superuser (optional)
docker-compose exec web python manage.py createsuperuser
```

### Step 4: Test the Model Loading

```bash
# Test 1: Check if model file exists
docker-compose exec web ls -la ml/classificationObjetSocial.joblib

# Test 2: Run the test script
docker-compose exec web python manage.py shell < test_prediction.py

# If the above doesn't work, try this alternative:
docker-compose exec web bash -c "cat test_prediction.py | python manage.py shell"
```

### Step 5: Test the Web Interface

```bash
# Make sure server is running
docker-compose logs -f web

# Open browser and go to:
# http://localhost:8000/ml/dashboard/

# You should see the dashboard with the prediction form
```

### Step 6: Manual Web Testing

1. **Access Dashboard**: http://localhost:8000/ml/dashboard/
2. **Click** "Lancer une Prédiction" button
3. **Fill the form** with test data:
   - Titre: "association caritative pour enfants"
   - Nature: Association
   - Groupement: Non
   - Position: Locale
   - Type de voie: Rue
   - Statut commune: Urbaine
   - Taille unité urbaine: 120000
   - Âge: 10
   - Jours jusqu'à publication: 3
4. **Click** "Faire la Prédiction"
5. **Check** the result displayed at the top

### Step 7: Check Logs for Errors

```bash
# View all logs
docker-compose logs web

# Follow logs in real-time
docker-compose logs -f web

# View last 50 lines
docker-compose logs --tail=50 web
```

## Troubleshooting Docker Issues

### Issue: Container won't start

```bash
# Check container status
docker-compose ps

# View error logs
docker-compose logs web

# Restart services
docker-compose restart

# Complete rebuild
docker-compose down
docker-compose up --build
```

### Issue: Model file not found

```bash
# Check if model file exists in container
docker-compose exec web ls -la ml/

# Check file permissions
docker-compose exec web ls -la ml/classificationObjetSocial.joblib

# If file is missing, it might not be copied. Check .dockerignore
docker-compose exec web find . -name "*.joblib"
```

### Issue: Import errors

```bash
# Check if packages are installed
docker-compose exec web pip list | grep -E "django|scikit|pandas|numpy"

# Reinstall requirements
docker-compose exec web pip install -r requirements.txt

# OR rebuild image
docker-compose build --no-cache
```

### Issue: Permission denied

```bash
# Fix permissions (run on host machine)
sudo chown -R $USER:$USER .

# OR run container as root
docker-compose exec -u root web bash
```

### Issue: Port already in use

```bash
# Check what's using port 8000
netstat -ano | findstr :8000  # Windows
# OR
lsof -i :8000  # Linux/Mac

# Stop the process or change port in docker-compose.yml:
# ports:
#   - "8001:8000"
```

## Advanced Testing Commands

### Run Specific Tests

```bash
# Test only the model loading
docker-compose exec web python -c "
from ml.utils import load_model
model = load_model()
print('Model type:', type(model).__name__)
print('Model loaded:', model is not None)
"

# Test data preparation
docker-compose exec web python -c "
from ml.utils import prepare_prediction_data
data = {'titre_clean': 'test', 'nature': 'Association', 'groupement': 'Non',
        'position': 'Locale', 'type_voie': 'Rue',
        'statut_commune_unite_urbaine': 'Urbaine',
        'taille_unite_urbaine': 100000, 'age': 5,
        'days_to_publication': 2, 'titre_length': 4}
df = prepare_prediction_data(data)
print('DataFrame shape:', df.shape)
print('Columns:', list(df.columns))
"
```

### Check Django Settings

```bash
# Open Django shell
docker-compose exec web python manage.py shell

# Then run:
from django.conf import settings
print(settings.BASE_DIR)
print(settings.INSTALLED_APPS)
```

### Test URL Routing

```bash
# Check URLs
docker-compose exec web python manage.py show_urls

# OR manually test
docker-compose exec web python -c "
from django.urls import reverse
print('Predict URL:', reverse('ml:predict'))
print('Dashboard URL:', reverse('ml:activity_dashboard'))
"
```

## Complete Test Script for Docker

Create and run this comprehensive test:

```bash
# Save this as docker_test.sh
cat > docker_test.sh << 'EOF'
#!/bin/bash
echo "🐳 Starting Docker ML Integration Tests..."
echo "=========================================="

echo "1. Building and starting containers..."
docker-compose up -d --build

echo "2. Waiting for container to be ready..."
sleep 5

echo "3. Running migrations..."
docker-compose exec -T web python manage.py migrate

echo "4. Testing model loading..."
docker-compose exec -T web python -c "
from ml.utils import model
if model:
    print('✓ Model loaded successfully')
else:
    print('✗ Model failed to load')
    exit(1)
"

echo "5. Testing prediction..."
docker-compose exec -T web python manage.py shell < test_prediction.py

echo "6. Checking web server..."
curl -f http://localhost:8000/ml/dashboard/ > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo "✓ Dashboard accessible"
else
    echo "✗ Dashboard not accessible"
fi

echo "=========================================="
echo "Tests complete! Access dashboard at:"
echo "http://localhost:8000/ml/dashboard/"
EOF

# Make it executable and run
chmod +x docker_test.sh
./docker_test.sh
```

## PowerShell Version (Windows)

```powershell
# Create docker_test.ps1
@"
Write-Host "🐳 Starting Docker ML Integration Tests..." -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

Write-Host "1. Building and starting containers..."
docker-compose up -d --build

Write-Host "2. Waiting for container to be ready..."
Start-Sleep -Seconds 5

Write-Host "3. Running migrations..."
docker-compose exec -T web python manage.py migrate

Write-Host "4. Testing model loading..."
docker-compose exec -T web python -c "from ml.utils import model; print('✓ Model loaded' if model else '✗ Failed')"

Write-Host "5. Testing prediction..."
Get-Content test_prediction.py | docker-compose exec -T web python manage.py shell

Write-Host "6. Checking web server..."
try {
    Invoke-WebRequest -Uri "http://localhost:8000/ml/dashboard/" -UseBasicParsing | Out-Null
    Write-Host "✓ Dashboard accessible" -ForegroundColor Green
} catch {
    Write-Host "✗ Dashboard not accessible" -ForegroundColor Red
}

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Tests complete! Access dashboard at:" -ForegroundColor Green
Write-Host "http://localhost:8000/ml/dashboard/" -ForegroundColor Yellow
"@ | Out-File -FilePath docker_test.ps1 -Encoding UTF8

# Run it
.\docker_test.ps1
```

## Quick Commands Reference

```bash
# Start everything
docker-compose up -d

# Stop everything
docker-compose down

# View logs
docker-compose logs -f

# Run test
docker-compose exec web python manage.py shell < test_prediction.py

# Open shell
docker-compose exec web python manage.py shell

# Restart
docker-compose restart

# Rebuild
docker-compose up -d --build

# Access dashboard
# http://localhost:8000/ml/dashboard/
```

## What to Expect

### ✅ Successful Test Output:

```
Testing ML Prediction Integration
==================================================
1. Testing model loading...
✓ Model loaded successfully
  Model type: SVC (or similar)

2. Testing prediction with sample data...
✓ Prediction successful!
  Prediction: [category_name]
  Confidence: 0.85

3. Testing data preparation...
✓ Data preparation successful!
  DataFrame shape: (1, 10)

==================================================
All tests passed! ✓
==================================================
```

### ❌ Failed Test - What to Check:

1. Model file location: `ml/classificationObjetSocial.joblib`
2. Python packages installed
3. Django settings correct
4. Container has access to files (volume mount)

---

**Ready to test!** Start with: `docker-compose up -d && docker-compose exec web python manage.py shell < test_prediction.py`
