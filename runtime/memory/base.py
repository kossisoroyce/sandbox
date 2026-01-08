from enum import Enum
from typing import List, Any
from datetime import datetime

class MemoryLayer(Enum):
    WORKING = "working"
    SHORT_TERM = "short_term"
    EPISODIC = "episodic"
    LONG_TERM = "long_term"
    META = "meta"

class MemoryItem:
    def __init__(self, content: Any, layer: MemoryLayer, timestamp: float = None):
        self.content = content
        self.layer = layer
        self.timestamp = timestamp or datetime.now().timestamp()
        self.salience = 1.0

class MemorySystem:
    def __init__(self):
        self.stores = {layer: [] for layer in MemoryLayer}

    def add(self, content: Any, layer: MemoryLayer):
        item = MemoryItem(content, layer)
        self.stores[layer].append(item)
        # Trigger potential promotion/decay logic here

    def retrieve(self, query: str, layer: MemoryLayer = None) -> List[MemoryItem]:
        # Simple retrieval - in production would use vector search or keyword matching
        if layer:
            return self.stores[layer]
        
        all_items = []
        for l in self.stores.values():
            all_items.extend(l)
        return all_items

    def consolidate(self):
        """Move items between layers based on rules."""
        pass
