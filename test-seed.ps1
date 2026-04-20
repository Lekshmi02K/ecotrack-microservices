# ╔════════════════════════════════════════════════════════════════╗
# ║          EcoTrack Test Data Seeding Script (PowerShell)          ║
# ║            Windows-Compatible Automated Testing                 ║
# ╚════════════════════════════════════════════════════════════════╝
#
# PURPOSE: Generate test data for automated testing in CI/CD pipelines
# USAGE: PowerShell -ExecutionPolicy Bypass -File test-seed.ps1
# ENVIRONMENT: Development/Testing only (not for production)
#

$BASE_URL = "http://localhost:5002"
$HEADERS = @{
    "Content-Type" = "application/json"
}

Write-Host "╔════════════════════════════════════════╗"
Write-Host "║   EcoTrack Test Data Seeding Script    ║"
Write-Host "║   Generating automated test fixtures   ║"
Write-Host "╚════════════════════════════════════════╝"
Write-Host ""

# Check if data service is running
Write-Host "🔍 Checking if data-service is running at $BASE_URL..."
try {
    $response = Invoke-WebRequest -Uri "$BASE_URL/" -ErrorAction Stop
    Write-Host "✅ Data service is online"
} catch {
    Write-Host "❌ Error: Data service not running at $BASE_URL"
    Write-Host "   Start the data service first: python data-service/app.py"
    exit 1
}
Write-Host ""

# Clear existing test data
Write-Host "🧹 Clearing existing logs..."
try {
    $clearResponse = Invoke-RestMethod -Uri "$BASE_URL/clear-logs" `
        -Method POST `
        -Headers $HEADERS
    Write-Host "   ✅ Response: $($clearResponse.message)"
} catch {
    Write-Host "   ⚠️  Warning: Could not clear logs: $($_.Exception.Message)"
}
Write-Host ""

# Generate test data for each user
Write-Host "🌱 Generating test data for users..."
Write-Host ""

for ($userid = 1; $userid -le 3; $userid++) {
    Write-Host "   📝 Generating 15 logs for User ID: $userid..."
    
    $body = @{
        user_id = $userid
        count = 15
    } | ConvertTo-Json
    
    try {
        $seedResponse = Invoke-RestMethod -Uri "$BASE_URL/bulk-load" `
            -Method POST `
            -Headers $HEADERS `
            -Body $body
        Write-Host "      ✅ $($seedResponse.message)"
    } catch {
        Write-Host "      ❌ Error: $($_.Exception.Message)"
    }
}

Write-Host ""
Write-Host "╔════════════════════════════════════════╗"
Write-Host "║   ✅ Test Data Seeding Complete        ║"
Write-Host "║   Generated 45 total test fixtures     ║"
Write-Host "╚════════════════════════════════════════╝"
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Start mono app:   python monolithic-version/mono_app.py"
Write-Host "  2. Start user app:   python user-service/app.py"
Write-Host "  3. Access applications and verify charts display test data"
Write-Host ""
Write-Host "Or use the Seed Test Data button in the user-service app UI!"
Write-Host ""
