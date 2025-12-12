"""Edge case tests for DataStore and Flask app."""
import pytest
from datastore import DataStore
from app import app, store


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


class TestSearchRegexCharacters:
    """Tests for regex special characters in search (security)."""
    
    def test_search_with_dot_regex_char(self):
        """Test search with dot (.) doesn't match as regex."""
        store_instance = DataStore()
        store_instance.create("cat")
        store_instance.create("bat")
        store_instance.create("c.t")
        
        # Search for "." should only match item with literal dot
        results = store_instance.search(".")
        assert len(results) == 1
        assert results[0]["name"] == "c.t"
    
    def test_search_with_asterisk_regex_char(self):
        """Test search with asterisk (*) is treated literally."""
        store_instance = DataStore()
        store_instance.create("item*name")
        store_instance.create("itemname")
        
        # Search for "*" should only match literal asterisk
        results = store_instance.search("*")
        assert len(results) == 1
        assert results[0]["name"] == "item*name"
    
    def test_search_with_plus_regex_char(self):
        """Test search with plus (+) is treated literally."""
        store_instance = DataStore()
        store_instance.create("a+b")
        store_instance.create("aab")
        
        results = store_instance.search("+")
        assert len(results) == 1
        assert results[0]["name"] == "a+b"
    
    def test_search_with_brackets_regex_char(self):
        """Test search with brackets [] are treated literally."""
        store_instance = DataStore()
        store_instance.create("item[0]")
        store_instance.create("item0")
        
        results = store_instance.search("[0]")
        assert len(results) == 1
        assert results[0]["name"] == "item[0]"
    
    def test_search_with_pipe_regex_char(self):
        """Test search with pipe (|) is treated literally."""
        store_instance = DataStore()
        store_instance.create("a|b")
        store_instance.create("ab")
        
        results = store_instance.search("|")
        assert len(results) == 1
        assert results[0]["name"] == "a|b"
    
    def test_search_with_caret_regex_char(self):
        """Test search with caret (^) is treated literally."""
        store_instance = DataStore()
        store_instance.create("^start")
        store_instance.create("start")
        
        results = store_instance.search("^")
        assert len(results) == 1
        assert results[0]["name"] == "^start"
    
    def test_search_with_dollar_regex_char(self):
        """Test search with dollar ($) is treated literally."""
        store_instance = DataStore()
        store_instance.create("end$")
        store_instance.create("end")
        
        results = store_instance.search("$")
        assert len(results) == 1
        assert results[0]["name"] == "end$"
    
    def test_search_with_backslash_regex_char(self):
        """Test search with backslash (\\) is treated literally."""
        store_instance = DataStore()
        store_instance.create("path\\to\\file")
        store_instance.create("pathtofile")
        
        results = store_instance.search("\\")
        assert len(results) == 1
        assert results[0]["name"] == "path\\to\\file"


class TestIDImmutability:
    """Tests that IDs don't change unexpectedly."""
    
    def test_id_unchanged_after_update(self):
        """Test that item ID doesn't change when updated."""
        store_instance = DataStore()
        item = store_instance.create("Original")
        original_id = item["id"]
        
        store_instance.update(original_id, "Updated")
        
        updated_item = store_instance.get_all()[0]
        assert updated_item["id"] == original_id
    
    def test_id_unchanged_after_multiple_updates(self):
        """Test that ID stays same through multiple updates."""
        store_instance = DataStore()
        item = store_instance.create("Name 1")
        original_id = item["id"]
        
        store_instance.update(original_id, "Name 2")
        store_instance.update(original_id, "Name 3")
        store_instance.update(original_id, "Name 4")
        
        final_item = store_instance.get_all()[0]
        assert final_item["id"] == original_id
    
    def test_ids_increment_sequentially(self):
        """Test that IDs increment without gaps."""
        store_instance = DataStore()
        item1 = store_instance.create("Item 1")
        item2 = store_instance.create("Item 2")
        item3 = store_instance.create("Item 3")
        
        assert item1["id"] == 1
        assert item2["id"] == 2
        assert item3["id"] == 3
    
    def test_ids_dont_reset_after_delete_all(self):
        """Test that IDs don't reset after deleting all items."""
        store_instance = DataStore()
        item1 = store_instance.create("Item 1")
        assert item1["id"] == 1
        
        store_instance.delete(1)
        
        item2 = store_instance.create("Item 2")
        # ID should be 2, not 1
        assert item2["id"] == 2
    
    def test_id_not_reused_after_delete(self):
        """Test that deleted IDs are not reused."""
        store_instance = DataStore()
        item1 = store_instance.create("Item 1")
        item2 = store_instance.create("Item 2")
        item3 = store_instance.create("Item 3")
        
        store_instance.delete(2)
        
        item4 = store_instance.create("Item 4")
        # Should be 4, not reusing 2
        assert item4["id"] == 4
        assert item4["id"] != 2


