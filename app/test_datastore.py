"""Unit tests for DataStore class."""
import pytest
from datastore import DataStore


class TestDataStoreCreate:
    """Tests for DataStore.create()"""
    
    def test_create_single_item(self):
        """Test creating a single item."""
        store = DataStore()
        item = store.create("Buy milk")
        
        assert item["id"] == 1
        assert item["name"] == "Buy milk"
    
    def test_create_multiple_items(self):
        """Test creating multiple items with auto-incrementing IDs."""
        store = DataStore()
        item1 = store.create("Task 1")
        item2 = store.create("Task 2")
        item3 = store.create("Task 3")
        
        assert item1["id"] == 1
        assert item2["id"] == 2
        assert item3["id"] == 3
    
    def test_create_with_empty_name_raises_error(self):
        """Test that creating an item with empty name raises ValueError."""
        store = DataStore()
        with pytest.raises(ValueError, match="Name required"):
            store.create("")
    
    def test_create_with_none_name_raises_error(self):
        """Test that creating an item with None name raises ValueError."""
        store = DataStore()
        with pytest.raises(ValueError, match="Name required"):
            store.create(None)
    
    def test_create_returns_dict_with_id_and_name(self):
        """Test that create returns a dict with id and name."""
        store = DataStore()
        item = store.create("Test item")
        
        assert isinstance(item, dict)
        assert "id" in item
        assert "name" in item
        assert len(item) == 2


class TestDataStoreRead:
    """Tests for DataStore.get_all()"""
    
    def test_get_all_empty_store(self):
        """Test getting all items from an empty store."""
        store = DataStore()
        items = store.get_all()
        
        assert items == []
    
    def test_get_all_single_item(self):
        """Test getting all items when store has one item."""
        store = DataStore()
        store.create("Item 1")
        
        items = store.get_all()
        assert len(items) == 1
        assert items[0]["name"] == "Item 1"
    
    def test_get_all_multiple_items(self):
        """Test getting all items when store has multiple items."""
        store = DataStore()
        store.create("Item 1")
        store.create("Item 2")
        store.create("Item 3")
        
        items = store.get_all()
        assert len(items) == 3
        assert all(item["id"] in [1, 2, 3] for item in items)
        assert all(item["name"] in ["Item 1", "Item 2", "Item 3"] for item in items)
    
    def test_get_all_returns_list(self):
        """Test that get_all returns a list."""
        store = DataStore()
        items = store.get_all()
        assert isinstance(items, list)


class TestDataStoreUpdate:
    """Tests for DataStore.update()"""
    
    def test_update_existing_item(self):
        """Test updating an existing item."""
        store = DataStore()
        store.create("Original name")
        
        updated = store.update(1, "New name")
        assert updated["id"] == 1
        assert updated["name"] == "New name"
    
    def test_update_persists_in_store(self):
        """Test that update persists the changes in the store."""
        store = DataStore()
        store.create("Original")
        store.update(1, "Updated")
        
        items = store.get_all()
        assert len(items) == 1
        assert items[0]["name"] == "Updated"
    
    def test_update_nonexistent_item_raises_keyerror(self):
        """Test that updating a nonexistent item raises KeyError."""
        store = DataStore()
        with pytest.raises(KeyError, match="Item 999 not found"):
            store.update(999, "New name")
    
    def test_update_with_empty_name(self):
        """Test updating with empty name doesn't change the item."""
        store = DataStore()
        store.create("Original name")
        
        updated = store.update(1, "")
        assert updated["name"] == "Original name"
    
    def test_update_with_none_name(self):
        """Test updating with None name doesn't change the item."""
        store = DataStore()
        store.create("Original name")
        
        updated = store.update(1, None)
        assert updated["name"] == "Original name"
    
    def test_update_multiple_items(self):
        """Test updating multiple different items."""
        store = DataStore()
        store.create("Item 1")
        store.create("Item 2")
        
        store.update(1, "Updated 1")
        store.update(2, "Updated 2")
        
        items = store.get_all()
        assert len(items) == 2
        item_dict = {item["id"]: item["name"] for item in items}
        assert item_dict[1] == "Updated 1"
        assert item_dict[2] == "Updated 2"


