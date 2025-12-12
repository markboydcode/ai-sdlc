"""Integration tests for Flask app endpoints."""
import pytest
import json
from app import app, store
from datastore import DataStore


@pytest.fixture
def client():
    """Create a test client for the Flask app with a fresh store."""
    # Reset the store before each test
    store._items.clear()
    store._next = 1
    
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client
    
    # Clean up after test
    store._items.clear()
    store._next = 1


@pytest.fixture
def auth_headers():
    """Return valid authorization headers."""
    return {'Authorization': 'Bearer secret-token'}


@pytest.fixture
def invalid_auth_headers():
    """Return invalid authorization headers."""
    return {'Authorization': 'Bearer wrong-token'}


@pytest.fixture
def no_auth_headers():
    """Return request without authorization headers."""
    return {}


class TestListItemsEndpoint:
    """Tests for GET /items endpoint."""
    
    def test_list_items_success(self, client, auth_headers):
        """Test listing items with valid auth."""
        response = client.get('/items', headers=auth_headers)
        
        assert response.status_code == 200
        assert response.json == []
    
    def test_list_items_with_data(self, client, auth_headers):
        """Test listing items returns the correct data."""
        # Create items first
        client.post('/items', 
                   headers=auth_headers,
                   json={"name": "Item 1"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 2"})
        
        response = client.get('/items', headers=auth_headers)
        
        assert response.status_code == 200
        items = response.json
        assert len(items) == 2
        assert all(item["id"] in [1, 2] for item in items)
        assert all(item["name"] in ["Item 1", "Item 2"] for item in items)
    
    def test_list_items_unauthorized_missing_header(self, client):
        """Test that list fails without auth header."""
        response = client.get('/items')
        
        assert response.status_code == 401
        assert response.json["error"] == "Unauthorized"
    
    def test_list_items_unauthorized_wrong_token(self, client, invalid_auth_headers):
        """Test that list fails with wrong token."""
        response = client.get('/items', headers=invalid_auth_headers)
        
        assert response.status_code == 401
        assert response.json["error"] == "Unauthorized"
    
    def test_list_items_unauthorized_malformed_header(self, client):
        """Test that list fails with malformed auth header."""
        response = client.get('/items', headers={'Authorization': 'Bearer'})
        
        assert response.status_code == 401


class TestCreateItemEndpoint:
    """Tests for POST /items endpoint."""
    
    def test_create_item_success(self, client, auth_headers):
        """Test creating an item with valid auth."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": "New item"})
        
        assert response.status_code == 201
        data = response.json
        assert data["id"] == 1
        assert data["name"] == "New item"
    
    def test_create_multiple_items(self, client, auth_headers):
        """Test creating multiple items with auto-incrementing IDs."""
        resp1 = client.post('/items',
                           headers=auth_headers,
                           json={"name": "Item 1"})
        resp2 = client.post('/items',
                           headers=auth_headers,
                           json={"name": "Item 2"})
        
        assert resp1.json["id"] == 1
        assert resp2.json["id"] == 2
    
    def test_create_item_unauthorized_no_auth(self, client):
        """Test creating without auth header returns 401."""
        response = client.post('/items', json={"name": "Item"})
        
        assert response.status_code == 401
        assert response.json["error"] == "Unauthorized"
    
    def test_create_item_unauthorized_wrong_token(self, client, invalid_auth_headers):
        """Test creating with wrong token returns 401."""
        response = client.post('/items',
                              headers=invalid_auth_headers,
                              json={"name": "Item"})
        
        assert response.status_code == 401
    
    def test_create_item_missing_name(self, client, auth_headers):
        """Test that creating item without name returns error."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={})
        
        assert response.status_code == 500
    
    def test_create_item_empty_name(self, client, auth_headers):
        """Test that creating item with empty name returns error."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": ""})
        
        assert response.status_code == 500
    
    def test_create_item_returns_correct_json(self, client, auth_headers):
        """Test that created item has id and name."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": "Test"})
        
        data = response.json
        assert "id" in data
        assert "name" in data
        assert data["name"] == "Test"


