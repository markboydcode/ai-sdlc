# API Documentation: Search Endpoint

## Endpoint: `GET /items/search`

### Overview
Search items by name substring (case-insensitive). This endpoint searches through all stored items and returns those whose names contain the provided query string.

### Authentication
**Required**: `Bearer secret-token`

```bash
curl -X GET "http://127.0.0.1:5000/items/search?q=buy" \
  -H "Authorization: Bearer secret-token"
```

### Request

#### Method
`GET`

#### Query Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `q` | string | No | `""` (empty) | Substring to search for (case-insensitive) |

#### Examples

**Search for items containing "buy":**
```
GET /items/search?q=buy
```

**Return all items (no filter):**
```
GET /items/search
GET /items/search?q=
```

**URL-encoded special characters:**
```
GET /items/search?q=hello%20world
GET /items/search?q=test%2Bitem
```

### Response

#### Success Response (200 OK)

**Content-Type**: `application/json`

**Body**: Array of matching items

```json
[
  {
    "id": 1,
    "name": "Buy groceries"
  },
  {
    "id": 3,
    "name": "Buy new shoes"
  }
]
```

#### No Matches Response (200 OK)

Returns empty array:

```json
[]
```

#### Unauthorized Response (401 Unauthorized)

```json
{
  "error": "Unauthorized"
}
```

### Behavior

#### Case-Insensitivity
Search is **case-insensitive** - the query and item names are both converted to lowercase for comparison.

```bash
# All these return the same results:
GET /items/search?q=buy
GET /items/search?q=BUY
GET /items/search?q=Buy
GET /items/search?q=bUy
```

#### Substring Matching
Search matches **any substring** within the item name, not just whole words.

| Item Name | Query | Match? |
|-----------|-------|--------|
| "Buy groceries" | "buy" | ✅ |
| "Buy groceries" | "groc" | ✅ |
| "Buy groceries" | "eries" | ✅ |
| "Buy groceries" | "xyz" | ❌ |

#### Query Processing
- Leading and trailing whitespace is **stripped** from the query
- Empty queries return **all items**
- Special regex characters are treated as **literal characters** (not patterns)

```bash
# These are equivalent (whitespace stripped):
GET /items/search?q=buy
GET /items/search?q=%20buy%20
GET /items/search?q=%09buy%09

# Search for literal dot (not regex)
GET /items/search?q=file.txt
```

#### Result Ordering
Results are returned in **insertion order** (by ID), not by match relevance.

```bash
# If items 1, 3, 5 match the query, they're returned in that order:
# [item_1, item_3, item_5]
```

#### Duplicates
If multiple items have the same name and match the query, **all are returned**.

```bash
# Item 1: "Task"
# Item 2: "Task"
# Item 3: "Other"
GET /items/search?q=task
# Returns: [item_1, item_2]
```

### Examples

#### Example 1: Search with Results

**Request:**
```bash
curl -X GET "http://127.0.0.1:5000/items/search?q=buy" \
  -H "Authorization: Bearer secret-token"
```

**Response:**
```json
HTTP/1.1 200 OK
Content-Type: application/json

[
  {"id": 1, "name": "Buy groceries"},
  {"id": 2, "name": "Buy milk"},
  {"id": 5, "name": "Buy textbook"}
]
```

#### Example 2: Search with No Results

**Request:**
```bash
curl -X GET "http://127.0.0.1:5000/items/search?q=nonexistent" \
  -H "Authorization: Bearer secret-token"
```

**Response:**
```json
HTTP/1.1 200 OK
Content-Type: application/json

[]
```

#### Example 3: Empty Query (Return All)

**Request:**
```bash
curl -X GET "http://127.0.0.1:5000/items/search" \
  -H "Authorization: Bearer secret-token"
```

**Response:**
```json
HTTP/1.1 200 OK
Content-Type: application/json

[
  {"id": 1, "name": "Buy groceries"},
  {"id": 2, "name": "Pay bills"},
  {"id": 3, "name": "Clean house"}
]
```

#### Example 4: Missing Authorization

**Request:**
```bash
curl -X GET "http://127.0.0.1:5000/items/search?q=buy"
```

**Response:**
```json
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "error": "Unauthorized"
}
```

### Edge Cases

#### Special Characters in Query
Regex characters are treated literally:

```bash
# Search for literal dot (not regex "any character")
GET /items/search?q=file.txt

# Search for literal asterisk
GET /items/search?q=item*

# Search for literal square brackets
GET /items/search?q=[test]
```

#### Whitespace in Names
Whitespace is **preserved and searchable**:

```bash
# Item: "Buy   groceries" (multiple spaces)
# Search: "  groc" matches
GET /items/search?q=groc  # Returns the item

# Item: "Buy\tgroceries" (with tab)
# Search: "\t" matches
GET /items/search?q=%09   # Returns the item
```

#### Very Long Queries
Long queries (10k+ characters) are supported:

```bash
GET /items/search?q=aaaaaaaaaa...aaaaaa (10000 chars)
# Still works, searches as substring
```

#### Unicode Characters
Full Unicode support:

```bash
# Search for Chinese characters
GET /items/search?q=购买

# Search for emoji
GET /items/search?q=🎉
```

### Implementation Details

**Code Location**: [app.py](app.py#L48-L62)

```python
@app.route('/items/search', methods=['GET'])
@requires_auth
def search_items():
    """Search items by name substring (case-insensitive)."""
    query = request.args.get('q', '').strip()
    results = store.search(query)
    return jsonify(results), 200
```

**DataStore Implementation**: [datastore.py](datastore.py#L34-L46)

```python
def search(self, query: str = "") -> list:
    """Search items by name substring (case-insensitive)."""
    if not query:
        return self.get_all()
    
    query_lower = query.lower()
    return [item for item in self._items.values() 
            if query_lower in item["name"].lower()]
```

### Test Coverage

#### Unit Tests ([test_datastore.py](test_datastore.py#L106-L158))
- ✅ Empty query returns all items
- ✅ Case-insensitive matching
- ✅ Substring matching
- ✅ No matches handling
- ✅ Empty store search

#### Integration Tests ([test_app.py](test_app.py#L366-L479))
- ✅ Search without query parameter
- ✅ Search with matching query
- ✅ Case-insensitive via API
- ✅ Multiple matches
- ✅ No matches
- ✅ Empty query parameter
- ✅ Substring matching
- ✅ Authentication enforcement

#### Edge Case Tests ([test_edge_cases.py](test_edge_cases.py#L63-L108))
- ✅ Regex special characters (`.`, `*`, `+`, `[]`, `|`, `^`, `$`, `\`)
- ✅ Search ordering consistency
- ✅ Whitespace handling
- ✅ Very long queries
- ✅ API integration

**Total Tests**: 24 dedicated search tests

### Performance Characteristics

| Scenario | Complexity | Notes |
|----------|-----------|-------|
| Search empty store | O(1) | Returns empty array |
| Search with empty query | O(n) | Returns all items |
| Search substring | O(n*m) | n items, m avg name length |
| In-memory lookup | O(1) | No database I/O |

### Common Use Cases

#### 1. Find items by keyword
```bash
curl -X GET "http://127.0.0.1:5000/items/search?q=shopping" \
  -H "Authorization: Bearer secret-token"
```

#### 2. Auto-complete while typing
```bash
# User types "b"
GET /items/search?q=b  # Returns: [Buy groceries, Buy milk]

# User types "bu"
GET /items/search?q=bu  # Returns: [Buy groceries, Buy milk]

# User types "buy m"
GET /items/search?q=buy%20m  # Returns: [Buy milk]
```

#### 3. Filter by category (implicit in name)
```bash
# Items named: "CATEGORY: task", "task: subtask"
GET /items/search?q=CATEGORY  # Returns category items
GET /items/search?q=task      # Returns all task items
```

#### 4. Get all items
```bash
GET /items/search  # or ?q=
```

### Errors and Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| 401 Unauthorized | Missing/invalid token | Add valid `Authorization: Bearer secret-token` header |
| Empty results | No matches | Verify search term matches item names (case-insensitive) |
| Unexpected matches | Substring matching | Remember: searches for substrings, not whole words |
| Special chars not found | Regex interpretation | Special chars are treated literally, not as patterns |

### Related Endpoints

- [`GET /items`](app.py#L10-L12) - List all items
- [`GET /items/count`](app.py#L42-L45) - Get item count
- [`POST /items`](app.py#L14-L19) - Create item
- [`PATCH /items/<id>`](app.py#L21-L27) - Update item
- [`DELETE /items/<id>`](app.py#L29-L40) - Delete item