class TestWhitespacePreservation:
    """Tests that whitespace in names is preserved."""
    
    def test_leading_whitespace_preserved(self):
        """Test that leading whitespace in name is preserved."""
        store_instance = DataStore()
        name = "   leading spaces"
        item = store_instance.create(name)
        
        assert item["name"] == name
        assert item["name"].startswith("   ")
    
    def test_trailing_whitespace_preserved(self):
        """Test that trailing whitespace in name is preserved."""
        store_instance = DataStore()
        name = "trailing spaces   "
        item = store_instance.create(name)
        
        assert item["name"] == name
        assert item["name"].endswith("   ")
    
    def test_internal_whitespace_preserved(self):
        """Test that internal whitespace (multiple spaces) is preserved."""
        store_instance = DataStore()
        name = "multiple    internal    spaces"
        item = store_instance.create(name)
        
        assert item["name"] == name
        assert "    " in item["name"]
    
    def test_tab_characters_preserved(self):
        """Test that tab characters are preserved."""
        store_instance = DataStore()
        name = "tab\tseparated\tvalue"
        item = store_instance.create(name)
        
        assert item["name"] == name
        assert "\t" in item["name"]
    
    def test_newline_characters_preserved(self):
        """Test that newline characters are preserved."""
        store_instance = DataStore()
        name = "line1\nline2\nline3"
        item = store_instance.create(name)
        
        assert item["name"] == name
        assert "\n" in item["name"]
    
    def test_mixed_whitespace_preserved(self):
        """Test that mixed whitespace (spaces, tabs, newlines) is preserved."""
        store_instance = DataStore()
        name = "mixed \t whitespace\n types"
        item = store_instance.create(name)
        
        assert item["name"] == name


class TestDuplicateNames:
    """Tests that duplicate names are handled correctly."""
    
    def test_same_name_creates_different_items(self):
        """Test that items with same name get different IDs."""
        store_instance = DataStore()
        item1 = store_instance.create("Same Name")
        item2 = store_instance.create("Same Name")
        
        assert item1["id"] != item2["id"]
        assert item1["name"] == item2["name"]
    
    def test_duplicate_names_all_in_list(self):
        """Test that all items with same name are returned in list."""
        store_instance = DataStore()
        store_instance.create("Task")
        store_instance.create("Task")
        store_instance.create("Task")
        
        items = store_instance.get_all()
        assert len(items) == 3
        assert all(item["name"] == "Task" for item in items)
    
    def test_search_returns_all_duplicates(self):
        """Test that search returns all items with duplicate names."""
        store_instance = DataStore()
        store_instance.create("Duplicate")
        store_instance.create("Duplicate")
        store_instance.create("Other")
        
        results = store_instance.search("Duplicate")
        assert len(results) == 2
        assert all(item["name"] == "Duplicate" for item in results)
    
    def test_delete_one_duplicate_leaves_others(self):
        """Test that deleting one duplicate doesn't affect others."""
        store_instance = DataStore()
        item1 = store_instance.create("Same")
        item2 = store_instance.create("Same")
        
        store_instance.delete(item1["id"])
        
        items = store_instance.get_all()
        assert len(items) == 1
        assert items[0]["id"] == item2["id"]
    
    def test_update_duplicate_only_updates_target(self):
        """Test that updating one duplicate doesn't affect others."""
        store_instance = DataStore()
        item1 = store_instance.create("Same")
        item2 = store_instance.create("Same")
        
        store_instance.update(item1["id"], "Updated")
        
        items = store_instance.get_all()
        names = [item["name"] for item in items]
        assert "Updated" in names
        assert "Same" in names


