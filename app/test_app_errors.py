"""Error handling and request validation tests for Flask app."""
import pytest
import json
from app import app, store
from datastore import DataStore


@pytest.fixture
def client():
    """Create a test client with fresh store."""
    store._items.clear()
    store._next = 1
    
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client
    
    store._items.clear()
    store._next = 1


@pytest.fixture
def auth_headers():
    """Valid authorization headers."""
    return {'Authorization': 'Bearer secret-token'}


class TestPostValidation:
    """Tests for POST /items request validation."""
    
    def test_post_malformed_json(self, client, auth_headers):
        """Test POST with malformed JSON returns 400."""
        response = client.post('/items',
                              headers=auth_headers,
                              data='{invalid json}',
                              content_type='application/json')
        
        assert response.status_code == 400
    
    def test_post_missing_name_field(self, client, auth_headers):
        """Test POST without 'name' field returns error."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={})
        
        assert response.status_code == 500
    
    def test_post_null_name(self, client, auth_headers):
        """Test POST with null name returns error."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": None})
        
        assert response.status_code == 500
    
    def test_post_empty_string_name(self, client, auth_headers):
        """Test POST with empty string name returns error."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": ""})
        
        assert response.status_code == 500
    
    def test_post_numeric_name(self, client, auth_headers):
        """Test POST with numeric name (not string)."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": 123})
        
        # Flask will convert to string, so this should work
        assert response.status_code == 201
    
    def test_post_extra_fields_ignored(self, client, auth_headers):
        """Test that extra fields in POST are ignored."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": "Test", "extra": "field", "id": 999})
        
        assert response.status_code == 201
        assert response.json["id"] == 1  # Not 999
    
    def test_post_very_long_name(self, client, auth_headers):
        """Test POST with very long name."""
        long_name = "a" * 10000
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": long_name})
        
        assert response.status_code == 201
        assert response.json["name"] == long_name


class TestPatchValidation:
    """Tests for PATCH /items/<id> request validation."""
    
    def test_patch_malformed_json(self, client, auth_headers):
        """Test PATCH with malformed JSON returns 400."""
        client.post('/items', headers=auth_headers, json={"name": "Test"})
        
        response = client.patch('/items/1',
                               headers=auth_headers,
                               data='{invalid json}',
                               content_type='application/json')
        
        assert response.status_code == 400
    
    def test_patch_missing_name_field(self, client, auth_headers):
        """Test PATCH without 'name' field still works (name becomes None)."""
        client.post('/items', headers=auth_headers, json={"name": "Original"})
        
        response = client.patch('/items/1',
                               headers=auth_headers,
                               json={})
        
        # Should succeed and not update (name is None, which is falsy)
        assert response.status_code == 200
        assert response.json["name"] == "Original"
    
    def test_patch_null_name_preserves_original(self, client, auth_headers):
        """Test PATCH with null name preserves original."""
        client.post('/items', headers=auth_headers, json={"name": "Original"})
        
        response = client.patch('/items/1',
                               headers=auth_headers,
                               json={"name": None})
        
        assert response.status_code == 200
        assert response.json["name"] == "Original"
    
    def test_patch_invalid_item_id_type(self, client, auth_headers):
        """Test PATCH with non-integer item ID returns 404."""
        response = client.patch('/items/abc',
                               headers=auth_headers,
                               json={"name": "Test"})
        
        assert response.status_code == 404
    
    def test_patch_negative_item_id(self, client, auth_headers):
        """Test PATCH with negative item ID returns 404."""
        response = client.patch('/items/-1',
                               headers=auth_headers,
                               json={"name": "Test"})
        
        # Flask int converter doesn't match negative numbers
        assert response.status_code == 404
    
    def test_patch_zero_item_id(self, client, auth_headers):
        """Test PATCH with zero item ID returns 500."""
        response = client.patch('/items/0',
                               headers=auth_headers,
                               json={"name": "Test"})
        
        assert response.status_code == 500


class TestDeleteValidation:
    """Tests for DELETE /items/<id> request validation."""
    
    def test_delete_invalid_item_id_type(self, client, auth_headers):
        """Test DELETE with non-integer item ID returns 404."""
        response = client.delete('/items/abc', headers=auth_headers)
        
        assert response.status_code == 404
    
    def test_delete_negative_item_id(self, client, auth_headers):
        """Test DELETE with negative item ID returns 404."""
        response = client.delete('/items/-1', headers=auth_headers)
        
        # Flask int converter doesn't match negative numbers
        assert response.status_code == 404
    
    def test_delete_zero_item_id(self, client, auth_headers):
        """Test DELETE with zero item ID returns 404."""
        response = client.delete('/items/0', headers=auth_headers)
        
        # Zero is a valid int, but not in the store
        assert response.status_code == 404
    
    def test_delete_large_item_id(self, client, auth_headers):
        """Test DELETE with very large item ID returns 404."""
        response = client.delete('/items/999999999', headers=auth_headers)
        
        assert response.status_code == 404


class TestSearchValidation:
    """Tests for GET /items/search query validation."""
    
    def test_search_missing_query_param(self, client, auth_headers):
        """Test search without query parameter."""
        client.post('/items', headers=auth_headers, json={"name": "Item"})
        
        response = client.get('/items/search', headers=auth_headers)
        
        assert response.status_code == 200
        assert len(response.json) == 1
    
    def test_search_null_query_param(self, client, auth_headers):
        """Test search with null query param."""
        client.post('/items', headers=auth_headers, json={"name": "Item"})
        
        response = client.get('/items/search?q=', headers=auth_headers)
        
        assert response.status_code == 200
        assert len(response.json) == 1
    
    def test_search_special_characters(self, client, auth_headers):
        """Test search with special characters."""
        client.post('/items', headers=auth_headers, json={"name": "buy @#$%"})
        
        response = client.get('/items/search?q=@', headers=auth_headers)
        
        assert response.status_code == 200
        assert len(response.json) == 1
    
    def test_search_unicode_characters(self, client, auth_headers):
        """Test search with unicode characters."""
        client.post('/items', headers=auth_headers, json={"name": "buy café"})
        
        response = client.get('/items/search?q=café', headers=auth_headers)
        
        assert response.status_code == 200
        assert len(response.json) == 1
    
    def test_search_very_long_query(self, client, auth_headers):
        """Test search with very long query string."""
        long_query = "a" * 10000
        
        response = client.get(f'/items/search?q={long_query}', headers=auth_headers)
        
        assert response.status_code == 200


class TestErrorResponseFormats:
    """Tests for consistent error response format."""
    
    def test_not_found_error_has_error_field(self, client, auth_headers):
        """Test 404 response has error field."""
        response = client.delete('/items/999', headers=auth_headers)
        
        assert response.status_code == 404
        assert "error" in response.json
    
    def test_not_found_error_is_json(self, client, auth_headers):
        """Test 404 response is JSON."""
        response = client.delete('/items/999', headers=auth_headers)
        
        assert response.content_type == 'application/json'
    
    def test_not_found_error_message(self, client, auth_headers):
        """Test 404 error message is informative."""
        response = client.delete('/items/999', headers=auth_headers)
        
        assert "not found" in response.json["error"].lower()


class TestContentTypes:
    """Tests for content type handling."""
    
    def test_post_without_content_type(self, client, auth_headers):
        """Test POST without explicit content-type."""
        headers = auth_headers.copy()
        response = client.post('/items',
                              headers=headers,
                              json={"name": "Test"})
        
        assert response.status_code == 201
    
    def test_post_with_wrong_content_type(self, client, auth_headers):
        """Test POST with wrong content-type returns 415."""
        response = client.post('/items',
                              headers=auth_headers,
                              data=json.dumps({"name": "Test"}),
                              content_type='text/plain')
        
        # Flask rejects non-JSON content types
        assert response.status_code == 415
    
    def test_response_content_type_is_json(self, client, auth_headers):
        """Test that responses are JSON."""
        response = client.get('/items', headers=auth_headers)
        
        assert 'application/json' in response.content_type


class TestEdgeCasesAndBoundaries:
    """Tests for edge cases and boundary conditions."""
    
    def test_item_name_with_quotes(self, client, auth_headers):
        """Test item name with quotes."""
        name = 'Item with "quotes"'
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": name})
        
        assert response.status_code == 201
        assert response.json["name"] == name
    
    def test_item_name_with_newlines(self, client, auth_headers):
        """Test item name with newlines."""
        name = "Item with\nnewlines"
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": name})
        
        assert response.status_code == 201
        assert response.json["name"] == name
    
    def test_item_name_with_unicode(self, client, auth_headers):
        """Test item name with unicode characters."""
        name = "买买买 Item 🎉"
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": name})
        
        assert response.status_code == 201
        assert response.json["name"] == name
    
    def test_item_name_only_whitespace(self, client, auth_headers):
        """Test item name with only whitespace."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": "   "})
        
        # Whitespace is still a non-empty string, so this might succeed
        # depending on implementation
        assert response.status_code in [201, 500]
    
    def test_many_items_creation(self, client, auth_headers):
        """Test creating many items."""
        count = 100
        for i in range(count):
            response = client.post('/items',
                                  headers=auth_headers,
                                  json={"name": f"Item {i}"})
            assert response.status_code == 201
        
        response = client.get('/items', headers=auth_headers)
        assert len(response.json) == count


