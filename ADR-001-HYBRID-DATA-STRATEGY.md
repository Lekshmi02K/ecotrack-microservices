# ADR-001: Hybrid Data Entry Strategy for EcoTrack Application

**Date:** April 11, 2026  
**Author:** EcoTrack Development Team  
**Status:** Accepted  
**Severity:** High (Architectural Decision)

---

## 1. PROBLEM STATEMENT

The EcoTrack application needs to address conflicting requirements for test data management:

- **UAT Requirement:** Need realistic, user-validated data for staging/production-like testing
- **CI/CD Requirement:** Need automated, repeatable test fixtures for continuous integration pipelines
- **Load Testing Requirement:** Need bulk data generation for performance and scalability testing
- **Development Requirement:** Need flexible data generation for rapid development cycles
- **Journal/Paper Requirement:** Need to document architectural patterns for academic submission

**Key Challenge:** A single data entry approach cannot satisfy all requirements optimally.

---

## 2. CONTEXT & CONSTRAINTS

### Current State
- Monolithic application (mono_app.py) with manual form-based entry
- Microservices architecture (user-service, data-service) with automatic generation
- Shared SQLite database (shared_ecotrack.db)
- Flask-based web framework
- Session-based authentication

### Design Goals
1. Support realistic UAT scenarios
2. Enable continuous integration testing
3. Maintain code quality and testability
4. Document architectural patterns
5. Separate concerns between manual and automated workflows

### Constraints
- Single database for both monolithic and microservices versions
- Limited infrastructure (local development environment)
- Need to demonstrate professional DevOps practices
- Must provide journal-level documentation

---

## 3. SOLUTION: HYBRID APPROACH

### 3.1 Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     EcoTrack Platform                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌────────────────────┐          ┌────────────────────┐     │
│  │   Monolithic App   │          │   User Service     │     │
│  │  (Manual Entry)    │          │  (Auto Generation) │     │
│  │   mono_app.py      │          │   user-service/    │     │
│  │                    │          │   app.py           │     │
│  │  POST /log         │          │  POST /log         │     │
│  │  (form-based)      │          │  (auto-generated)  │     │
│  │                    │          │  POST /seed        │     │
│  └────────────────────┘          └────────────────────┘     │
│           │                               │                  │
│           └───────────────┬───────────────┘                  │
│                           │                                  │
│                 ┌─────────▼──────────┐                       │
│                 │  Data Service      │                       │
│                 │  data-service/     │                       │
│                 │  app.py            │                       │
│                 │                    │                       │
│                 │  POST /log         │ Manual Entry         │
│                 │  POST /bulk-load   │ Auto Generation      │
│                 │  POST /clear-logs  │ Reset/Testing        │
│                 │  GET /logs         │ Retrieval            │
│                 └─────────┬──────────┘                       │
│                           │                                  │
│                 ┌─────────▼──────────┐                       │
│                 │  SQLite Database   │                       │
│                 │  shared_ecotrack   │                       │
│                 │  .db               │                       │
│                 │                    │                       │
│                 │  users table       │                       │
│                 │  logs table        │                       │
│                 │  baseline table    │                       │
│                 └────────────────────┘                       │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 Implementation Details

#### A. Monolithic App (Manual Entry)
- **File:** `monolithic-version/mono_app.py`
- **Entry Point:** HTML forms in mono_profile.html
- **Workflow:**
  1. User navigates to `/profile/<user_id>`
  2. Fills out "Log Resource Usage" form (manual entry)
  3. POST request sends data to `/log` endpoint
  4. Data is validated and stored in database
  5. Page refreshes to show updated baseline comparison and chart

**Benefits:**
- Realistic user behavior patterns
- Real-world edge case testing
- Suitable for UAT
- Validates business rules naturally

**Use Cases:**
- Development workflow testing
- User acceptance testing (UAT)
- Staging environment validation
- Manual regression testing

#### B. User Service (Auto-Generation)
- **File:** `user-service/app.py` + `user-service/templates/index.html`
- **Manual Entry:** `/log` endpoint (form-based)
- **Auto-Generation:** `/seed` button (one-click generation)
- **Workflow:**
  1. Select user from dropdown
  2. Click "Seed Test Data" button
  3. JavaScript calls `/bulk-load` endpoint
  4. Data service generates 10 test records
  5. Chart updates with new data