class TestSearchOrdering:
    """Tests that search results ordering is consistent."""
    
    def test_search_returns_items_in_insertion_order(self):
        """Test that search returns matches in consistent order."""
        store_instance = DataStore()
        store_instance.create("apple")
        store_instance.create("banana")
        store_instance.create("apricot")
        
        results = store_instance.search("ap")
        ids = [item["id"] for item in results]
        
        # Should be in insertion order (IDs 1, 3)
        assert ids == [1, 3]
    
    def test_search_with_multiple_matches_consistent(self):
        """Test that multiple searches return same order."""
        store_instance = DataStore()
        store_instance.create("test1")
        store_instance.create("test2")
        store_instance.create("test3")
        
        results1 = store_instance.search("test")
        results2 = store_instance.search("test")
        
        ids1 = [item["id"] for item in results1]
        ids2 = [item["id"] for item in results2]
        
        assert ids1 == ids2


class TestVeryLongNames:
    """Tests for memory/performance with long names."""
    
    def test_create_item_with_very_long_name(self):
        """Test creating item with very long name (10k chars)."""
        store_instance = DataStore()
        long_name = "a" * 10000
        
        item = store_instance.create(long_name)
        assert len(item["name"]) == 10000
    
    def test_search_with_very_long_name(self):
        """Test search works with very long names."""
        store_instance = DataStore()
        long_name = "prefix" + "x" * 10000 + "suffix"
        store_instance.create(long_name)
        
        # Search for substring in very long name
        results = store_instance.search("prefix")
        assert len(results) == 1
    
    def test_update_to_very_long_name(self):
        """Test updating item to very long name."""
        store_instance = DataStore()
        item = store_instance.create("Short")
        long_name = "b" * 10000
        
        updated = store_instance.update(item["id"], long_name)
        assert len(updated["name"]) == 10000


class TestEndpointEdgeCases:
    """Integration tests for edge cases through API."""
    
    def test_search_with_regex_chars_via_api(self, client, auth_headers):
        """Test regex characters in search through Flask API."""
        # Create item with regex chars
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "test.item"})
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "testitem"})
        
        # Search for literal dot
        response = client.get('/items/search?q=.', headers=auth_headers)
        items = response.json
        
        assert len(items) == 1
        assert items[0]["name"] == "test.item"
    
    def test_duplicate_names_via_api(self, client, auth_headers):
        """Test duplicate names through API."""
        resp1 = client.post('/items',
                           headers=auth_headers,
                           json={"name": "Task"})
        resp2 = client.post('/items',
                           headers=auth_headers,
                           json={"name": "Task"})
        
        assert resp1.json["id"] != resp2.json["id"]
        
        # Both should be in list
        list_resp = client.get('/items', headers=auth_headers)
        assert len(list_resp.json) == 2
    
    def test_whitespace_preserved_via_api(self, client, auth_headers):
        """Test whitespace preservation through API."""
        name = "  spaces  \t  and\ttabs  "
        
        response = client.post('/items',
                              headers=auth_headers,
                              json={"name": name})
        
        assert response.json["name"] == name
    
    def test_id_immutability_via_api(self, client, auth_headers):
        """Test ID immutability through API."""
        create_resp = client.post('/items',
                                 headers=auth_headers,
                                 json={"name": "Item"})
        item_id = create_resp.json["id"]
        
        # Update the item
        client.patch(f'/items/{item_id}',
                    headers=auth_headers,
                    json={"name": "Updated"})
        
        # Verify ID hasn't changed
        list_resp = client.get('/items', headers=auth_headers)
        assert list_resp.json[0]["id"] == item_id
    
    def test_delete_doesnt_reuse_ids_via_api(self, client, auth_headers):
        """Test that IDs aren't reused after delete through API."""
        # Create 2 items
        resp1 = client.post('/items',
                           headers=auth_headers,
                           json={"name": "Item 1"})
        resp2 = client.post('/items',
                           headers=auth_headers,
                           json={"name": "Item 2"})
        
        id1 = resp1.json["id"]
        id2 = resp2.json["id"]
        
        # Delete first
        client.delete(f'/items/{id1}', headers=auth_headers)
        
        # Create new - should not reuse id1
        resp3 = client.post('/items',
                           headers=auth_headers,
                           json={"name": "Item 3"})
        id3 = resp3.json["id"]
        
        assert id3 != id1
        assert id3 == id2 + 1
    
    def test_search_with_whitespace_after_strip(self, client, auth_headers):
        """Test search handles whitespace correctly after strip."""
        client.post('/items',
                   headers=auth_headers,
                   json={"name": "test item"})
        
        # Query with leading/trailing whitespace gets stripped
        response = client.get('/items/search?q=%20test%20', headers=auth_headers)
        
        items = response.json
        assert len(items) == 1
        assert items[0]["name"] == "test item"