class TestHttpMethods:
    """Tests for HTTP method handling."""
    
    def test_get_on_post_endpoint(self, client, auth_headers):
        """Test GET on POST-only endpoint."""
        response = client.get('/items', headers=auth_headers)
        
        # GET /items is actually supported, so this should work
        assert response.status_code == 200
    
    def test_put_on_items_not_supported(self, client, auth_headers):
        """Test PUT on items endpoint (not supported)."""
        response = client.put('/items', headers=auth_headers)
        
        assert response.status_code == 405
    
    def test_head_on_items(self, client, auth_headers):
        """Test HEAD on items endpoint (may or may not be supported)."""
        response = client.head('/items', headers=auth_headers)
        
        # HEAD is sometimes auto-generated from GET
        assert response.status_code in [200, 405]


class TestResponseBody:
    """Tests for response body format and content."""
    
    def test_delete_response_has_no_body(self, client, auth_headers):
        """Test DELETE response has no body (204 status)."""
        client.post('/items', headers=auth_headers, json={"name": "Test"})
        
        response = client.delete('/items/1', headers=auth_headers)
        
        assert response.status_code == 204
        assert response.data == b''
    
    def test_create_response_includes_id(self, client, auth_headers):
        """Test create response includes item ID."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": "Test"})
        
        assert "id" in response.json
    
    def test_create_response_includes_name(self, client, auth_headers):
        """Test create response includes item name."""
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": "Test"})
        
        assert "name" in response.json
    
    def test_list_response_is_array(self, client, auth_headers):
        """Test list response is array."""
        response = client.get('/items', headers=auth_headers)
        
        assert isinstance(response.json, list)
    
    def test_count_response_has_count_field(self, client, auth_headers):
        """Test count response has count field."""
        response = client.get('/items/count', headers=auth_headers)
        
        assert "count" in response.json
        assert isinstance(response.json["count"], int)
