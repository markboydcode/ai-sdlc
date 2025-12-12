"""Unit tests for auth decorator."""
import pytest
from flask import Flask, request, jsonify
from auth import requires_auth


@pytest.fixture
def app_with_auth():
    """Create a test app with an auth-protected route."""
    app = Flask(__name__)
    
    @app.route('/protected', methods=['GET'])
    @requires_auth
    def protected_route():
        return jsonify({"status": "success"}), 200
    
    @app.route('/protected-post', methods=['POST'])
    @requires_auth
    def protected_post():
        return jsonify(request.get_json()), 200
    
    app.config['TESTING'] = True
    return app


@pytest.fixture
def client(app_with_auth):
    """Create test client."""
    return app_with_auth.test_client()


class TestAuthDecoratorValidToken:
    """Tests with valid authentication token."""
    
    def test_valid_token_grants_access(self, client):
        """Test that valid bearer token grants access."""
        response = client.get('/protected',
                             headers={'Authorization': 'Bearer secret-token'})
        
        assert response.status_code == 200
        assert response.json["status"] == "success"
    
    def test_valid_token_allows_post(self, client):
        """Test POST with valid token."""
        response = client.post('/protected-post',
                              headers={'Authorization': 'Bearer secret-token'},
                              json={"data": "test"})
        
        assert response.status_code == 200
    
    def test_valid_token_preserves_request_data(self, client):
        """Test that valid token doesn't interfere with request data."""
        test_data = {"key": "value", "number": 42}
        response = client.post('/protected-post',
                              headers={'Authorization': 'Bearer secret-token'},
                              json=test_data)
        
        assert response.json == test_data


class TestAuthDecoratorInvalidToken:
    """Tests with invalid authentication tokens."""
    
    def test_wrong_token_denied(self, client):
        """Test that wrong token is denied."""
        response = client.get('/protected',
                             headers={'Authorization': 'Bearer wrong-token'})
        
        assert response.status_code == 401
        assert response.json["error"] == "Unauthorized"
    
    def test_missing_authorization_header(self, client):
        """Test that missing Authorization header is denied."""
        response = client.get('/protected')
        
        assert response.status_code == 401
        assert response.json["error"] == "Unauthorized"
    
    def test_empty_authorization_header(self, client):
        """Test that empty Authorization header is denied."""
        response = client.get('/protected',
                             headers={'Authorization': ''})
        
        assert response.status_code == 401
    
    def test_none_authorization_value(self, client):
        """Test that None authorization value is denied."""
        response = client.get('/protected',
                             headers={'Authorization': None})
        
        assert response.status_code == 401


class TestAuthDecoratorBearerFormat:
    """Tests for bearer token format edge cases."""
    
    def test_bearer_with_lowercase(self, client):
        """Test that bearer token is case-sensitive."""
        response = client.get('/protected',
                             headers={'Authorization': 'bearer secret-token'})
        
        assert response.status_code == 401
    
    def test_bearer_missing_space(self, client):
        """Test bearer token without space is invalid."""
        response = client.get('/protected',
                             headers={'Authorization': 'Bearersecret-token'})
        
        assert response.status_code == 401
    
    def test_bearer_extra_space(self, client):
        """Test bearer token with extra spaces is invalid."""
        response = client.get('/protected',
                             headers={'Authorization': 'Bearer  secret-token'})
        
        assert response.status_code == 401
    
    def test_bearer_with_extra_text(self, client):
        """Test bearer token with trailing text is invalid."""
        response = client.get('/protected',
                             headers={'Authorization': 'Bearer secret-token extra'})
        
        assert response.status_code == 401
    
    def test_basic_auth_not_supported(self, client):
        """Test that Basic auth is not supported."""
        response = client.get('/protected',
                             headers={'Authorization': 'Basic dXNlcjpwYXNz'})
        
        assert response.status_code == 401
    
    def test_bearer_only_without_token(self, client):
        """Test bearer without token value."""
        response = client.get('/protected',
                             headers={'Authorization': 'Bearer'})
        
        assert response.status_code == 401
    
    def test_bearer_only_with_space(self, client):
        """Test bearer with trailing space but no token."""
        response = client.get('/protected',
                             headers={'Authorization': 'Bearer '})
        
        assert response.status_code == 401


class TestAuthDecoratorHeaderCaseSensitivity:
    """Tests for Authorization header case sensitivity."""
    
    def test_authorization_lowercase_header(self, client):
        """Test that lowercase 'authorization' header works."""
        response = client.get('/protected',
                             headers={'authorization': 'Bearer secret-token'})
        
        # Flask normalizes headers to be case-insensitive
        assert response.status_code == 200
    
    def test_authorization_mixed_case_header(self, client):
        """Test that mixed case 'Authorization' header works."""
        response = client.get('/protected',
                             headers={'AuThOrIzAtIoN': 'Bearer secret-token'})
        
        assert response.status_code == 200


class TestAuthDecoratorResponseFormat:
    """Tests for auth error response format."""
    
    def test_unauthorized_returns_json(self, client):
        """Test that unauthorized response is JSON."""
        response = client.get('/protected')
        
        assert response.content_type == 'application/json'
    
    def test_unauthorized_has_error_field(self, client):
        """Test that unauthorized response has error field."""
        response = client.get('/protected')
        
        assert "error" in response.json
    
    def test_unauthorized_status_code_is_401(self, client):
        """Test that unauthorized status code is 401."""
        response = client.get('/protected')
        
        assert response.status_code == 401
    
    def test_error_message_is_unauthorized(self, client):
        """Test that error message is 'Unauthorized'."""
        response = client.get('/protected')
        
        assert response.json["error"] == "Unauthorized"


class TestAuthDecoratorFunctionPreservation:
    """Tests that decorator preserves function metadata."""
    
    def test_decorator_preserves_function_name(self):
        """Test that decorator preserves wrapped function name."""
        @requires_auth
        def my_function():
            return "test"
        
        assert my_function.__name__ == "my_function"
    
    def test_decorator_preserves_docstring(self):
        """Test that decorator preserves wrapped function docstring."""
        @requires_auth
        def documented_function():
            """This is a documented function."""
            return "test"
        
        assert documented_function.__doc__ == "This is a documented function."


class TestAuthDecoratorMultipleMethods:
    """Tests auth with different HTTP methods."""
    
    def test_auth_works_with_get(self, client):
        """Test auth works with GET."""
        response = client.get('/protected',
                             headers={'Authorization': 'Bearer secret-token'})
        assert response.status_code == 200
    
    def test_auth_works_with_post(self, client):
        """Test auth works with POST."""
        response = client.post('/protected-post',
                              headers={'Authorization': 'Bearer secret-token'},
                              json={})
        assert response.status_code == 200
    
    def test_auth_blocks_get_without_token(self, client):
        """Test auth blocks GET without token."""
        response = client.get('/protected')
        assert response.status_code == 401
    
    def test_auth_blocks_post_without_token(self, client):
        """Test auth blocks POST without token."""
        response = client.post('/protected-post', json={})
        assert response.status_code == 401