class TestUpdateItemEndpoint:
    """Tests for PATCH /items/<int:item_id> endpoint."""
    
    def test_update_item_success(self, client, auth_headers):
        """Test updating an item with valid auth."""
        # Create item first
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Original"})
        
        response = client.patch('/items/1',
                               headers=auth_headers,
                               json={"name": "Updated"})
        
        assert response.status_code == 200
        assert response.json["name"] == "Updated"
        assert response.json["id"] == 1
    
    def test_update_item_persists(self, client, auth_headers):
        """Test that update persists across requests."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Original"})
        
        client.patch('/items/1',
                    headers=auth_headers,
                    json={"name": "Updated"})
        
        response = client.get('/items', headers=auth_headers)
        items = response.json
        assert items[0]["name"] == "Updated"
    
    def test_update_nonexistent_item(self, client, auth_headers):
        """Test updating a nonexistent item returns 500."""
        response = client.patch('/items/999',
                               headers=auth_headers,
                               json={"name": "New name"})
        
        assert response.status_code == 500
    
    def test_update_unauthorized_no_auth(self, client):
        """Test updating without auth returns 401."""
        response = client.patch('/items/1', json={"name": "Updated"})
        
        assert response.status_code == 401
    
    def test_update_unauthorized_wrong_token(self, client, invalid_auth_headers):
        """Test updating with wrong token returns 401."""
        response = client.patch('/items/1',
                               headers=invalid_auth_headers,
                               json={"name": "Updated"})
        
        assert response.status_code == 401
    
    def test_update_with_empty_name(self, client, auth_headers):
        """Test updating with empty name doesn't change item.
        
        Note: The DataStore.update() method doesn't update the name if it's falsy,
        so empty strings leave the name unchanged.
        """
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Original"})
        
        # DataStore.update() uses 'if new_name:' which means empty string is falsy
        response = client.patch('/items/1',
                               headers=auth_headers,
                               json={"name": ""})
        
        # Item should still have original name
        assert response.json["name"] == "Original"
    
    def test_update_multiple_items(self, client, auth_headers):
        """Test updating multiple different items."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 1"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 2"})
        
        client.patch('/items/1',
                    headers=auth_headers,
                    json={"name": "Updated 1"})
        client.patch('/items/2',
                    headers=auth_headers,
                    json={"name": "Updated 2"})
        
        response = client.get('/items', headers=auth_headers)
        items = response.json
        item_dict = {item["id"]: item["name"] for item in items}
        
        assert item_dict[1] == "Updated 1"
        assert item_dict[2] == "Updated 2"


class TestDeleteItemEndpoint:
    """Tests for DELETE /items/<int:item_id> endpoint."""
    
    def test_delete_item_success(self, client, auth_headers):
        """Test deleting an item with valid auth."""
        # Create item first
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item to delete"})
        
        response = client.delete('/items/1', headers=auth_headers)
        
        assert response.status_code == 204
        assert response.data == b''
    
    def test_delete_item_removes_it(self, client, auth_headers):
        """Test that delete actually removes the item."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item"})
        
        client.delete('/items/1', headers=auth_headers)
        
        response = client.get('/items', headers=auth_headers)
        assert response.json == []
    
    def test_delete_nonexistent_item(self, client, auth_headers):
        """Test deleting a nonexistent item returns 404."""
        response = client.delete('/items/999', headers=auth_headers)
        
        assert response.status_code == 404
        assert "not found" in response.json["error"]
    
    def test_delete_unauthorized_no_auth(self, client):
        """Test deleting without auth returns 401."""
        response = client.delete('/items/1')
        
        assert response.status_code == 401
    
    def test_delete_unauthorized_wrong_token(self, client, invalid_auth_headers):
        """Test deleting with wrong token returns 401."""
        response = client.delete('/items/1', headers=invalid_auth_headers)
        
        assert response.status_code == 401
    
    def test_delete_from_multiple_items(self, client, auth_headers):
        """Test deleting one item from multiple items."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 1"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 2"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 3"})
        
        client.delete('/items/2', headers=auth_headers)
        
        response = client.get('/items', headers=auth_headers)
        items = response.json
        assert len(items) == 2
        assert all(item["id"] in [1, 3] for item in items)
    
    def test_cannot_delete_same_item_twice(self, client, auth_headers):
        """Test deleting the same item twice returns 404."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item"})
        
        client.delete('/items/1', headers=auth_headers)
        response = client.delete('/items/1', headers=auth_headers)
        
        assert response.status_code == 404


class TestCountItemsEndpoint:
    """Tests for GET /items/count endpoint."""
    
    def test_count_empty_store(self, client, auth_headers):
        """Test count on empty store returns 0."""
        response = client.get('/items/count', headers=auth_headers)
        
        assert response.status_code == 200
        assert response.json["count"] == 0
    
    def test_count_with_items(self, client, auth_headers):
        """Test count returns correct number."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 1"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 2"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 3"})
        
        response = client.get('/items/count', headers=auth_headers)
        
        assert response.status_code == 200
        assert response.json["count"] == 3
    
    def test_count_after_deletion(self, client, auth_headers):
        """Test count decreases after deletion."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 1"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 2"})
        
        client.delete('/items/1', headers=auth_headers)
        
        response = client.get('/items/count', headers=auth_headers)
        assert response.json["count"] == 1
    
    def test_count_unauthorized_no_auth(self, client):
        """Test count without auth returns 401."""
        response = client.get('/items/count')
        
        assert response.status_code == 401
    
    def test_count_unauthorized_wrong_token(self, client, invalid_auth_headers):
        """Test count with wrong token returns 401."""
        response = client.get('/items/count', headers=invalid_auth_headers)
        
        assert response.status_code == 401


class TestSearchItemsEndpoint:
    """Tests for GET /items/search endpoint."""
    
    def test_search_no_query(self, client, auth_headers):
        """Test search without query returns all items."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 1"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 2"})
        
        response = client.get('/items/search', headers=auth_headers)
        
        assert response.status_code == 200
        assert len(response.json) == 2
    
    def test_search_with_query(self, client, auth_headers):
        """Test search with matching query."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Buy milk"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Sell car"})
        
        response = client.get('/items/search?q=buy', headers=auth_headers)
        
        assert response.status_code == 200
        items = response.json
        assert len(items) == 1
        assert items[0]["name"] == "Buy milk"
    
    def test_search_case_insensitive(self, client, auth_headers):
        """Test search is case-insensitive."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Python"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Java"})
        
        response = client.get('/items/search?q=PYTHON', headers=auth_headers)
        
        assert response.status_code == 200
        items = response.json
        assert len(items) == 1
        assert items[0]["name"] == "Python"
    
    def test_search_multiple_matches(self, client, auth_headers):
        """Test search returning multiple matches."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Buy milk"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Buy bread"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Sell books"})
        
        response = client.get('/items/search?q=buy', headers=auth_headers)
        
        assert response.status_code == 200
        items = response.json
        assert len(items) == 2
    
    def test_search_no_matches(self, client, auth_headers):
        """Test search with no matching results."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 1"})
        
        response = client.get('/items/search?q=nonexistent', headers=auth_headers)
        
        assert response.status_code == 200
        assert response.json == []
    
    def test_search_empty_query_parameter(self, client, auth_headers):
        """Test search with empty query parameter."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item"})
        
        response = client.get('/items/search?q=', headers=auth_headers)
        
        assert response.status_code == 200
        assert len(response.json) == 1
    
    def test_search_unauthorized_no_auth(self, client):
        """Test search without auth returns 401."""
        response = client.get('/items/search?q=test')
        
        assert response.status_code == 401
    
    def test_search_unauthorized_wrong_token(self, client, invalid_auth_headers):
        """Test search with wrong token returns 401."""
        response = client.get('/items/search?q=test', headers=invalid_auth_headers)
        
        assert response.status_code == 401
    
    def test_search_substring_match(self, client, auth_headers):
        """Test search matches substrings."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "shopping"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "ship"})
        
        response = client.get('/items/search?q=shop', headers=auth_headers)
        
        items = response.json
        assert len(items) == 1
        assert items[0]["name"] == "shopping"


