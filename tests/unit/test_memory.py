"""
Unit tests for the Memory System.
"""

import pytest
import asyncio
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from runtime.memory.stores.base import MemoryItem, MemoryLayer, InMemoryStore
from runtime.memory.stores.vector_store import VectorMemoryStore
from runtime.memory.manager import MemoryManager, MemoryConfig


class TestMemoryItem:
    """Tests for MemoryItem class."""
    
    def test_create_memory_item(self):
        item = MemoryItem(
            content="Test content",
            layer=MemoryLayer.WORKING,
        )
        assert item.content == "Test content"
        assert item.layer == MemoryLayer.WORKING
        assert item.salience == 1.0
        assert item.access_count == 0
    
    def test_memory_item_touch(self):
        item = MemoryItem(content="Test")
        initial_access = item.access_count
        item.touch()
        assert item.access_count == initial_access + 1
    
    def test_memory_item_decay(self):
        item = MemoryItem(content="Test", salience=1.0)
        item.decay(decay_rate=0.5, time_factor=1.0)
        assert item.salience < 1.0
    
    def test_memory_item_boost(self):
        item = MemoryItem(content="Test", salience=0.5)
        item.boost(0.2)
        assert item.salience == 0.7
    
    def test_memory_item_boost_cap(self):
        item = MemoryItem(content="Test", salience=0.95)
        item.boost(0.2)
        assert item.salience == 1.0


class TestInMemoryStore:
    """Tests for InMemoryStore class."""
    
    @pytest.fixture
    def store(self):
        return InMemoryStore()
    
    @pytest.mark.asyncio
    async def test_add_and_get(self, store):
        item = MemoryItem(content="Test content", layer=MemoryLayer.WORKING)
        item_id = await store.add(item)
        
        retrieved = await store.get(item_id)
        assert retrieved is not None
        assert retrieved.content == "Test content"
    
    @pytest.mark.asyncio
    async def test_update(self, store):
        item = MemoryItem(content="Original", layer=MemoryLayer.WORKING)
        await store.add(item)
        
        item.content = "Updated"
        result = await store.update(item)
        
        assert result is True
        retrieved = await store.get(item.id)
        assert retrieved.content == "Updated"
    
    @pytest.mark.asyncio
    async def test_delete(self, store):
        item = MemoryItem(content="To delete", layer=MemoryLayer.WORKING)
        item_id = await store.add(item)
        
        result = await store.delete(item_id)
        assert result is True
        
        retrieved = await store.get(item_id)
        assert retrieved is None
    
    @pytest.mark.asyncio
    async def test_search(self, store):
        await store.add(MemoryItem(content="apple banana", layer=MemoryLayer.WORKING))
        await store.add(MemoryItem(content="orange grape", layer=MemoryLayer.WORKING))
        await store.add(MemoryItem(content="apple orange", layer=MemoryLayer.WORKING))
        
        results = await store.search("apple")
        assert len(results) == 2
    
    @pytest.mark.asyncio
    async def test_list_by_layer(self, store):
        await store.add(MemoryItem(content="Working 1", layer=MemoryLayer.WORKING))
        await store.add(MemoryItem(content="Working 2", layer=MemoryLayer.WORKING))
        await store.add(MemoryItem(content="Short term", layer=MemoryLayer.SHORT_TERM))
        
        working = await store.list_by_layer(MemoryLayer.WORKING)
        assert len(working) == 2
        
        short_term = await store.list_by_layer(MemoryLayer.SHORT_TERM)
        assert len(short_term) == 1
    
    @pytest.mark.asyncio
    async def test_count(self, store):
        await store.add(MemoryItem(content="1", layer=MemoryLayer.WORKING))
        await store.add(MemoryItem(content="2", layer=MemoryLayer.WORKING))
        await store.add(MemoryItem(content="3", layer=MemoryLayer.SHORT_TERM))
        
        total = await store.count()
        assert total == 3
        
        working_count = await store.count(MemoryLayer.WORKING)
        assert working_count == 2
    
    @pytest.mark.asyncio
    async def test_clear(self, store):
        await store.add(MemoryItem(content="1", layer=MemoryLayer.WORKING))
        await store.add(MemoryItem(content="2", layer=MemoryLayer.SHORT_TERM))
        
        await store.clear(MemoryLayer.WORKING)
        
        working = await store.count(MemoryLayer.WORKING)
        short_term = await store.count(MemoryLayer.SHORT_TERM)
        
        assert working == 0
        assert short_term == 1


