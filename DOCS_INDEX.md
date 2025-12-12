# 📚 Documentation Index

Welcome to the **ai-sdlc** project documentation! Below is a guide to all available resources for different needs.

---

## 🎯 Quick Decision Guide

**I have 5 minutes:**
→ Read **[QUICK_START.md](QUICK_START.md)** - Get up and running immediately

**I'm new to the project:**
→ Read **[ONBOARDING.md](ONBOARDING.md)** - Complete setup and learning guide

**I need to use the Search API:**
→ Read **[SEARCH_ENDPOINT.md](SEARCH_ENDPOINT.md)** - Detailed API documentation

**I want to understand the tests:**
→ Read **[app/TEST_DOCUMENTATION.md](app/TEST_DOCUMENTATION.md)** - Test coverage guide

**I need to fix something:**
→ Read **[app/FIX_ISSUE_1.md](app/FIX_ISSUE_1.md)** - Known issues and fixes

---

## 📖 Documentation Files

### 1. **QUICK_START.md** (5 minutes read)
**For:** Developers in a hurry
- 5-minute quick start
- Common commands
- API endpoints reference
- Common issues & fixes
- Cheat sheet format

✅ **When to use:** Getting up to speed quickly, refreshing memory

---

### 2. **ONBOARDING.md** (20-30 minutes read)
**For:** New developers joining the team
- Complete project overview
- Step-by-step setup
- Project structure explanation
- How to run app & tests
- Key concepts (DataStore, Auth, REST)
- Common workflows (add endpoint, fix bug, enhance feature)
- Complete API reference
- Troubleshooting guide
- Learning paths
- Tips for success

✅ **When to use:** First day/week, comprehensive understanding needed

---

### 3. **SEARCH_ENDPOINT.md** (15 minutes read)
**For:** Using the Search API
- Endpoint overview
- Request parameters
- Response formats
- Behavior documentation (case-insensitivity, substring matching)
- Complete examples
- Edge cases
- Implementation details
- Test coverage matrix
- Performance characteristics
- Common use cases

✅ **When to use:** Building features that use search, API documentation needed

---

### 4. **app/TEST_DOCUMENTATION.md** (10 minutes read)
**For:** Understanding test coverage
- Test suite overview (176 tests!)
- Tests by category (DataStore, Flask, Auth, Errors, Edge Cases)
- Test execution guide
- Test results summary
- Key testing features

✅ **When to use:** Writing tests, understanding test coverage

---

### 5. **app/FIX_ISSUE_1.md**
**For:** Fixing known issues
- Known bugs and workarounds
- How to fix them

✅ **When to use:** Encountering known issues

---

## 🗺️ Documentation Map

```
QUICK_START.md
├─ Quick start commands
├─ API endpoints reference
├─ Common issues
└─ Links to detailed docs

ONBOARDING.md (Start here on Day 1)
├─ Project overview
├─ Setup instructions
├─ Project structure
├─ Running the app
├─ Running tests
├─ Key concepts
├─ Common workflows
├─ API endpoints
├─ Troubleshooting
└─ Learning paths

SEARCH_ENDPOINT.md (When building with Search)
├─ Endpoint details
├─ Request/response format
├─ Behavior documentation
├─ Examples
├─ Edge cases
├─ Test coverage
└─ Use cases

app/TEST_DOCUMENTATION.md (When writing tests)
├─ Test overview
├─ Test categories
├─ Execution guide
└─ Coverage summary

app/FIX_ISSUE_1.md (When things break)
└─ Known issues & fixes
```

---

## 🎓 Learning Paths

### Path 1: Get Running (15 minutes)
1. Read: **[QUICK_START.md](QUICK_START.md)**
2. Run: `source py_env/bin/activate`
3. Run: `pip install -r requirements.txt`
4. Run: `cd app && python app.py`
5. Test: `curl http://localhost:5000/items -H "Authorization: Bearer secret-token"`

### Path 2: Understand the Codebase (1 hour)
1. Read: **[ONBOARDING.md](ONBOARDING.md)** - Project Overview section
2. Read: [ONBOARDING.md](ONBOARDING.md) - Project Structure section
3. Read: [ONBOARDING.md](ONBOARDING.md) - Key Concepts section
4. Explore: `app/app.py` - read the code
5. Explore: `app/datastore.py` - understand business logic
6. Explore: `app/auth.py` - understand authentication

### Path 3: Add a Feature (2 hours)
1. Read: **[ONBOARDING.md](ONBOARDING.md)** - Common Workflows section
2. Read: **[ONBOARDING.md](ONBOARDING.md)** - API Endpoints section
3. Follow: Workflow 1 (Adding a new endpoint)
4. Write: New endpoint + tests
5. Verify: All tests pass with `pytest app/test_*.py -v`