class TestEndToEndWorkflow:
    """End-to-end integration tests."""
    
    def test_full_crud_workflow(self, client, auth_headers):
        """Test a complete CRUD workflow through the API."""
        # Create
        create_resp = client.post('/items',
                                 headers=auth_headers,
                                 json={"name": "Buy groceries"})
        assert create_resp.status_code == 201
        item_id = create_resp.json["id"]
        
        # Read (list)
        list_resp = client.get('/items', headers=auth_headers)
        assert list_resp.status_code == 200
        assert len(list_resp.json) == 1
        
        # Update
        update_resp = client.patch(f'/items/{item_id}',
                                  headers=auth_headers,
                                  json={"name": "Buy groceries and cook"})
        assert update_resp.status_code == 200
        assert "cook" in update_resp.json["name"]
        
        # Search
        search_resp = client.get('/items/search?q=cook', headers=auth_headers)
        assert search_resp.status_code == 200
        assert len(search_resp.json) == 1
        
        # Delete
        delete_resp = client.delete(f'/items/{item_id}', headers=auth_headers)
        assert delete_resp.status_code == 204
        
        # Verify deletion
        list_resp = client.get('/items', headers=auth_headers)
        assert list_resp.json == []
    
    def test_multiple_users_with_shared_data(self, client, auth_headers):
        """Test that all authenticated users see the same data."""
        # User 1 creates items
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 1"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "Item 2"})
        
        # User 2 (with same valid token) sees the data
        response = client.get('/items', headers=auth_headers)
        assert len(response.json) == 2
    
    def test_auth_required_for_all_endpoints(self, client, invalid_auth_headers):
        """Test that all endpoints require valid auth."""
        # Create an item first for PATCH/DELETE tests
        client.post('/items',
                   headers={'Authorization': 'Bearer secret-token'},
                   json={"name": "test"})
        
        endpoints = [
            ('GET', '/items'),
            ('POST', '/items'),
            ('PATCH', '/items/1'),
            ('DELETE', '/items/1'),
            ('GET', '/items/count'),
            ('GET', '/items/search'),
        ]
        
        for method, endpoint in endpoints:
            if method == 'GET':
                response = client.get(endpoint, headers=invalid_auth_headers)
            elif method == 'POST':
                response = client.post(endpoint, headers=invalid_auth_headers, json={"name": "test"})
            elif method == 'PATCH':
                response = client.patch(endpoint, headers=invalid_auth_headers, json={"name": "test"})
            elif method == 'DELETE':
                response = client.delete(endpoint, headers=invalid_auth_headers)
            
            assert response.status_code == 401, f"{method} {endpoint} should return 401"
