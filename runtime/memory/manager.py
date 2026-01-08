from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import asyncio
import logging

from .stores import MemoryStore, MemoryItem, MemoryLayer, VectorMemoryStore

logger = logging.getLogger(__name__)


class MemoryConfig:
    """Configuration for memory management."""
    
    def __init__(
        self,
        working_capacity: int = 10,
        short_term_capacity: int = 50,
        episodic_capacity: int = 500,
        long_term_capacity: int = 5000,
        
        working_ttl_minutes: int = 5,
        short_term_ttl_hours: int = 1,
        
        decay_rate: float = 0.1,
        promotion_threshold: float = 0.7,
        consolidation_interval_seconds: int = 60,
        
        enable_auto_consolidation: bool = True,
    ):
        self.working_capacity = working_capacity
        self.short_term_capacity = short_term_capacity
        self.episodic_capacity = episodic_capacity
        self.long_term_capacity = long_term_capacity
        
        self.working_ttl_minutes = working_ttl_minutes
        self.short_term_ttl_hours = short_term_ttl_hours
        
        self.decay_rate = decay_rate
        self.promotion_threshold = promotion_threshold
        self.consolidation_interval_seconds = consolidation_interval_seconds
        
        self.enable_auto_consolidation = enable_auto_consolidation


class MemoryManager:
    """
    Manages the layered memory system with:
    - Working Memory: Active reasoning context
    - Short-Term Memory: Recent interactions
    - Episodic Memory: Event sequences
    - Long-Term Memory: Consolidated knowledge
    - Meta Memory: Self-model and reflections
    """
    
    def __init__(
        self,
        store: Optional[MemoryStore] = None,
        config: Optional[MemoryConfig] = None,
    ):
        self.store = store or VectorMemoryStore()
        self.config = config or MemoryConfig()
        self._consolidation_task: Optional[asyncio.Task] = None
    
    async def start(self):
        """Start memory manager background tasks."""
        if self.config.enable_auto_consolidation:
            self._consolidation_task = asyncio.create_task(self._consolidation_loop())
            logger.info("Memory consolidation started")
    
    async def stop(self):
        """Stop background tasks."""
        if self._consolidation_task:
            self._consolidation_task.cancel()
            try:
                await self._consolidation_task
            except asyncio.CancelledError:
                pass
            logger.info("Memory consolidation stopped")
    
    async def add(
        self,
        content: Any,
        layer: MemoryLayer = MemoryLayer.WORKING,
        salience: float = 1.0,
        tags: List[str] = None,
        metadata: Dict[str, Any] = None,
        source: str = "agent",
    ) -> str:
        """Add a new memory item."""
        item = MemoryItem(
            content=content,
            layer=layer,
            salience=salience,
            tags=tags or [],
            metadata=metadata or {},
            source=source,
        )
        
        await self._enforce_capacity(layer)
        
        return await self.store.add(item)
    
    async def remember(
        self,
        query: str,
        layers: List[MemoryLayer] = None,
        limit: int = 5,
        min_salience: float = 0.1,
    ) -> List[MemoryItem]:
        """Retrieve relevant memories across layers."""
        if layers is None:
            layers = [MemoryLayer.WORKING, MemoryLayer.SHORT_TERM, MemoryLayer.EPISODIC]
        
        all_results = []
        
        for layer in layers:
            results = await self.store.search(
                query=query,
                layer=layer,
                limit=limit,
                min_salience=min_salience,
            )
            all_results.extend(results)
        
        all_results.sort(key=lambda x: x.salience, reverse=True)
        
        for item in all_results[:limit]:
            item.boost(0.05)
            await self.store.update(item)
        
        return all_results[:limit]
    
    async def get_working_context(self) -> List[MemoryItem]:
        """Get current working memory contents."""
        return await self.store.list_by_layer(
            MemoryLayer.WORKING,
            limit=self.config.working_capacity,
        )
    
    async def get_recent_history(self, limit: int = 10) -> List[MemoryItem]:
        """Get recent short-term memories."""
        return await self.store.list_by_layer(
            MemoryLayer.SHORT_TERM,
            limit=limit,
        )
    
    async def consolidate(self):
        """Run memory consolidation process."""
        logger.debug("Running memory consolidation")
        
        await self._apply_decay()
        
        await self._promote_memories()
        
        await self._prune_low_salience()
        
        await self._enforce_all_capacities()
    
    async def _apply_decay(self):
        """Apply time-based decay to all memories."""
        for layer in MemoryLayer:
            items = await self.store.list_by_layer(layer, limit=10000)
            
            for item in items:
                if layer == MemoryLayer.WORKING:
                    item.decay(self.config.decay_rate * 2)
                elif layer == MemoryLayer.SHORT_TERM:
                    item.decay(self.config.decay_rate)
                elif layer == MemoryLayer.EPISODIC:
                    item.decay(self.config.decay_rate * 0.5)
                else:
                    item.decay(self.config.decay_rate * 0.1)
                
                await self.store.update(item)
    
    async def _promote_memories(self):
        """Promote high-salience memories to higher layers."""
        working_items = await self.store.list_by_layer(MemoryLayer.WORKING, limit=100)
        for item in working_items:
            if item.salience >= self.config.promotion_threshold:
                item.layer = MemoryLayer.SHORT_TERM
                await self.store.update(item)
                logger.debug(f"Promoted {item.id} to SHORT_TERM")
        
        short_term_items = await self.store.list_by_layer(MemoryLayer.SHORT_TERM, limit=100)
        for item in short_term_items:
            if item.access_count >= 3 and item.salience >= self.config.promotion_threshold:
                item.layer = MemoryLayer.EPISODIC
                await self.store.update(item)
                logger.debug(f"Promoted {item.id} to EPISODIC")
        
        episodic_items = await self.store.list_by_layer(MemoryLayer.EPISODIC, limit=100)
        for item in episodic_items:
            if item.access_count >= 5 and item.salience >= 0.8:
                item.layer = MemoryLayer.LONG_TERM
                await self.store.update(item)
                logger.debug(f"Promoted {item.id} to LONG_TERM")
    
    async def _prune_low_salience(self):
        """Remove memories that have decayed below threshold."""
        threshold = 0.05
        
        for layer in [MemoryLayer.WORKING, MemoryLayer.SHORT_TERM]:
            items = await self.store.list_by_layer(layer, limit=10000)
            for item in items:
                if item.salience < threshold:
                    await self.store.delete(item.id)
                    logger.debug(f"Pruned {item.id} (salience: {item.salience:.3f})")
    
    async def _enforce_capacity(self, layer: MemoryLayer):
        """Enforce capacity limits for a layer."""
        capacity_map = {
            MemoryLayer.WORKING: self.config.working_capacity,
            MemoryLayer.SHORT_TERM: self.config.short_term_capacity,
            MemoryLayer.EPISODIC: self.config.episodic_capacity,
            MemoryLayer.LONG_TERM: self.config.long_term_capacity,
            MemoryLayer.META: 100,
        }
        
        capacity = capacity_map.get(layer, 100)
        count = await self.store.count(layer)
        
        if count >= capacity:
            items = await self.store.list_by_layer(layer, limit=count)
            items.sort(key=lambda x: x.salience)
            
            to_remove = count - capacity + 1
            for item in items[:to_remove]:
                await self.store.delete(item.id)
    
    async def _enforce_all_capacities(self):
        """Enforce capacity limits for all layers."""
        for layer in MemoryLayer:
            await self._enforce_capacity(layer)
    
    async def _consolidation_loop(self):
        """Background consolidation loop."""
        while True:
            try:
                await asyncio.sleep(self.config.consolidation_interval_seconds)
                await self.consolidate()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Consolidation error: {e}")
    
    async def summarize_layer(self, layer: MemoryLayer) -> Dict[str, Any]:
        """Get summary statistics for a memory layer."""
        items = await self.store.list_by_layer(layer, limit=10000)
        
        if not items:
            return {"count": 0, "avg_salience": 0, "avg_access_count": 0}
        
        return {
            "count": len(items),
            "avg_salience": sum(i.salience for i in items) / len(items),
            "avg_access_count": sum(i.access_count for i in items) / len(items),
            "oldest": min(i.timestamp for i in items).isoformat(),
            "newest": max(i.timestamp for i in items).isoformat(),
        }
    
    async def get_full_summary(self) -> Dict[str, Any]:
        """Get full memory system summary."""
        summary = {}
        for layer in MemoryLayer:
            summary[layer.value] = await self.summarize_layer(layer)
        return summary