class TestVectorMemoryStore:
    """Tests for VectorMemoryStore class."""
    
    @pytest.fixture
    def vector_store(self):
        return VectorMemoryStore(embedding_dim=128)
    
    @pytest.mark.asyncio
    async def test_add_generates_embedding(self, vector_store):
        item = MemoryItem(content="Test content", layer=MemoryLayer.WORKING)
        item_id = await vector_store.add(item)
        
        assert item_id in vector_store._embeddings
        assert len(vector_store._embeddings[item_id]) == 128
    
    @pytest.mark.asyncio
    async def test_semantic_search(self, vector_store):
        await vector_store.add(MemoryItem(content="machine learning algorithms", layer=MemoryLayer.WORKING))
        await vector_store.add(MemoryItem(content="deep neural networks", layer=MemoryLayer.WORKING))
        await vector_store.add(MemoryItem(content="cooking recipes", layer=MemoryLayer.WORKING))
        
        results = await vector_store.search("artificial intelligence")
        assert len(results) > 0
    
    @pytest.mark.asyncio
    async def test_find_related(self, vector_store):
        item1 = MemoryItem(content="Python programming", layer=MemoryLayer.WORKING)
        await vector_store.add(item1)
        await vector_store.add(MemoryItem(content="JavaScript coding", layer=MemoryLayer.WORKING))
        await vector_store.add(MemoryItem(content="Software development", layer=MemoryLayer.WORKING))
        
        related = await vector_store.find_related(item1.id, limit=2)
        assert len(related) <= 2


class TestMemoryManager:
    """Tests for MemoryManager class."""
    
    @pytest.fixture
    def manager(self):
        config = MemoryConfig(
            working_capacity=5,
            short_term_capacity=10,
            enable_auto_consolidation=False,
        )
        return MemoryManager(config=config)
    
    @pytest.mark.asyncio
    async def test_add_memory(self, manager):
        item_id = await manager.add(
            content="Test memory",
            layer=MemoryLayer.WORKING,
            salience=0.8,
        )
        assert item_id is not None
    
    @pytest.mark.asyncio
    async def test_remember(self, manager):
        await manager.add(content="Important fact about cats", layer=MemoryLayer.WORKING)
        await manager.add(content="Information about dogs", layer=MemoryLayer.WORKING)
        
        results = await manager.remember("cats")
        assert len(results) > 0
    
    @pytest.mark.asyncio
    async def test_get_working_context(self, manager):
        await manager.add(content="Context 1", layer=MemoryLayer.WORKING)
        await manager.add(content="Context 2", layer=MemoryLayer.WORKING)
        
        context = await manager.get_working_context()
        assert len(context) == 2
    
    @pytest.mark.asyncio
    async def test_consolidation(self, manager):
        for i in range(3):
            await manager.add(content=f"Memory {i}", layer=MemoryLayer.WORKING, salience=0.5)
        
        await manager.consolidate()
        
        summary = await manager.get_full_summary()
        assert "working" in summary
    
    @pytest.mark.asyncio
    async def test_capacity_enforcement(self, manager):
        for i in range(10):
            await manager.add(content=f"Memory {i}", layer=MemoryLayer.WORKING)
        
        working = await manager.store.list_by_layer(MemoryLayer.WORKING)
        assert len(working) <= manager.config.working_capacity