**Benefits:**
- Rapid test data generation
- Repeatable and automated
- Suitable for CI/CD
- Enables load testing

**Use Cases:**
- Continuous integration pipelines
- Automated regression testing
- Performance/load testing
- Development acceleration

#### C. Data Service (Shared Persistence)
- **File:** `data-service/app.py`
- **New Endpoints:**
  ```
  POST /log                → Accept manual entries
  POST /bulk-load          → Generate test data
  POST /clear-logs         → Reset database (testing only)
  GET /logs                → Retrieve all logs
  ```

**Features:**
- Centralized data persistence
- Supports both manual and automated entry
- Environment-aware behavior
- Proper error handling and logging

---

## 4. IMPLEMENTATION ARTIFACTS

### 4.1 Code Changes

**Data Service:**
```python
@app.route('/bulk-load', methods=['POST'])
def bulk_load():
    """Generate test data for automated testing - DEV/TEST ONLY"""
    # Generates random energy/water values
    # Supports configurable count parameter
    # Returns success message with count

@app.route('/clear-logs', methods=['POST'])
def clear_logs():
    """Clear all logs - DEV/TEST ONLY"""
    # Removes all ResourceLog entries
    # Used for resetting test environments
```

**User Service:**
```html
<button onclick="seedTestData()">📊 Seed Test Data (Dev Only)</button>

<script>
async function seedTestData() {
    // Calls data-service /bulk-load endpoint
    // Updates chart with new data
    // Provides user feedback
}
</script>
```

**Mono App:**
```python
"""
Architecture documentation at module level
Describes manual entry strategy and design rationale
"""
```

### 4.2 Configuration Files

**config.json:** Environment-specific feature toggles
```json
{
  "development": {
    "auto_generate": true,
    "seed_data_enabled": true
  },
  "production": {
    "auto_generate": false,
    "seed_data_enabled": false
  }
}
```

### 4.3 Automation Scripts

**test-seed.sh:** Bash script for CI/CD pipeline
- Clears existing test data
- Seeds users 1, 2, 3 with 15 logs each
- Total: 45 test fixtures
- Used in automated testing workflows

---

## 5. BENEFITS & TRADE-OFFS

### Benefits ✅

| Benefit | Manual | Auto | Combined |
|---------|--------|------|----------|
| Realistic UAT | ✅ High | ❌ Low | ✅ High |
| CI/CD Automation | ❌ Low | ✅ High | ✅ High |
| Repeatable Testing | ❌ Low | ✅ High | ✅ High |
| Business Logic Validation | ✅ High | ❌ Low | ✅ High |
| Performance Testing | ❌ Low | ✅ High | ✅ High |
| Development Speed | ❌ Slow | ✅ Fast | ✅ Fast |
| **Overall Coverage** | ❌ Partial | ❌ Partial | ✅ Complete |

### Trade-offs ⚠️

1. **Code Complexity:** More endpoints = more maintenance
2. **Configuration:** Different behaviors per environment
3. **Testing:** Need to test both paths
4. **Documentation:** Must clearly mark dev-only endpoints

### Mitigations

- Clear endpoint documentation and comments
- Environment-based feature toggles
- Comprehensive logging
- Test automation for both paths

---

## 6. DEPLOYMENT STRATEGY

### Environment-Based Behavior

```
Development (localhost)
├─ Manual entry: ✅ Enabled
├─ Auto-generation: ✅ Enabled
├─ Seed buttons: ✅ Visible (disabled via CSS in prod)
└─ Clear-logs: ✅ Available

Staging (pre-production)
├─ Manual entry: ✅ Enabled
├─ Auto-generation: ❌ Disabled
├─ Seed buttons: ❌ Hidden
└─ Clear-logs: ❌ Disabled

Production
├─ Manual entry: ✅ Enabled (real users only)
├─ Auto-generation: ❌ Disabled
├─ Seed buttons: ❌ Hidden
└─ Clear-logs: ❌ Disabled (unauthorized)
```

### CI/CD Pipeline Integration

