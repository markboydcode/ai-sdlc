# Test Suite Documentation

## Overview
Comprehensive pytest test suite for the Flask To-Do API with full CRUD and authentication testing.

## Test Files

### 1. `test_datastore.py` - DataStore Unit Tests (31 tests)

#### Create Operations (5 tests)
- Single item creation with auto-increment ID
- Multiple items with sequential ID generation
- Error handling for empty/None names
- Return value structure validation

#### Read Operations (4 tests)
- Get all items from empty store
- Get single item
- Get multiple items with correct data
- Verify return type is list

#### Update Operations (6 tests)
- Update existing item name
- Persist updates across store accesses
- Error handling for nonexistent items
- Graceful handling of empty/None names
- Multiple independent item updates

#### Delete Operations (5 tests)
- Delete existing item
- Error handling for nonexistent items
- Delete from multiple items
- Verify return value is None
- Prevent double deletion (KeyError)

#### Search Operations (8 tests)
- Return all items on empty query
- Case-insensitive substring matching
- Multiple matches in results
- No matches return empty list
- Empty store handling
- Partial word matching
- Correct result structure validation
- Search after updates

#### Integration Tests (3 tests)
- Full CRUD workflow
- ID increment persistence after deletion
- Search accuracy after updates

---

### 2. `test_app.py` - Flask Integration Tests (43 tests)

#### GET /items (5 tests)
- ✅ Success with valid auth
- ✅ Returns correct item data
- ✅ Auth failure: missing header
- ✅ Auth failure: wrong token
- ✅ Auth failure: malformed header

#### POST /items (7 tests)
- ✅ Successful creation with 201 status
- ✅ Auto-incrementing IDs
- ✅ Auth failure: no header
- ✅ Auth failure: wrong token
- ✅ Error handling: missing name field
- ✅ Error handling: empty name
- ✅ Response includes id and name

#### PATCH /items/<id> (7 tests)
- ✅ Successful update with 200 status
- ✅ Updates persist across requests
- ✅ Error handling: nonexistent item (500)
- ✅ Auth failure: no header
- ✅ Auth failure: wrong token
- ✅ Empty name doesn't update item
- ✅ Multiple independent updates

#### DELETE /items/<id> (7 tests)
- ✅ Successful deletion with 204 status
- ✅ Item actually removed from store
- ✅ Error handling: nonexistent item (404)
- ✅ Auth failure: no header
- ✅ Auth failure: wrong token
- ✅ Delete from multiple items
- ✅ Prevent double deletion (404)

#### GET /items/count (5 tests)
- ✅ Empty store returns 0
- ✅ Correct count with multiple items
- ✅ Count decreases after deletion
- ✅ Auth failure: no header
- ✅ Auth failure: wrong token

#### GET /items/search (9 tests)
- ✅ No query parameter returns all items
- ✅ Substring matching with query
- ✅ Case-insensitive search
- ✅ Multiple matching results
- ✅ No matching results
- ✅ Empty query parameter behavior
- ✅ Auth failure: no header
- ✅ Auth failure: wrong token
- ✅ Partial word matching

#### End-to-End Workflow Tests (3 tests)
- ✅ Full CRUD workflow (Create → Read → Update → Search → Delete)
- ✅ Multiple authenticated users see shared data
- ✅ All endpoints require valid authentication

---

## Test Execution

Run all tests:
```bash
python -m pytest app/test_datastore.py app/test_app.py -v
```

Run DataStore tests only:
```bash
python -m pytest app/test_datastore.py -v
```

Run Flask integration tests only:
```bash
python -m pytest app/test_app.py -v
```

Run with coverage report:
```bash
python -m pytest app/test_datastore.py app/test_app.py --cov=app --cov-report=html
```

---

## Test Results Summary

**Total Tests: 74**
- DataStore Unit Tests: 31
- Flask Integration Tests: 43
- All tests passing ✅

---

## Key Testing Features

### Authentication Testing
- Every endpoint is tested with:
  - Valid bearer token (`Bearer secret-token`)
  - Missing Authorization header
  - Invalid/wrong token
  - Malformed header

### Error Handling
- Empty/None inputs validation
- Nonexistent resource handling (404, 500)
- Proper HTTP status codes
- JSON error messages

### Data Persistence
- Verify changes persist across requests
- ID auto-increment behavior
- State isolation between tests via fixtures

### Edge Cases
- Empty store operations
- Case-insensitive search
- Substring matching
- Multiple concurrent modifications
- Double delete prevention
