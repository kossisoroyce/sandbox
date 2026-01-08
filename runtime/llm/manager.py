"""
LLM Manager

Manages multiple LLM providers, handles fallbacks, rate limiting,
and usage tracking.
"""

import asyncio
import os
import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Type
import logging

from .base import (
    LLMProvider,
    LLMConfig,
    LLMMessage,
    LLMResponse,
    LLMUsage,
)
from .mistral import MistralProvider

logger = logging.getLogger(__name__)


@dataclass
class ProviderConfig:
    """Configuration for an LLM provider."""
    provider_class: Type[LLMProvider]
    api_key_env: str
    base_url: Optional[str] = None
    priority: int = 0
    rate_limit_rpm: int = 60
    rate_limit_tpm: int = 100000
    enabled: bool = True


@dataclass
class UsageStats:
    """Usage statistics for a provider."""
    total_requests: int = 0
    total_tokens: int = 0
    total_prompt_tokens: int = 0
    total_completion_tokens: int = 0
    total_errors: int = 0
    total_latency_ms: float = 0.0
    requests_this_minute: int = 0
    tokens_this_minute: int = 0
    minute_started: float = field(default_factory=time.time)
    
    def record_request(self, usage: LLMUsage, latency_ms: float, error: bool = False):
        current_time = time.time()
        if current_time - self.minute_started >= 60:
            self.requests_this_minute = 0
            self.tokens_this_minute = 0
            self.minute_started = current_time
        
        self.total_requests += 1
        self.requests_this_minute += 1
        self.total_latency_ms += latency_ms
        
        if error:
            self.total_errors += 1
        else:
            self.total_tokens += usage.total_tokens
            self.total_prompt_tokens += usage.prompt_tokens
            self.total_completion_tokens += usage.completion_tokens
            self.tokens_this_minute += usage.total_tokens
    
    @property
    def avg_latency_ms(self) -> float:
        if self.total_requests == 0:
            return 0.0
        return self.total_latency_ms / self.total_requests
    
    @property
    def error_rate(self) -> float:
        if self.total_requests == 0:
            return 0.0
        return self.total_errors / self.total_requests


class RateLimiter:
    """Token bucket rate limiter."""
    
    def __init__(self, rpm: int, tpm: int):
        self.rpm = rpm
        self.tpm = tpm
        self.requests_this_minute = 0
        self.tokens_this_minute = 0
        self.minute_started = time.time()
        self._lock = asyncio.Lock()
    
    async def acquire(self, estimated_tokens: int = 100) -> bool:
        async with self._lock:
            current_time = time.time()
            
            if current_time - self.minute_started >= 60:
                self.requests_this_minute = 0
                self.tokens_this_minute = 0
                self.minute_started = current_time
            
            if self.requests_this_minute >= self.rpm:
                return False
            
            if self.tokens_this_minute + estimated_tokens > self.tpm:
                return False
            
            self.requests_this_minute += 1
            self.tokens_this_minute += estimated_tokens
            return True
    
    async def wait_and_acquire(self, estimated_tokens: int = 100, timeout: float = 60.0):
        start = time.time()
        while time.time() - start < timeout:
            if await self.acquire(estimated_tokens):
                return True
            await asyncio.sleep(1.0)
        raise TimeoutError("Rate limit wait timeout")
    
    def record_actual_tokens(self, tokens: int, estimated: int):
        self.tokens_this_minute += (tokens - estimated)