```yaml
# Example GitHub Actions / Jenkins workflow
test:
  - name: Seed test data
    run: ./test-seed.sh
  
  - name: Run unit tests
    run: pytest tests/
  
  - name: Run integration tests
    run: pytest tests/integration/
  
  - name: Load testing
    run: ./load-test-script.sh
```

---

## 7. VALIDATION & TESTING

### Test Scenarios

**Manual Entry Testing:**
1. Register new user
2. Set baseline values manually
3. Log resource readings manually
4. Verify baseline comparison calculations
5. Confirm chart shows latest entry

**Auto-Generation Testing:**
1. Select user
2. Click "Seed Test Data"
3. Verify 10 records generated
4. Verify chart updates
5. Check data consistency

**Integration Testing:**
1. Manual entry in mono app
2. Auto-generation in user app
3. Both databases point to same records
4. Logs appear correctly in user app when created in mono app

---

## 8. JOURNAL/PAPER SECTION

### For Academic Submission

```markdown
## 8.1 Architectural Pattern Analysis

### Pattern Recognition: Hybrid Data Strategy

This project implements a **Hybrid Data Entry Pattern** combining:
- **Manual Entry Pattern:** Realistic user workflows
- **Data Generation Pattern:** Automated testing fixtures
- **Configuration Pattern:** Environment-aware behavior

### DevOps Best Practices Demonstrated

1. **Separation of Concerns**
   - Manual data path: User-facing, validated, UAT-focused
   - Automated data path: Test-facing, bulk-capable, CI/CD-friendly

2. **Environment Abstraction**
   - Configuration file drives behavior
   - No environment-specific code in application
   - Easy migration between environments

3. **Automation-Focused Testing**
   - Shell scripts for repeatable testing
   - Seed data generation for load testing
   - Continuous integration ready

4. **Scalability Pattern**
   - Bulk-load endpoint supports performance testing
   - Clear-logs endpoint enables test isolation
   - Shared database supports both architectures

### Comparison with Industry Standards

This pattern aligns with:
- **15-Factor App:** Configuration management
- **Testing Pyramid:** Unit + integration + E2E testing
- **Infrastructure as Code:** Automation scripts
- **GitOps:** Configuration-driven deployment
```

---

## 9. MONITORING & METRICS

### Key Metrics to Track

1. **Manual Entry Volume**
   - Logs per user per day
   - Average values vs baseline
   - Anomalies detection

2. **Test Data Usage**
   - Auto-generated vs real data ratio
   - CI/CD test coverage
   - Performance improvements

3. **System Health**
   - Data freshness
   - Endpoint response times
   - Error rates

---

## 10. FUTURE ENHANCEMENTS

### Phase 2 Considerations

1. **Authentication for Test Endpoints**
   - Restrict `/bulk-load` to authenticated admin users
   - Add rate limiting for `/clear-logs`

2. **Advanced Seeding**
   - Configurable data patterns
   - Time-series data generation
   - Realistic anomalies

3. **Metrics & Analytics**
   - Test data generation metrics
   - Coverage analysis
   - Performance baselines

4. **Containerization**
   - Docker Compose with environment variables
   - Kubernetes deployment with ConfigMaps

---

## 11. DECISION OUTCOMES

### Accepted: ✅

The hybrid approach combining manual and automated data entry is **APPROVED** for:
- Development environment (both enabled)
- Staging environment (manual only)
- Production environment (manual only)

### Implementation Timeline

- ✅ Phase 1 (Complete): Core implementation + endpoints
- ⏳ Phase 2 (Optional): Authentication + advanced seeding
- 🔮 Phase 3 (Future): Kubernetes integration + metrics

---

## 12. REFERENCES & DOCUMENTATION

- **Code:** See mono_app.py, user-service/app.py, data-service/app.py
- **Configuration:** config.json
- **Automation:** test-seed.sh
- **API Docs:** `/logs`, `/log`, `/bulk-load`, `/clear-logs`

---

## 13. APPROVAL & SIGN-OFF

| Role | Name | Date | Signature |
|------|------|------|-----------|
| Developer | EcoTrack Team | 2026-04-11 | ✅ |
| Architect | [To be determined] | - | ⏳ |
| DevOps Lead | [To be determined] | - | ⏳ |

---

**Document Version:** 1.0  
**Last Updated:** April 11, 2026  
**Next Review:** As needed based on implementation feedback

