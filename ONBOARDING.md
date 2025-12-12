# Developer Onboarding Guide

Welcome to the **ai-sdlc** project! This guide will help you get up and running quickly.

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Prerequisites](#prerequisites)
3. [Setup Instructions](#setup-instructions)
4. [Project Structure](#project-structure)
5. [Running the Application](#running-the-application)
6. [Running Tests](#running-tests)
7. [Key Concepts](#key-concepts)
8. [Common Workflows](#common-workflows)
9. [API Endpoints](#api-endpoints)
10. [Troubleshooting](#troubleshooting)

---

## 🎯 Project Overview

**ai-sdlc** is a Flask-based REST API for managing to-do items with the following features:

- **CRUD Operations**: Create, read, update, and delete to-do items
- **Search Functionality**: Case-insensitive substring search
- **Authentication**: Bearer token-based auth
- **In-Memory Storage**: DataStore class for item management
- **Comprehensive Testing**: 176+ unit & integration tests

### Tech Stack

- **Framework**: Flask (Python web framework)
- **Testing**: Pytest (unit & integration testing)
- **In-Memory DB**: Python dictionary-based DataStore
- **Auth**: Custom Bearer token decorator

---

## ✅ Prerequisites

Before you start, ensure you have:

- **Python 3.8+** (3.11 recommended)
- **pip** (Python package manager)
- **Git** (for cloning and version control)
- **Postman/curl** (for testing API endpoints)

### Check Your Setup

```bash
# Check Python version
python --version

# Check pip
pip --version

# Check Git
git --version
```

---

## 🚀 Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/skillrepos/ai-sdlc.git
cd ai-sdlc
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv py_env

# Activate it
# On Linux/Mac:
source py_env/bin/activate

# On Windows:
py_env\Scripts\activate
```

### 3. Install Dependencies

```bash
# Install required packages
pip install -r requirements.txt

# Or install specific packages:
pip install Flask>=2.0.0
pip install pytest>=7.0.0
```

### 4. Verify Installation

```bash
# Check Flask is installed
python -c "import flask; print(f'Flask {flask.__version__}')"

# Check pytest is installed
python -m pytest --version
```

### ✨ You're Ready!

Once setup is complete, you should see:
- Virtual environment activated (shell prompt shows `(py_env)`)
- No import errors when running Python commands

---

## 📁 Project Structure

```
ai-sdlc/
├── README.md                    # Main project documentation
├── ONBOARDING.md               # This file!
├── SEARCH_ENDPOINT.md          # Detailed search API docs
├── requirements.txt            # Python dependencies
├── LICENSE                     # MIT License
│
├── app/                        # Main application code
│   ├── app.py                  # Flask app & route definitions
│   ├── auth.py                 # Authentication decorator
│   ├── datastore.py            # In-memory data storage class
│   ├── chroma_db/              # Vector database (future feature)
│   │
│   ├── test_datastore.py       # DataStore unit tests (31 tests)
│   ├── test_app.py             # Flask endpoint tests (43 tests)
│   ├── test_auth.py            # Auth decorator tests (31 tests)
│   ├── test_app_errors.py      # Error handling tests (37 tests)
│   ├── test_edge_cases.py      # Edge case tests (35 tests)
│   ├── TEST_DOCUMENTATION.md   # Test coverage guide
│   └── FIX_ISSUE_1.md          # Known issues & fixes
│
├── extra/                      # Experimental/future modules
│   ├── search.py               # Semantic search (ChromaDB)
│   ├── index_code.py           # Code indexing (future)
│   ├── auth.py                 # Alternative auth impl
│   └── db.py                   # Database stub
│
├── scripts/                    # Utility scripts
│   ├── get-issue-info.sh       # GitHub API helper
│   ├── pysetup.sh              # Python setup script
│   ├── startOllama.sh          # LLM setup (future)
│   └── use-app.sh              # App launcher
│
├── images/                     # Documentation images
├── labs.md                     # Lab exercises
└── .devcontainer/              # GitHub Codespaces config
```

### 🔑 Key Files You'll Edit

| File | Purpose | When to Edit |
|------|---------|--------------|
| `app/app.py` | API endpoints | Adding/modifying routes |
| `app/datastore.py` | Data logic | Core business logic |
| `app/auth.py` | Authentication | Changing auth scheme |
| `app/test_*.py` | Tests | Adding test coverage |

---

## ▶️ Running the Application

### Start the Flask Server

```bash
cd app/
python app.py
```

**Expected Output:**
```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
```

### Test the API

In another terminal, test endpoints:

```bash
# List all items (requires auth)
curl -H "Authorization: Bearer secret-token" http://127.0.0.1:5000/items

# Create an item
curl -X POST http://127.0.0.1:5000/items \
  -H "Authorization: Bearer secret-token" \
  -H "Content-Type: application/json" \
  -d '{"name": "Buy groceries"}'

# Search items
curl "http://127.0.0.1:5000/items/search?q=buy" \
  -H "Authorization: Bearer secret-token"
```

### Stop the Server

Press `Ctrl+C` in the terminal running Flask.

---

## 🧪 Running Tests

### Run All Tests

```bash
cd /workspaces/ai-sdlc
python -m pytest app/test_*.py -v
```

**Output:**
```
============================= 176 passed in 0.42s =============================
```

### Run Specific Test File

```bash
# Unit tests only
python -m pytest app/test_datastore.py -v

# Auth tests
python -m pytest app/test_auth.py -v

# Edge cases
python -m pytest app/test_edge_cases.py -v
```

### Run Specific Test Class

```bash
python -m pytest app/test_app.py::TestListItemsEndpoint -v
```

### Run Single Test

```bash
python -m pytest app/test_datastore.py::TestDataStoreCreate::test_create_single_item -v
```

### Generate Coverage Report

```bash
python -m pytest app/test_*.py --cov=app --cov-report=html
# Open htmlcov/index.html in browser
```

### Test Output Options

```bash
# Show print statements
python -m pytest app/test_datastore.py -v -s

# Show full diffs
python -m pytest app/test_datastore.py -vv

# Stop on first failure
python -m pytest app/test_datastore.py -x

# Show only failed tests
python -m pytest app/test_*.py --lf
```

---

## 🧠 Key Concepts

### 1. **DataStore** (In-Memory Storage)

The `DataStore` class manages all items in memory:

```python
from datastore import DataStore

store = DataStore()

# Create
item = store.create("Buy milk")  # Returns: {"id": 1, "name": "Buy milk"}

# Read
all_items = store.get_all()      # Returns: [{"id": 1, "name": "Buy milk"}]

# Update
updated = store.update(1, "Buy milk and eggs")

# Delete
store.delete(1)

# Search
results = store.search("buy")    # Case-insensitive substring match
```

**Key Properties:**
- Auto-incrementing IDs (never reused)
- In-memory (lost on restart)
- Thread-safe for reads
- No persistence layer

### 2. **Authentication**

The `@requires_auth` decorator enforces Bearer token auth:

```python
from auth import requires_auth

@app.route('/items', methods=['GET'])
@requires_auth
def list_items():
    return jsonify(store.get_all()), 200
```

**Valid Token:** `Bearer secret-token`

**Missing token:** Returns 401 Unauthorized

### 3. **REST API Pattern**

The app follows REST conventions:

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `GET` | `/items` | List all items |
| `POST` | `/items` | Create item |
| `PATCH` | `/items/<id>` | Update item |
| `DELETE` | `/items/<id>` | Delete item |
| `GET` | `/items/count` | Get count |
| `GET` | `/items/search?q=...` | Search items |

### 4. **Error Handling**

Common HTTP status codes:

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK | Search successful |
| 201 | Created | Item created |
| 204 | No Content | Item deleted |
| 400 | Bad Request | Malformed JSON |
| 401 | Unauthorized | Missing auth token |
| 404 | Not Found | Item doesn't exist |
| 415 | Wrong Content-Type | Missing JSON header |
| 500 | Server Error | Uncaught exception |

---

## 🔄 Common Workflows

### Workflow 1: Adding a New Endpoint

**Goal:** Add `GET /items/<id>` to fetch single item

**Steps:**

1. **Add to `datastore.py`** (if needed):
   ```python
   def get_by_id(self, item_id):
       return self._items.get(item_id)
   ```

2. **Add to `app.py`**:
   ```python
   @app.route('/items/<int:item_id>', methods=['GET'])
   @requires_auth
   def get_item(item_id):
       item = store.get_by_id(item_id)
       if item is None:
           return jsonify({"error": "Item not found"}), 404
       return jsonify(item), 200
   ```

3. **Write tests** in `test_app.py`:
   ```python
   def test_get_item_success(self, client, auth_headers):
       # Create item
       # Fetch it
       # Verify response
   ```

4. **Run tests**:
   ```bash
   python -m pytest app/test_app.py -v
   ```

### Workflow 2: Fixing a Bug

**Goal:** Fix bug where search crashes on None query

**Steps:**

1. **Identify the issue**: Add test that reproduces bug
   ```python
   def test_search_with_none_query(self):
       results = store.search(None)  # This crashes
   ```

2. **Fix in code** (`datastore.py`):
   ```python
   def search(self, query: str = ""):
       if not query:  # Handles None and empty string
           return self.get_all()
   ```

3. **Verify test passes**:
   ```bash
   python -m pytest app/test_datastore.py::TestDataStoreSearch -v
   ```

4. **Run full test suite** to ensure no regressions:
   ```bash
   python -m pytest app/test_*.py -v
   ```

### Workflow 3: Enhancing an Existing Feature

**Goal:** Add pagination to `/items` endpoint

**Current state:**
```python
@app.route('/items', methods=['GET'])
@requires_auth
def list_items():
    return jsonify(store.get_all()), 200
```

**Enhanced version:**
```python
@app.route('/items', methods=['GET'])
@requires_auth
def list_items():
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)
    
    all_items = store.get_all()
    start = (page - 1) * limit
    end = start + limit
    
    return jsonify(all_items[start:end]), 200
```

**Test it:**
```bash
curl "http://localhost:5000/items?page=1&limit=5" \
  -H "Authorization: Bearer secret-token"
```

---

## 🔌 API Endpoints

### Complete Endpoint Reference

#### 1. List Items
```bash
GET /items
Authorization: Bearer secret-token
```

**Response:** `200 OK`
```json
[
  {"id": 1, "name": "Buy groceries"},
  {"id": 2, "name": "Pay bills"}
]
```

#### 2. Create Item
```bash
POST /items
Authorization: Bearer secret-token
Content-Type: application/json

{"name": "New task"}
```

**Response:** `201 Created`
```json
{"id": 3, "name": "New task"}
```

#### 3. Update Item
```bash
PATCH /items/1
Authorization: Bearer secret-token
Content-Type: application/json

{"name": "Updated task"}
```

**Response:** `200 OK`
```json
{"id": 1, "name": "Updated task"}
```

#### 4. Delete Item
```bash
DELETE /items/1
Authorization: Bearer secret-token
```

**Response:** `204 No Content`

#### 5. Count Items
```bash
GET /items/count
Authorization: Bearer secret-token
```

**Response:** `200 OK`
```json
{"count": 2}
```

#### 6. Search Items
```bash
GET /items/search?q=buy
Authorization: Bearer secret-token
```

**Response:** `200 OK`
```json
[
  {"id": 1, "name": "Buy groceries"}
]
```

**See:** [SEARCH_ENDPOINT.md](SEARCH_ENDPOINT.md) for detailed search documentation

---

## 🐛 Troubleshooting

### Issue 1: "ModuleNotFoundError: No module named 'flask'"

**Cause:** Flask not installed or wrong environment activated

**Solution:**
```bash
# Activate environment
source py_env/bin/activate  # Linux/Mac
py_env\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

### Issue 2: Port 5000 Already in Use

**Cause:** Flask already running or another app using port 5000

**Solution:**
```bash
# Find and kill process on port 5000
# Linux/Mac:
lsof -i :5000
kill -9 <PID>

# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Or use different port:
python -c "from app import app; app.run(port=5001)"
```

### Issue 3: Tests Fail with "Store not empty"

**Cause:** Tests contaminated by previous test state

**Solution:**
```bash
# Run with fresh environment
python -m pytest app/test_*.py --forked

# Or run single test
python -m pytest app/test_datastore.py::TestDataStoreCreate::test_create_single_item -v
```

### Issue 4: "Authorization: Bearer secret-token" Not Working

**Cause:** Wrong token or missing header

**Solution:**
```bash
# Verify token format (case-sensitive!)
curl -i http://localhost:5000/items \
  -H "Authorization: Bearer secret-token"

# Wrong: -H "Authorization: bearer secret-token"  (lowercase 'bearer')
# Wrong: -H "Authorization: Bearer wrongtoken"
# Wrong: (no Authorization header at all)
```

### Issue 5: Search Not Returning Expected Results

**Cause:** Case-sensitivity misunderstanding or substring vs. word matching

**Solution:**
```bash
# Search IS case-insensitive - these all work the same:
curl "http://localhost:5000/items/search?q=buy"
curl "http://localhost:5000/items/search?q=BUY"
curl "http://localhost:5000/items/search?q=Buy"

# Search IS substring matching - matches anywhere in name:
# Item: "Buy groceries"
# "buy" matches ✅
# "groc" matches ✅
# "cerie" matches ✅
# "xyz" does NOT match ❌
```

### Issue 6: JSON Parse Error

**Cause:** Invalid JSON in request body

**Solution:**
```bash
# Make sure JSON is valid
curl -X POST http://localhost:5000/items \
  -H "Authorization: Bearer secret-token" \
  -H "Content-Type: application/json" \
  -d '{"name": "Valid JSON"}'

# Wrong: -d '{name: "Missing quotes"}'
# Wrong: -d '{"name": "Trailing comma",}'
```

### Getting Help

If you're stuck:

1. **Check the logs**: Run tests with `-vv` for detailed output
2. **Read error messages carefully**: They usually indicate the problem
3. **Review test files**: They demonstrate correct usage
4. **Check documentation**: [SEARCH_ENDPOINT.md](SEARCH_ENDPOINT.md) for API details
5. **Ask in team chat**: Experienced developers can help debug

---

## 📚 Further Reading

- **API Details**: See [SEARCH_ENDPOINT.md](SEARCH_ENDPOINT.md)
- **Test Coverage**: See [app/TEST_DOCUMENTATION.md](app/TEST_DOCUMENTATION.md)
- **Flask Docs**: https://flask.palletsprojects.com/
- **Pytest Docs**: https://docs.pytest.org/

---

## ✨ Next Steps

Now that you're set up:

1. **Run the app**: `python app/app.py`
2. **Try the endpoints**: Use curl or Postman
3. **Run the tests**: `pytest app/test_*.py -v`
4. **Read the code**: Start with `app/app.py`, then `datastore.py`
5. **Make changes**: Try the workflows above
6. **Ask questions**: Reach out to the team!

---

## 🎓 Learning Paths

### Path 1: Backend API Development (2-3 hours)
1. Understand REST principles
2. Read `app.py` → understand routing
3. Read `datastore.py` → understand business logic
4. Add a new endpoint
5. Write tests for it

### Path 2: Testing (2 hours)
1. Read `test_datastore.py` → unit testing patterns
2. Read `test_app.py` → integration testing patterns
3. Run tests with `-vv` to see internals
4. Add test for an edge case
5. Verify it passes

### Path 3: Authentication & Security (1-2 hours)
1. Understand Bearer token auth
2. Read `auth.py` → decorator pattern
3. Read `test_auth.py` → security testing
4. Explore token validation edge cases
5. Document findings

---

## 💡 Tips for Success

- ✅ **Run tests frequently** - catches bugs early
- ✅ **Read existing tests** - best documentation
- ✅ **Use print statements** - `pytest app/test.py -s` shows them
- ✅ **Start small** - don't refactor everything at once
- ✅ **Ask for code review** - improves code quality
- ✅ **Document changes** - future you will thank you

---

**Happy coding! 🚀**

---

*Last updated: December 2025*
*Questions? Check the [README.md](README.md) or ask a team member!*