class LLMManager:
    """
    Manages LLM providers with automatic fallback, rate limiting,
    and usage tracking.
    """
    
    PROVIDERS = {
        "mistral": ProviderConfig(
            provider_class=MistralProvider,
            api_key_env="MISTRAL_API_KEY",
            priority=1,
            rate_limit_rpm=120,
            rate_limit_tpm=500000,
        ),
    }
    
    def __init__(
        self,
        default_provider: str = "mistral",
        enable_fallback: bool = True,
        enable_rate_limiting: bool = True,
    ):
        self.default_provider = default_provider
        self.enable_fallback = enable_fallback
        self.enable_rate_limiting = enable_rate_limiting
        
        self._providers: Dict[str, LLMProvider] = {}
        self._rate_limiters: Dict[str, RateLimiter] = {}
        self._usage_stats: Dict[str, UsageStats] = defaultdict(UsageStats)
        
        self._initialize_providers()
    
    def _initialize_providers(self):
        for name, config in self.PROVIDERS.items():
            if not config.enabled:
                continue
            
            api_key = os.environ.get(config.api_key_env, "")
            if not api_key:
                logger.warning(f"No API key found for {name} ({config.api_key_env})")
                continue
            
            try:
                provider = config.provider_class(
                    api_key=api_key,
                    base_url=config.base_url,
                )
                self._providers[name] = provider
                
                if self.enable_rate_limiting:
                    self._rate_limiters[name] = RateLimiter(
                        rpm=config.rate_limit_rpm,
                        tpm=config.rate_limit_tpm,
                    )
                
                logger.info(f"Initialized {name} provider")
            except Exception as e:
                logger.error(f"Failed to initialize {name}: {e}")
    
    def get_provider(self, name: Optional[str] = None) -> LLMProvider:
        name = name or self.default_provider
        
        if name not in self._providers:
            available = list(self._providers.keys())
            if not available:
                raise RuntimeError("No LLM providers available")
            name = available[0]
            logger.warning(f"Requested provider not available, using {name}")
        
        return self._providers[name]
    
    def list_providers(self) -> List[str]:
        return list(self._providers.keys())
    
    def get_usage_stats(self, provider: Optional[str] = None) -> Dict[str, UsageStats]:
        if provider:
            return {provider: self._usage_stats[provider]}
        return dict(self._usage_stats)
    
    async def complete(
        self,
        messages: List[LLMMessage],
        config: Optional[LLMConfig] = None,
        provider: Optional[str] = None,
    ) -> LLMResponse:
        """
        Generate a completion with automatic provider selection
        and rate limiting.
        """
        provider_name = provider or self.default_provider
        providers_to_try = [provider_name]
        
        if self.enable_fallback:
            for p in self._providers.keys():
                if p != provider_name:
                    providers_to_try.append(p)
        
        last_error = None
        
        for pname in providers_to_try:
            if pname not in self._providers:
                continue
            
            try:
                if self.enable_rate_limiting and pname in self._rate_limiters:
                    await self._rate_limiters[pname].wait_and_acquire()
                
                start_time = time.time()
                provider_instance = self._providers[pname]
                response = await provider_instance.complete(messages, config)
                latency_ms = (time.time() - start_time) * 1000
                
                self._usage_stats[pname].record_request(
                    response.usage,
                    latency_ms,
                    error=False,
                )
                
                return response
                
            except Exception as e:
                last_error = e
                logger.error(f"Provider {pname} failed: {e}")
                self._usage_stats[pname].record_request(
                    LLMUsage(),
                    0,
                    error=True,
                )
                continue
        
        raise RuntimeError(f"All providers failed. Last error: {last_error}")
    
    async def stream(
        self,
        messages: List[LLMMessage],
        config: Optional[LLMConfig] = None,
        provider: Optional[str] = None,
    ):
        """Stream a completion."""
        provider_name = provider or self.default_provider
        provider_instance = self.get_provider(provider_name)
        
        if self.enable_rate_limiting and provider_name in self._rate_limiters:
            await self._rate_limiters[provider_name].wait_and_acquire()
        
        async for chunk in provider_instance.stream(messages, config):
            yield chunk
    
    async def close(self):
        """Close all provider connections."""
        for provider in self._providers.values():
            if hasattr(provider, "close"):
                await provider.close()
    
    def __repr__(self) -> str:
        providers = ", ".join(self._providers.keys())
        return f"LLMManager(providers=[{providers}], default={self.default_provider})"
