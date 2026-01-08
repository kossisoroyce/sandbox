from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid
import math


class MemoryLayer(str, Enum):
    WORKING = "working"
    SHORT_TERM = "short_term"
    EPISODIC = "episodic"
    LONG_TERM = "long_term"
    META = "meta"


@dataclass
class MemoryItem:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    content: Any = None
    layer: MemoryLayer = MemoryLayer.WORKING
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    salience: float = 1.0
    access_count: int = 0
    last_accessed: datetime = field(default_factory=datetime.utcnow)
    
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    
    source: str = "agent"
    related_ids: List[str] = field(default_factory=list)
    
    def touch(self):
        """Update access tracking."""
        self.access_count += 1
        self.last_accessed = datetime.utcnow()
    
    def decay(self, decay_rate: float = 0.1, time_factor: float = 1.0):
        """Apply time-based decay to salience."""
        age_hours = (datetime.utcnow() - self.timestamp).total_seconds() / 3600
        decay = math.exp(-decay_rate * age_hours * time_factor)
        self.salience *= decay
    
    def boost(self, amount: float = 0.1):
        """Boost salience (e.g., when accessed or reinforced)."""
        self.salience = min(1.0, self.salience + amount)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "content": self.content,
            "layer": self.layer.value,
            "timestamp": self.timestamp.isoformat(),
            "salience": self.salience,
            "access_count": self.access_count,
            "metadata": self.metadata,
            "tags": self.tags,
        }


class MemoryStore(ABC):
    """Abstract base class for memory storage backends."""
    
    @abstractmethod
    async def add(self, item: MemoryItem) -> str:
        """Add an item to the store."""
        pass
    
    @abstractmethod
    async def get(self, item_id: str) -> Optional[MemoryItem]:
        """Get an item by ID."""
        pass
    
    @abstractmethod
    async def update(self, item: MemoryItem) -> bool:
        """Update an existing item."""
        pass
    
    @abstractmethod
    async def delete(self, item_id: str) -> bool:
        """Delete an item."""
        pass
    
    @abstractmethod
    async def search(
        self,
        query: str,
        layer: Optional[MemoryLayer] = None,
        limit: int = 10,
        min_salience: float = 0.0,
    ) -> List[MemoryItem]:
        """Search for items."""
        pass
    
    @abstractmethod
    async def list_by_layer(
        self,
        layer: MemoryLayer,
        limit: int = 100,
    ) -> List[MemoryItem]:
        """List items in a specific layer."""
        pass
    
    @abstractmethod
    async def count(self, layer: Optional[MemoryLayer] = None) -> int:
        """Count items."""
        pass
    
    @abstractmethod
    async def clear(self, layer: Optional[MemoryLayer] = None):
        """Clear items."""
        pass


class InMemoryStore(MemoryStore):
    """Simple in-memory implementation for development/testing."""
    
    def __init__(self):
        self._items: Dict[str, MemoryItem] = {}
    
    async def add(self, item: MemoryItem) -> str:
        self._items[item.id] = item
        return item.id
    
    async def get(self, item_id: str) -> Optional[MemoryItem]:
        item = self._items.get(item_id)
        if item:
            item.touch()
        return item
    
    async def update(self, item: MemoryItem) -> bool:
        if item.id in self._items:
            self._items[item.id] = item
            return True
        return False
    
    async def delete(self, item_id: str) -> bool:
        if item_id in self._items:
            del self._items[item_id]
            return True
        return False
    
    async def search(
        self,
        query: str,
        layer: Optional[MemoryLayer] = None,
        limit: int = 10,
        min_salience: float = 0.0,
    ) -> List[MemoryItem]:
        results = []
        query_lower = query.lower()
        
        for item in self._items.values():
            if layer and item.layer != layer:
                continue
            if item.salience < min_salience:
                continue
            
            content_str = str(item.content).lower()
            if query_lower in content_str or any(query_lower in tag.lower() for tag in item.tags):
                results.append(item)
        
        results.sort(key=lambda x: x.salience, reverse=True)
        return results[:limit]
    
    async def list_by_layer(
        self,
        layer: MemoryLayer,
        limit: int = 100,
    ) -> List[MemoryItem]:
        results = [item for item in self._items.values() if item.layer == layer]
        results.sort(key=lambda x: x.timestamp, reverse=True)
        return results[:limit]
    
    async def count(self, layer: Optional[MemoryLayer] = None) -> int:
        if layer:
            return sum(1 for item in self._items.values() if item.layer == layer)
        return len(self._items)
    
    async def clear(self, layer: Optional[MemoryLayer] = None):
        if layer:
            self._items = {
                k: v for k, v in self._items.items() if v.layer != layer
            }
        else:
            self._items.clear()
