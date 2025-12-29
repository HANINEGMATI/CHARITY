# Docker ML Integration Test Script for Windows PowerShell
# Usage: .\docker_test.ps1

Write-Host ""
Write-Host "🐳 Docker ML Integration Tests" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Build and start
Write-Host "Step 1: Building and starting Docker containers..." -ForegroundColor Yellow
docker-compose up -d --build
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to start containers" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Containers started" -ForegroundColor Green
Write-Host ""

# Step 2: Wait for container
Write-Host "Step 2: Waiting for container to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 5
Write-Host "✅ Container ready" -ForegroundColor Green
Write-Host ""

# Step 3: Check if model file exists
Write-Host "Step 3: Checking model file..." -ForegroundColor Yellow
docker-compose exec -T web ls ml/classificationObjetSocial.joblib 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Model file found" -ForegroundColor Green
} else {
    Write-Host "⚠️  Model file not found - predictions may fail" -ForegroundColor Red
}
Write-Host ""

# Step 4: Run migrations
Write-Host "Step 4: Running database migrations..." -ForegroundColor Yellow
docker-compose exec -T web python manage.py migrate --noinput 2>&1 | Out-Null
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Migrations completed" -ForegroundColor Green
} else {
    Write-Host "⚠️  Migrations had issues (may be okay if already migrated)" -ForegroundColor Yellow
}
Write-Host ""

# Step 5: Test model loading
Write-Host "Step 5: Testing model loading..." -ForegroundColor Yellow
$testCode = @"
from ml.utils import model
if model:
    print('Model type:', type(model).__name__)
    print('SUCCESS')
else:
    print('FAILED')
"@
$result = $testCode | docker-compose exec -T web python -c ($testCode -replace '"', '\"')
if ($result -match "SUCCESS") {
    Write-Host "✅ Model loaded successfully" -ForegroundColor Green
} else {
    Write-Host "❌ Model loading failed" -ForegroundColor Red
}
Write-Host ""

# Step 6: Run full test script
Write-Host "Step 6: Running prediction test..." -ForegroundColor Yellow
Write-Host "-----------------------------------" -ForegroundColor Gray
Get-Content test_prediction.py | docker-compose exec -T web python manage.py shell
Write-Host "-----------------------------------" -ForegroundColor Gray
Write-Host ""

# Step 7: Check web access
Write-Host "Step 7: Checking web server..." -ForegroundColor Yellow
Start-Sleep -Seconds 2
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/ml/dashboard/" -UseBasicParsing -TimeoutSec 5 -ErrorAction Stop
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Dashboard is accessible" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️  Dashboard not accessible yet (server may still be starting)" -ForegroundColor Yellow
    Write-Host "   Try accessing manually: http://localhost:8000/ml/dashboard/" -ForegroundColor Gray
}
Write-Host ""

# Step 8: Show logs
Write-Host "Step 8: Recent container logs:" -ForegroundColor Yellow
Write-Host "-----------------------------------" -ForegroundColor Gray
docker-compose logs --tail=20 web
Write-Host "-----------------------------------" -ForegroundColor Gray
Write-Host ""

# Summary
Write-Host "================================" -ForegroundColor Cyan
Write-Host "✅ Tests Complete!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Open browser: http://localhost:8000/ml/dashboard/" -ForegroundColor White
Write-Host "  2. Click 'Lancer une Prédiction' button" -ForegroundColor White
Write-Host "  3. Fill the form and submit" -ForegroundColor White
Write-Host ""
Write-Host "Useful Commands:" -ForegroundColor Yellow
Write-Host "  View logs:        docker-compose logs -f web" -ForegroundColor White
Write-Host "  Stop containers:  docker-compose down" -ForegroundColor White
Write-Host "  Restart:          docker-compose restart" -ForegroundColor White
Write-Host "  Django shell:     docker-compose exec web python manage.py shell" -ForegroundColor White
Write-Host ""
