# Quick Reference Card

## 🚀 Quick Start (5 minutes)

```bash
# 1. Activate environment
source py_env/bin/activate    # Linux/Mac
py_env\Scripts\activate       # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
cd app/
python app.py

# 4. In another terminal, test it
curl -H "Authorization: Bearer secret-token" \
  http://localhost:5000/items
```

---

## 📝 Common Commands

### Running the App
```bash
cd app/
python app.py
```

### Running Tests
```bash
# All tests
pytest app/test_*.py -v

# Specific file
pytest app/test_datastore.py -v

# Specific test
pytest app/test_datastore.py::TestDataStoreCreate::test_create_single_item -v

# With coverage
pytest app/test_*.py --cov=app
```

### API Calls with curl

```bash
# Create item
curl -X POST http://localhost:5000/items \
  -H "Authorization: Bearer secret-token" \
  -H "Content-Type: application/json" \
  -d '{"name":"Buy milk"}'

# List items
curl http://localhost:5000/items \
  -H "Authorization: Bearer secret-token"

# Update item (ID 1)
curl -X PATCH http://localhost:5000/items/1 \
  -H "Authorization: Bearer secret-token" \
  -H "Content-Type: application/json" \
  -d '{"name":"Updated task"}'

# Delete item (ID 1)
curl -X DELETE http://localhost:5000/items/1 \
  -H "Authorization: Bearer secret-token"

# Search items
curl "http://localhost:5000/items/search?q=buy" \
  -H "Authorization: Bearer secret-token"

# Count items
curl http://localhost:5000/items/count \
  -H "Authorization: Bearer secret-token"
```

---

## 🔑 Important Token

**Valid Token**: `Bearer secret-token`

All API requests must include:
```
Authorization: Bearer secret-token
```

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `app/app.py` | Flask routes & endpoints |
| `app/datastore.py` | Data storage & CRUD logic |
| `app/auth.py` | Authentication decorator |
| `app/test_*.py` | All tests (176+ tests) |

---

## 🔌 API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/items` | List all items |
| POST | `/items` | Create item |
| PATCH | `/items/<id>` | Update item |
| DELETE | `/items/<id>` | Delete item |
| GET | `/items/count` | Get count |
| GET | `/items/search?q=...` | Search items |

---

## 🧪 Test Structure (176 tests)

| File | Tests | Focus |
|------|-------|-------|
| `test_datastore.py` | 31 | CRUD + search logic |
| `test_app.py` | 43 | API endpoints |
| `test_auth.py` | 31 | Auth decorator |
| `test_app_errors.py` | 37 | Error handling |
| `test_edge_cases.py` | 35 | Edge cases & security |

---

## 📊 Project Structure

```
app/
├── app.py              ← Flask routes
├── datastore.py        ← Business logic
├── auth.py             ← Authentication
├── test_datastore.py   ← DataStore tests
├── test_app.py         ← API tests
├── test_auth.py        ← Auth tests
├── test_app_errors.py  ← Error tests
└── test_edge_cases.py  ← Edge case tests
```

---

## 🛠️ DataStore API

```python
from datastore import DataStore

store = DataStore()

# Create
item = store.create("Task name")
# Returns: {"id": 1, "name": "Task name"}

# Read all
items = store.get_all()
# Returns: [{"id": 1, "name": "Task name"}, ...]

# Update
updated = store.update(1, "New name")
# Returns: {"id": 1, "name": "New name"}

# Delete
store.delete(1)
# No return value, raises KeyError if not found

# Search
results = store.search("keyword")
# Returns: [{"id": 1, "name": "..."}, ...]
```

---

## ✅ HTTP Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK | Search returned results |
| 201 | Created | Item created |
| 204 | No Content | Item deleted |
| 400 | Bad Request | Invalid JSON |
| 401 | Unauthorized | Missing token |
| 404 | Not Found | Item doesn't exist |
| 415 | Wrong Content-Type | Missing JSON header |
| 500 | Server Error | Unhandled exception |

---

## 🔍 Search Behavior

```bash
# Case-insensitive (all equivalent)
?q=buy
?q=BUY
?q=Buy

# Substring matching
# Item: "Buy groceries"
# "buy" ✅, "groc" ✅, "cerie" ✅, "xyz" ❌

# Special characters treated literally (not regex)
# "." = literal dot (not "any character")
# "*" = literal asterisk (not "repeat")
# "[0]" = literal brackets (not "character class")
```

---

## 🐛 Common Issues & Fixes

| Issue | Fix |
|-------|-----|
| Module not found | `pip install -r requirements.txt` |
| Port 5000 in use | Kill process or use `python app.py --port 5001` |
| Tests fail | Run: `pytest app/test_*.py -v` |
| Auth fails | Check token is `Bearer secret-token` (exact) |
| Search empty | Check case-insensitivity, substring matching rules |

---

## 📚 Documentation Files

- **ONBOARDING.md** ← You are here! Full setup guide
- **SEARCH_ENDPOINT.md** ← Detailed search API docs
- **app/TEST_DOCUMENTATION.md** ← Test coverage details
- **app/FIX_ISSUE_1.md** ← Known issues

---

## 💡 Tips

✅ Run tests after any change: `pytest app/test_*.py -v`
✅ Use `-s` flag to see print output: `pytest app/test_*.py -v -s`
✅ Check test files for usage examples
✅ Read error messages carefully - they're helpful!
✅ Ask team members when stuck

---

## 🔗 Useful Links

- **Full Onboarding**: [ONBOARDING.md](ONBOARDING.md)
- **Search Docs**: [SEARCH_ENDPOINT.md](SEARCH_ENDPOINT.md)
- **Test Guide**: [TEST_DOCUMENTATION.md](app/TEST_DOCUMENTATION.md)
- **Flask Docs**: https://flask.palletsprojects.com/
- **Pytest Docs**: https://docs.pytest.org/

---

**Need help? Check ONBOARDING.md or ask a team member!**
