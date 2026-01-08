"""
Pytest configuration and shared fixtures for SBaaS tests.
"""

import pytest
import asyncio
from typing import Generator, AsyncGenerator
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def sample_sandbox_config():
    """Sample sandbox configuration."""
    return {
        "name": "test-sandbox",
        "description": "Test sandbox for unit tests",
        "isolation_level": "L2_CONTAINER",
        "resources": {
            "cpu_cores": 1.0,
            "memory_mb": 2048,
            "disk_mb": 1024,
        },
    }


@pytest.fixture
def sample_agent_config():
    """Sample agent configuration."""
    return {
        "name": "test-agent",
        "agent_type": "react",
        "tools": ["fs_read_file", "calculator"],
        "system_prompt": "You are a helpful test agent.",
    }


@pytest.fixture
def sample_run_config():
    """Sample run configuration."""
    return {
        "max_steps": 10,
        "max_tokens": 1000,
        "time_dilation": 1.0,
        "memory_policy": "default",
        "tool_policy": "restricted",
    }


@pytest.fixture
def mock_environment_state():
    """Mock environment state for testing."""
    return {
        "step": 0,
        "data": {"key": "value"},
        "entities": [
            {"id": "e1", "type": "test"},
            {"id": "e2", "type": "test"},
        ],
    }


@pytest.fixture
def mock_observation():
    """Mock observation for testing."""
    return {
        "visible_state": {"key": "value"},
        "events": [],
        "messages": ["Test message"],
    }
