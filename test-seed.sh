#!/bin/bash
###############################################################################
#                     EcoTrack Test Data Seeding Script                       #
#                    Automated Testing & CI/CD Support                        #
###############################################################################
#
# PURPOSE: Generate test data for automated testing in CI/CD pipelines
# USAGE: ./test-seed.sh
# ENVIRONMENT: Development/Testing only (not for production)
#
###############################################################################

BASE_URL="http://localhost:5002"

echo "╔════════════════════════════════════════╗"
echo "║   EcoTrack Test Data Seeding Script    ║"
echo "║   Generating automated test fixtures   ║"
echo "╚════════════════════════════════════════╝"
echo ""

# Check if data service is running
echo "🔍 Checking if data-service is running at $BASE_URL..."
if ! curl -s "$BASE_URL/" > /dev/null 2>&1; then
    echo "❌ Error: Data service not running at $BASE_URL"
    echo "   Start the data service first: python data-service/app.py"
    exit 1
fi
echo "✅ Data service is online"
echo ""

# Clear existing test data
echo "🧹 Clearing existing logs..."
CLEAR_RESPONSE=$(curl -s -X POST "$BASE_URL/clear-logs" \
    -H "Content-Type: application/json")
echo "   Response: $CLEAR_RESPONSE"
echo ""

# Generate test data for each user
echo "🌱 Generating test data for users..."
echo ""

for user_id in 1 2 3; do
    echo "   📝 Generating 15 logs for User ID: $user_id..."
    
    SEED_RESPONSE=$(curl -s -X POST "$BASE_URL/bulk-load" \
        -H "Content-Type: application/json" \
        -d "{\"user_id\": $user_id, \"count\": 15}")
    
    echo "      ✅ $SEED_RESPONSE"
done

echo ""
echo "╔════════════════════════════════════════╗"
echo "║   ✅ Test Data Seeding Complete        ║"
echo "║   Generated 45 total test fixtures     ║"
echo "╚════════════════════════════════════════╝"
echo ""
echo "Next steps:"
echo "  1. Start mono app:   python monolithic-version/mono_app.py"
echo "  2. Start user app:   python user-service/app.py"
echo "  3. Access applications and verify charts display test data"
echo ""
