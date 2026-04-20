# EcoTrack Hybrid Data Strategy Implementation

## Overview

This document summarizes the implementation of a **Hybrid Data Entry Strategy** combining manual and automated approaches for the EcoTrack application.

---

## What Changed?

### 1. **Data Service Enhancements** (`data-service/app.py`)

**New Endpoints:**

#### `POST /bulk-load`
Generate test data automatically for CI/CD pipelines
```bash
curl -X POST http://localhost:5002/bulk-load \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "count": 10}'
```
**Response:**
```json
{
  "message": "Generated 10 test logs for user 1"
}
```

#### `POST /clear-logs`
Clear all logs (test/dev only)
```bash
curl -X POST http://localhost:5002/clear-logs
```
**Response:**
```json
{
  "message": "All logs cleared"
}
```

---

### 2. **User Service Updates** (`user-service/templates/index.html`)

**New Button:** "📊 Seed Test Data (Dev Only)"
- Click to auto-generate 10 test log entries
- Chart updates immediately
- Perfect for quick testing and demos

**JavaScript Function:** `seedTestData()`
- Calls `/bulk-load` endpoint
- Provides user feedback
- Automatically updates chart

---

### 3. **Monolithic App Documentation** (`monolithic-version/mono_app.py`)

Added comprehensive module-level documentation explaining:
- Architecture pattern (manual vs auto)
- Design rationale
- Use cases for each approach
- Comparison with user-service

```python
"""
EcoTrack Monolithic Application with manual data entry strategy...
"""
```

---

### 4. **Configuration File** (`config.json`)

Environment-aware toggles for feature management:
```json
{
  "environment": "development",
  "testing": {
    "auto_generate": true,
    "seed_data_enabled": true
  },
  "production": {
    "auto_generate": false,
    "seed_data_enabled": false
  }
}
```

---

### 5. **Automation Scripts**

#### **test-seed.sh** (Linux/Mac)
```bash
./test-seed.sh
```
- Clears existing data
- Seeds 3 users × 15 logs = 45 fixtures
- Suitable for CI/CD pipelines

#### **test-seed.ps1** (Windows PowerShell)
```powershell
PowerShell -ExecutionPolicy Bypass -File test-seed.ps1
```
- Windows-compatible version
- Same functionality as shell script
- Better for Windows CI/CD (Azure Pipelines, GitHub Actions)

---

### 6. **Architecture Decision Record** (`ADR-001-HYBRID-DATA-STRATEGY.md`)

Comprehensive documentation including:
- Problem statement
- Solution design
- Benefits & trade-offs
- Deployment strategy
- Journal/paper submission guidelines
- Future enhancements

**Perfect for your academic project review!**

---

## How to Use

### **Option 1: UI Button (Easiest)**

1. Start user-service: `python user-service/app.py`
2. Open browser: `http://localhost:5000`
3. Select a user from dropdown
4. Click **"📊 Seed Test Data"** button
5. Watch chart populate with 10 test logs

### **Option 2: Manual API Testing**

```bash
# Generate 10 logs for user 1
curl -X POST http://localhost:5002/bulk-load \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "count": 10}'

# Clear all logs
curl -X POST http://localhost:5002/clear-logs
```

### **Option 3: Automation Script**

**Windows (PowerShell):**
```powershell
PowerShell -ExecutionPolicy Bypass -File test-seed.ps1
```

**Linux/Mac (Bash):**
```bash
chmod +x test-seed.sh
./test-seed.sh
```

---

## Architecture Comparison

### Manual Entry (Monolithic App)

✅ **Best For:**
- User acceptance testing (UAT)
- Development workflows
- Staging environment
- Realistic data patterns

❌ **Not For:**
- Automated testing
- Load testing
- CI/CD pipelines
- Rapid data generation

### Auto-Generation (User Service)

✅ **Best For:**
- CI/CD pipelines
- Automated testing
- Load/performance testing
- Development acceleration

❌ **Not For:**
- Production (only test data)
- UAT (not realistic)
- Business validation
- Data accuracy testing

