# Quick Docker Test Commands for ML Integration

## 🚀 FASTEST WAY TO TEST (Copy-Paste These)

### 1. Start Everything

```powershell
docker-compose up -d --build
```

### 2. Run Migrations

```powershell
docker-compose exec web python manage.py migrate
```

### 3. Test the Model (Quick Test)

```powershell
docker-compose exec web python -c "from ml.utils import model; print('✓ Model Loaded' if model else '✗ Failed')"
```

### 4. Test Prediction (Full Test)

```powershell
Get-Content test_prediction.py | docker-compose exec -T web python manage.py shell
```

### 5. Open Dashboard

```
http://localhost:8000/ml/dashboard/
```

---

## 📋 Step-by-Step Manual Testing

### Option A: One Command at a Time (Windows PowerShell)

```powershell
# 1. Start containers
docker-compose up -d --build

# 2. Wait a moment
Start-Sleep -Seconds 5

# 3. Check container is running
docker-compose ps

# 4. Test model loading
docker-compose exec web python -c "from ml.utils import model; print('Model:', type(model).__name__ if model else 'Not loaded')"

# 5. Test full prediction
Get-Content test_prediction.py | docker-compose exec -T web python manage.py shell

# 6. View logs if there are errors
docker-compose logs web

# 7. Open your browser to:
# http://localhost:8000/ml/dashboard/
```

### Option B: Interactive Testing

```powershell
# 1. Start containers
docker-compose up -d

# 2. Open Django shell
docker-compose exec web python manage.py shell

# 3. Inside the shell, paste this:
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

---

## 🔥 SUPER QUICK TEST (All-in-One)

### PowerShell One-Liner

```powershell
docker-compose up -d --build; Start-Sleep 5; Get-Content test_prediction.py | docker-compose exec -T web python manage.py shell; Write-Host "`nOpen: http://localhost:8000/ml/dashboard/" -ForegroundColor Green
```

### Windows CMD One-Liner

```cmd
docker-compose up -d --build && timeout /t 5 && type test_prediction.py | docker-compose exec -T web python manage.py shell && echo Open: http://localhost:8000/ml/dashboard/
```

---

## 🧪 Verify Each Component

### Check 1: Container Running?

```powershell
docker-compose ps
# Should show "web" service as "Up"
```

### Check 2: Model File Exists?

```powershell
docker-compose exec web ls -la ml/classificationObjetSocial.joblib
# Should show the file details
```

### Check 3: Packages Installed?

```powershell
docker-compose exec web pip list | Select-String "django|scikit|pandas|numpy"
# Should show all required packages
```

### Check 4: URLs Configured?

```powershell
docker-compose exec web python manage.py shell -c "from django.urls import reverse; print(reverse('ml:predict'))"
# Should print: /ml/predict/
```

### Check 5: Web Server Running?

```powershell
curl http://localhost:8000/ml/dashboard/
# Should return HTML
```

---

## 🐛 Common Issues & Fixes

### Issue: "Container not found"

```powershell
docker-compose down
docker-compose up -d --build
```

### Issue: "Module not found"

```powershell
docker-compose exec web pip install -r requirements.txt
docker-compose restart
```

### Issue: "Model not loaded"

```powershell
# Check file exists
docker-compose exec web ls ml/classificationObjetSocial.joblib

# Check file is readable
docker-compose exec web file ml/classificationObjetSocial.joblib
```

### Issue: "Port 8000 already in use"

```powershell
# Option 1: Stop what's using it
netstat -ano | findstr :8000
# Then kill that process ID

# Option 2: Use different port
# Edit docker-compose.yml, change ports to "8001:8000"
# Then access at http://localhost:8001
```

### Issue: "Can't read test file"

```powershell
# Try alternative method
docker-compose exec web python << 'EOF'
from ml.utils import make_prediction
data = {"titre_clean": "test", "nature": "Association", "groupement": "Non", "position": "Locale", "type_voie": "Rue", "statut_commune_unite_urbaine": "Urbaine", "taille_unite_urbaine": 100000, "age": 5, "days_to_publication": 2, "titre_length": 4}
print(make_prediction(data))
EOF
```

---

## 📊 Expected Success Output

When you run the test, you should see:

```
==================================================
Testing ML Prediction Integration
==================================================

1. Testing model loading...
✓ Model loaded successfully
  Model type: SVC

2. Testing prediction with sample data...
✓ Prediction successful!
  Prediction: [CATEGORY_NAME]
  Confidence: 0.XX

3. Testing data preparation...
✓ Data preparation successful!
  DataFrame shape: (1, 10)
  Columns: [list of columns]

==================================================
All tests passed! ✓
==================================================
```

---

## 🎯 Complete Test Workflow

```powershell
# Copy and paste this entire block:

Write-Host "Starting ML Integration Test..." -ForegroundColor Cyan

# 1. Build & Start
Write-Host "`n1. Starting containers..." -ForegroundColor Yellow
docker-compose up -d --build

# 2. Wait
Write-Host "2. Waiting..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# 3. Migrate
Write-Host "3. Running migrations..." -ForegroundColor Yellow
docker-compose exec -T web python manage.py migrate --noinput

# 4. Test Model
Write-Host "`n4. Testing model..." -ForegroundColor Yellow
docker-compose exec -T web python -c "from ml.utils import model; print('✓ Model OK' if model else '✗ Failed')"

# 5. Test Prediction
Write-Host "`n5. Running prediction test..." -ForegroundColor Yellow
Get-Content test_prediction.py | docker-compose exec -T web python manage.py shell

# 6. Done
Write-Host "`n✅ Test complete!" -ForegroundColor Green
Write-Host "Open: http://localhost:8000/ml/dashboard/" -ForegroundColor Cyan
```

---

## 💡 Pro Tips

1. **View live logs**: `docker-compose logs -f web`
2. **Quick restart**: `docker-compose restart web`
3. **Clean rebuild**: `docker-compose down && docker-compose up -d --build`
4. **Shell access**: `docker-compose exec web bash`
5. **Run Django commands**: `docker-compose exec web python manage.py [command]`

---

**Need help?** Check logs with: `docker-compose logs web`
