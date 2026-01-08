from typing import List, Optional, Dict, Any, Tuple
import numpy as np
from dataclasses import dataclass
import json

from .base import MemoryStore, MemoryItem, MemoryLayer


@dataclass
class VectorSearchResult:
    item: MemoryItem
    score: float
    distance: float


class VectorMemoryStore(MemoryStore):
    """
    Vector-based memory store with semantic search capabilities.
    Uses numpy for vector operations. In production, integrate with
    dedicated vector DBs like Pinecone, Weaviate, or Milvus.
    """
    
    def __init__(self, embedding_dim: int = 384):
        self._items: Dict[str, MemoryItem] = {}
        self._embeddings: Dict[str, np.ndarray] = {}
        self.embedding_dim = embedding_dim
    
    async def add(self, item: MemoryItem) -> str:
        self._items[item.id] = item
        
        if item.embedding:
            self._embeddings[item.id] = np.array(item.embedding)
        else:
            self._embeddings[item.id] = await self._generate_embedding(item.content)
        
        return item.id
    
    async def get(self, item_id: str) -> Optional[MemoryItem]:
        item = self._items.get(item_id)
        if item:
            item.touch()
        return item
    
    async def update(self, item: MemoryItem) -> bool:
        if item.id not in self._items:
            return False
        
        self._items[item.id] = item
        
        if item.embedding:
            self._embeddings[item.id] = np.array(item.embedding)
        else:
            self._embeddings[item.id] = await self._generate_embedding(item.content)
        
        return True
    
    async def delete(self, item_id: str) -> bool:
        if item_id in self._items:
            del self._items[item_id]
            del self._embeddings[item_id]
            return True
        return False
    
    async def search(
        self,
        query: str,
        layer: Optional[MemoryLayer] = None,
        limit: int = 10,
        min_salience: float = 0.0,
    ) -> List[MemoryItem]:
        query_embedding = await self._generate_embedding(query)
        
        results = await self.semantic_search(
            query_embedding,
            layer=layer,
            limit=limit,
            min_salience=min_salience,
        )
        
        return [r.item for r in results]
    
    async def semantic_search(
        self,
        query_embedding: np.ndarray,
        layer: Optional[MemoryLayer] = None,
        limit: int = 10,
        min_salience: float = 0.0,
        min_similarity: float = 0.0,
    ) -> List[VectorSearchResult]:
        """Perform semantic similarity search."""
        results = []
        
        for item_id, embedding in self._embeddings.items():
            item = self._items.get(item_id)
            if not item:
                continue
            
            if layer and item.layer != layer:
                continue
            if item.salience < min_salience:
                continue
            
            similarity = self._cosine_similarity(query_embedding, embedding)
            
            if similarity < min_similarity:
                continue
            
            combined_score = similarity * (0.7 + 0.3 * item.salience)
            
            results.append(VectorSearchResult(
                item=item,
                score=combined_score,
                distance=1 - similarity,
            ))
        
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:limit]
    
    async def find_related(
        self,
        item_id: str,
        limit: int = 5,
    ) -> List[VectorSearchResult]:
        """Find items related to a given item."""
        if item_id not in self._embeddings:
            return []
        
        query_embedding = self._embeddings[item_id]
        
        results = await self.semantic_search(
            query_embedding,
            limit=limit + 1,
        )
        
        return [r for r in results if r.item.id != item_id][:limit]
    
    async def list_by_layer(
        self,
        layer: MemoryLayer,
        limit: int = 100,
    ) -> List[MemoryItem]:
        results = [item for item in self._items.values() if item.layer == layer]
        results.sort(key=lambda x: x.salience, reverse=True)
        return results[:limit]
    
    async def count(self, layer: Optional[MemoryLayer] = None) -> int:
        if layer:
            return sum(1 for item in self._items.values() if item.layer == layer)
        return len(self._items)
    
    async def clear(self, layer: Optional[MemoryLayer] = None):
        if layer:
            ids_to_remove = [
                k for k, v in self._items.items() if v.layer == layer
            ]
            for item_id in ids_to_remove:
                del self._items[item_id]
                del self._embeddings[item_id]
        else:
            self._items.clear()
            self._embeddings.clear()
    
    async def cluster_memories(
        self,
        layer: Optional[MemoryLayer] = None,
        n_clusters: int = 5,
    ) -> Dict[int, List[MemoryItem]]:
        """Simple clustering of memories by embedding similarity."""
        items = list(self._items.values())
        if layer:
            items = [i for i in items if i.layer == layer]
        
        if len(items) < n_clusters:
            return {0: items}
        
        embeddings = np.array([
            self._embeddings[item.id] for item in items
        ])
        
        centroids = embeddings[np.random.choice(len(embeddings), n_clusters, replace=False)]
        
        clusters: Dict[int, List[MemoryItem]] = {i: [] for i in range(n_clusters)}
        
        for item, emb in zip(items, embeddings):
            distances = [
                np.linalg.norm(emb - centroid)
                for centroid in centroids
            ]
            cluster_id = int(np.argmin(distances))
            clusters[cluster_id].append(item)
        
        return clusters
    
    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Compute cosine similarity between two vectors."""
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a, b) / (norm_a * norm_b))
    
    async def _generate_embedding(self, content: Any) -> np.ndarray:
        """
        Generate embedding for content.
        Override this method to integrate with actual embedding models.
        """
        content_str = json.dumps(content) if not isinstance(content, str) else content
        
        np.random.seed(hash(content_str) % (2**32))
        embedding = np.random.randn(self.embedding_dim)
        embedding = embedding / np.linalg.norm(embedding)
        
        return embedding