class TestDataStoreDelete:
    """Tests for DataStore.delete()"""
    
    def test_delete_existing_item(self):
        """Test deleting an existing item."""
        store = DataStore()
        store.create("Item to delete")
        assert len(store.get_all()) == 1
        
        store.delete(1)
        assert len(store.get_all()) == 0
    
    def test_delete_nonexistent_item_raises_keyerror(self):
        """Test that deleting a nonexistent item raises KeyError."""
        store = DataStore()
        with pytest.raises(KeyError, match="Item 999 not found"):
            store.delete(999)
    
    def test_delete_from_multiple_items(self):
        """Test deleting one item from multiple items."""
        store = DataStore()
        store.create("Item 1")
        store.create("Item 2")
        store.create("Item 3")
        
        store.delete(2)
        
        items = store.get_all()
        assert len(items) == 2
        assert all(item["id"] in [1, 3] for item in items)
    
    def test_delete_returns_none(self):
        """Test that delete returns None."""
        store = DataStore()
        store.create("Item")
        result = store.delete(1)
        assert result is None
    
    def test_cannot_delete_same_item_twice(self):
        """Test that deleting the same item twice raises KeyError."""
        store = DataStore()
        store.create("Item")
        store.delete(1)
        
        with pytest.raises(KeyError):
            store.delete(1)


class TestDataStoreSearch:
    """Tests for DataStore.search()"""
    
    def test_search_empty_query_returns_all(self):
        """Test that empty query returns all items."""
        store = DataStore()
        store.create("Buy milk")
        store.create("Buy bread")
        store.create("Clean house")
        
        results = store.search("")
        assert len(results) == 3
    
    def test_search_no_query_param_returns_all(self):
        """Test that no query parameter returns all items."""
        store = DataStore()
        store.create("Item 1")
        store.create("Item 2")
        
        results = store.search()
        assert len(results) == 2
    
    def test_search_case_insensitive(self):
        """Test that search is case-insensitive."""
        store = DataStore()
        store.create("Buy Milk")
        store.create("buy cheese")
        store.create("BAKE bread")
        
        results = store.search("BUY")
        assert len(results) == 2
        assert all("buy" in item["name"].lower() for item in results)
    
    def test_search_substring_match(self):
        """Test that search matches substrings."""
        store = DataStore()
        store.create("Buy milk")
        store.create("Sell car")
        store.create("Buy bread")
        
        results = store.search("buy")
        assert len(results) == 2
        assert all("buy" in item["name"].lower() for item in results)
    
    def test_search_no_matches(self):
        """Test search with query that matches nothing."""
        store = DataStore()
        store.create("Item 1")
        store.create("Item 2")
        
        results = store.search("nonexistent")
        assert len(results) == 0
    
    def test_search_empty_store(self):
        """Test search on empty store."""
        store = DataStore()
        results = store.search("anything")
        assert len(results) == 0
    
    def test_search_partial_word_match(self):
        """Test that search matches partial words."""
        store = DataStore()
        store.create("shopping")
        store.create("ship")
        store.create("boat")
        
        results = store.search("shop")
        assert len(results) == 1
        assert results[0]["name"] == "shopping"
    
    def test_search_returns_items_with_correct_structure(self):
        """Test that search results have correct structure."""
        store = DataStore()
        store.create("Test item")
        
        results = store.search("test")
        assert len(results) == 1
        assert "id" in results[0]
        assert "name" in results[0]
        assert results[0]["name"] == "Test item"


class TestDataStoreIntegration:
    """Integration tests for DataStore."""
    
    def test_crud_workflow(self):
        """Test a complete CRUD workflow."""
        store = DataStore()
        
        # Create
        item1 = store.create("Buy groceries")
        item2 = store.create("Pay bills")
        assert len(store.get_all()) == 2
        
        # Read
        all_items = store.get_all()
        assert all_items[0]["id"] in [1, 2]
        
        # Update
        store.update(1, "Buy groceries and cook")
        updated = store.get_all()
        item_dict = {item["id"]: item["name"] for item in updated}
        assert "cook" in item_dict[1]
        
        # Delete
        store.delete(2)
        final = store.get_all()
        assert len(final) == 1
        assert final[0]["id"] == 1
    
    def test_id_increments_after_delete(self):
        """Test that IDs continue incrementing even after deletion."""
        store = DataStore()
        store.create("Item 1")
        store.create("Item 2")
        store.delete(1)
        
        item3 = store.create("Item 3")
        assert item3["id"] == 3
    
    def test_search_after_updates(self):
        """Test that search works correctly after updates."""
        store = DataStore()
        store.create("Python")
        store.create("Java")
        store.create("JavaScript")
        
        store.update(1, "Python programming")
        results = store.search("python")
        
        assert len(results) == 1
        assert results[0]["name"] == "Python programming"