### Path 4: Master the Search API (1.5 hours)
1. Read: **[SEARCH_ENDPOINT.md](SEARCH_ENDPOINT.md)** - Overview
2. Read: **[SEARCH_ENDPOINT.md](SEARCH_ENDPOINT.md)** - Behavior section
3. Read: **[SEARCH_ENDPOINT.md](SEARCH_ENDPOINT.md)** - Edge Cases section
4. Test: Try different search queries
5. Explore: **[SEARCH_ENDPOINT.md](SEARCH_ENDPOINT.md)** - Test Coverage section

### Path 5: Write Tests (2 hours)
1. Read: **[app/TEST_DOCUMENTATION.md](app/TEST_DOCUMENTATION.md)**
2. Read: `app/test_datastore.py` - understand unit testing
3. Read: `app/test_app.py` - understand integration testing
4. Write: Test for a new feature
5. Run: `pytest app/test_*.py -v`

---

## 🔍 Finding Information

**How do I...?**

| Question | Answer |
|----------|--------|
| Get the app running? | → [QUICK_START.md](QUICK_START.md) or [ONBOARDING.md](ONBOARDING.md#-setup-instructions) |
| Test the API? | → [QUICK_START.md](QUICK_START.md#-api-calls-with-curl) |
| Understand the code? | → [ONBOARDING.md](ONBOARDING.md#-key-concepts) |
| Add a new endpoint? | → [ONBOARDING.md](ONBOARDING.md#-common-workflows) |
| Use the search API? | → [SEARCH_ENDPOINT.md](SEARCH_ENDPOINT.md) |
| Write tests? | → [app/TEST_DOCUMENTATION.md](app/TEST_DOCUMENTATION.md) |
| Fix a bug? | → [ONBOARDING.md](ONBOARDING.md#-troubleshooting) |
| Run specific tests? | → [QUICK_START.md](QUICK_START.md#-running-tests) |
| Understand test coverage? | → [app/TEST_DOCUMENTATION.md](app/TEST_DOCUMENTATION.md) |

---

## 📊 Project Stats

| Metric | Value |
|--------|-------|
| Test Cases | 176 |
| Test Files | 5 |
| API Endpoints | 6 |
| Documentation Pages | 5 |
| Code Files | 3 (app.py, auth.py, datastore.py) |
| Lines of Code | ~300 |
| Lines of Tests | ~2000+ |
| Lines of Docs | ~2000+ |

---

## ✨ Key Features

✅ **Complete CRUD API** - Create, read, update, delete items
✅ **Search Functionality** - Case-insensitive substring search
✅ **Authentication** - Bearer token security
✅ **Comprehensive Tests** - 176 tests covering all functionality
✅ **Full Documentation** - Setup guides, API docs, test docs
✅ **Edge Case Testing** - Security, performance, boundary conditions
✅ **Error Handling** - Proper HTTP status codes and messages
✅ **Flask Framework** - Industry-standard Python web framework

---

## 🚀 Getting Started

**New to this project?**

1. **First:** Start with [QUICK_START.md](QUICK_START.md) (5 minutes)
2. **Then:** Read [ONBOARDING.md](ONBOARDING.md) (20 minutes)
3. **Next:** Run the app following [ONBOARDING.md](ONBOARDING.md#-running-the-application)
4. **Finally:** Explore the code and try the workflows

**Experienced and need to refresh?**

→ Check [QUICK_START.md](QUICK_START.md) for commands and endpoints

**Need to build with Search API?**

→ Read [SEARCH_ENDPOINT.md](SEARCH_ENDPOINT.md)

---

## 📞 Getting Help

**Can't find what you need?**

1. Check the [QUICK_START.md](QUICK_START.md) troubleshooting section
2. Read [ONBOARDING.md](ONBOARDING.md#-troubleshooting) for detailed solutions
3. Ask a team member

**Found an issue?**

1. Check [app/FIX_ISSUE_1.md](app/FIX_ISSUE_1.md) for known issues
2. Create a test case to reproduce it
3. Share findings with the team

---

## 📝 Document Status

| Document | Last Updated | Status | Coverage |
|----------|--------------|--------|----------|
| QUICK_START.md | Dec 2025 | ✅ Complete | Commands, endpoints, troubleshooting |
| ONBOARDING.md | Dec 2025 | ✅ Complete | Setup, concepts, workflows, API |
| SEARCH_ENDPOINT.md | Dec 2025 | ✅ Complete | API details, examples, edge cases |
| TEST_DOCUMENTATION.md | Dec 2025 | ✅ Complete | Test overview, coverage |
| FIX_ISSUE_1.md | Dec 2025 | ⚠️ As needed | Known issues |

---

## 🎯 Documentation Philosophy

This documentation is designed to:

✅ **Be comprehensive** - Covers all aspects from setup to advanced usage
✅ **Be accessible** - Easy to read, well-organized, example-heavy
✅ **Be practical** - Focus on what you need to do, not theory
✅ **Be linked** - Quick navigation between related topics
✅ **Be maintained** - Updated as the project evolves

---

**Happy coding! Start with [QUICK_START.md](QUICK_START.md) or [ONBOARDING.md](ONBOARDING.md) 🚀**

*Last updated: December 2025*