### Hybrid (Both Combined)

✅ **Best For:**
- Complete test coverage
- Both UAT and automation
- Professional DevOps setup
- Enterprise deployments

---

## Key Features

| Feature | Mono App | User App | Data Service |
|---------|----------|----------|--------------|
| Manual Entry | ✅ Form-based | ✅ Form-based | ✅ POST /log |
| Auto-Generation | ❌ No | ✅ UI Button | ✅ POST /bulk-load |
| Chart Display | ✅ Latest 6 logs | ✅ Latest entry | N/A |
| Baseline Tracking | ✅ Yes | ❌ No | N/A |
| Session Auth | ✅ Yes | ❌ No | N/A |
| User Management | ✅ Full | ✅ Basic | N/A |

---

## Testing Scenarios

### Scenario 1: Manual UAT Testing
1. Register new user
2. Set baseline via form
3. Log readings manually
4. Verify calculations
5. Compare with baseline

### Scenario 2: Automated Testing
1. Click "Seed Test Data"
2. Verify 10 records created
3. Check chart updates
4. Run assertions
5. Clear for next test

### Scenario 3: Load Testing
1. Generate 100+ logs via bulk-load
2. Monitor performance
3. Check response times
4. Validate data consistency

---

## File Structure

```
mainEcotrack/
├── config.json                           ← Environment toggles
├── test-seed.sh                         ← Linux/Mac automation
├── test-seed.ps1                        ← Windows automation
├── ADR-001-HYBRID-DATA-STRATEGY.md     ← Journal documentation
├── monolithic-version/
│   └── mono_app.py                     ← Added arch documentation
├── user-service/
│   └── templates/
│       └── index.html                  ← Added seed button
└── data-service/
    └── app.py                          ← Added 2 new endpoints
```

---

## For Your Project Journal

### Key Points to Include:

1. **Architecture Pattern**
   - Hybrid approach combining manual and automated
   - Addresses real-world DevOps requirements
   - Professional enterprise pattern

2. **Benefits**
   - ✅ Realistic UAT workflows
   - ✅ Automated CI/CD support
   - ✅ Improved testing coverage
   - ✅ Load testing capability

3. **Implementation**
   - Data service endpoints for both paths
   - Monolithic app for manual entry (realistic)
   - Microservice for automation (scalable)
   - Configuration-driven behavior

4. **DevOps Practices Demonstrated**
   - Separation of concerns
   - Environment abstraction
   - Automation scripts
   - Infrastructure as code principles

5. **Comparison with Standards**
   - 15-Factor App compliance
   - Testing pyramid alignment
   - GitOps principles
   - CI/CD integration

---

## Next Steps

1. ✅ Test manual entry in mono app
2. ✅ Click "Seed Test Data" in user app
3. ✅ Review charts and data consistency
4. ✅ Run automation scripts
5. ✅ Document findings in journal
6. ✅ Include ADR-001.md in appendix

---

## Troubleshooting

### "Data service not running"
```bash
python data-service/app.py
```

### "Seed button not working"
- Check browser console (F12)
- Verify data-service is on port 5002
- Check network tab for 404 errors

### "Charts showing no data"
- Click seed button first
- Refresh page (F5)
- Check database has records: `SELECT COUNT(*) FROM logs;`

### "Permission denied on script"
```powershell
# Windows
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope CurrentUser

# Linux/Mac
chmod +x test-seed.sh
```

---

## References

- **ADR Documentation:** `ADR-001-HYBRID-DATA-STRATEGY.md`
- **Configuration:** `config.json`
- **Endpoints:** `data-service/app.py`
- **UI Components:** `user-service/templates/index.html`
- **Architecture Code:** `monolithic-version/mono_app.py`

---

## Questions?

Refer to the comprehensive ADR-001 document for detailed information on:
- Architecture decisions
- Design rationale
- Future enhancements
- Industry best practices alignment

---

**Document Version:** 1.0  
**Date:** April 11, 2026  
**Purpose:** Implementation guide for hybrid data strategy

