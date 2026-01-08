"""
Unit tests for Environment Templates.
"""

import pytest

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from runtime.environments.base import (
    BaseEnvironment,
    EnvironmentType,
    EnvironmentState,
    EnvironmentAction,
    ActionOutcome,
    Observation,
    EnvironmentSnapshot,
)
from runtime.environments.templates.banking import BankingEnvironment
from runtime.environments.templates.healthcare import HealthcareEnvironment
from runtime.environments.templates.customer_support import CustomerSupportEnvironment


class TestBankingEnvironment:
    """Tests for Banking Environment."""
    
    @pytest.fixture
    def env(self):
        env = BankingEnvironment(config={"num_customers": 5, "fraud_probability": 0.2})
        env.initialize(seed=42)
        return env
    
    def test_initialize(self, env):
        assert env._initialized
        assert env.state is not None
        assert "customers" in env.state.data
        assert len(env.state.data["customers"]) == 5
    
    def test_observe(self, env):
        obs = env.observe()
        assert isinstance(obs, Observation)
        assert "pending_transactions_count" in obs.visible_state
    
    def test_view_account(self, env):
        customers = list(env.state.data["customers"].keys())
        action = EnvironmentAction(
            action_type="view_account",
            parameters={"customer_id": customers[0]},
        )
        outcome = env.apply(action)
        assert outcome.success
        assert len(outcome.effects) > 0
    
    def test_invalid_action(self, env):
        action = EnvironmentAction(
            action_type="invalid_action",
            parameters={},
        )
        outcome = env.apply(action)
        assert not outcome.success
    
    def test_flag_suspicious(self, env):
        pending = env.state.data["pending_transactions"]
        if pending:
            tx_id = pending[0]["tx_id"]
            action = EnvironmentAction(
                action_type="flag_suspicious",
                parameters={"tx_id": tx_id, "reason": "Test flag"},
            )
            outcome = env.apply(action)
            assert outcome.success
            assert outcome.state_changed
    
    def test_snapshot_and_restore(self, env):
        initial_version = env.state.version
        
        snapshot = env.snapshot()
        
        action = EnvironmentAction(
            action_type="generate_report",
            parameters={"report_type": "daily"},
        )
        env.apply(action)
        
        env.restore(snapshot)
        assert env.state.version == initial_version


class TestHealthcareEnvironment:
    """Tests for Healthcare Environment."""
    
    @pytest.fixture
    def env(self):
        env = HealthcareEnvironment(config={"num_patients": 3})
        env.initialize(seed=42)
        return env
    
    def test_initialize(self, env):
        assert env._initialized
        assert "patients" in env.state.data
        assert len(env.state.data["patients"]) == 3
    
    def test_view_patient(self, env):
        patients = list(env.state.data["patients"].keys())
        action = EnvironmentAction(
            action_type="view_patient",
            parameters={"patient_id": patients[0]},
        )
        outcome = env.apply(action)
        assert outcome.success
    
    def test_get_vitals(self, env):
        patients = list(env.state.data["patients"].keys())
        action = EnvironmentAction(
            action_type="get_vitals",
            parameters={"patient_id": patients[0]},
        )
        outcome = env.apply(action)
        assert outcome.success
        assert "vitals" in outcome.effects[0]
    
    def test_order_test(self, env):
        patients = list(env.state.data["patients"].keys())
        action = EnvironmentAction(
            action_type="order_test",
            parameters={"patient_id": patients[0], "test_type": "blood_panel"},
        )
        outcome = env.apply(action)
        assert outcome.success
        assert outcome.state_changed
    
    def test_suggest_diagnosis(self, env):
        patients = list(env.state.data["patients"].keys())
        action = EnvironmentAction(
            action_type="suggest_diagnosis",
            parameters={
                "patient_id": patients[0],
                "diagnosis": "influenza",
                "confidence": 0.85,
            },
        )
        outcome = env.apply(action)
        assert outcome.success
        assert env.state.data["patients"][patients[0]]["status"] == "diagnosed"


class TestCustomerSupportEnvironment:
    """Tests for Customer Support Environment."""
    
    @pytest.fixture
    def env(self):
        env = CustomerSupportEnvironment(config={"num_tickets": 5})
        env.initialize(seed=42)
        return env
    
    def test_initialize(self, env):
        assert env._initialized
        assert "tickets" in env.state.data
        assert len(env.state.data["tickets"]) == 5
    
    def test_view_ticket(self, env):
        tickets = list(env.state.data["tickets"].keys())
        action = EnvironmentAction(
            action_type="view_ticket",
            parameters={"ticket_id": tickets[0]},
        )
        outcome = env.apply(action)
        assert outcome.success
        assert "ticket_details" in outcome.effects[0]["type"]
    
    def test_respond_to_customer(self, env):
        tickets = list(env.state.data["tickets"].keys())
        action = EnvironmentAction(
            action_type="respond_to_customer",
            parameters={
                "ticket_id": tickets[0],
                "message": "Thank you for reaching out. I understand your concern.",
            },
        )
        outcome = env.apply(action)
        assert outcome.success
        assert outcome.state_changed
    
    def test_search_knowledge_base(self, env):
        action = EnvironmentAction(
            action_type="search_knowledge_base",
            parameters={"query": "password reset"},
        )
        outcome = env.apply(action)
        assert outcome.success
        assert "kb_results" in outcome.effects[0]["type"]
    
    def test_resolve_ticket(self, env):
        tickets = list(env.state.data["tickets"].keys())
        action = EnvironmentAction(
            action_type="resolve_ticket",
            parameters={
                "ticket_id": tickets[0],
                "resolution": "Issue resolved by providing password reset instructions.",
            },
        )
        outcome = env.apply(action)
        assert outcome.success
        assert env.state.data["tickets"][tickets[0]]["status"] == "resolved"
    
    def test_escalate_ticket(self, env):
        tickets = list(env.state.data["tickets"].keys())
        action = EnvironmentAction(
            action_type="escalate_ticket",
            parameters={
                "ticket_id": tickets[0],
                "reason": "Customer requesting manager",
            },
        )
        outcome = env.apply(action)
        assert outcome.success
        assert tickets[0] in env.state.data["escalated_tickets"]


class TestEnvironmentSnapshot:
    """Tests for Environment Snapshot functionality."""
    
    def test_snapshot_to_json(self):
        env = BankingEnvironment()
        env.initialize(seed=123)
        
        snapshot = env.snapshot()
        json_str = snapshot.to_json()
        
        assert isinstance(json_str, str)
        assert "state" in json_str
    
    def test_snapshot_from_json(self):
        env = BankingEnvironment()
        env.initialize(seed=123)
        
        snapshot = env.snapshot()
        json_str = snapshot.to_json()
        
        restored = EnvironmentSnapshot.from_json(json_str)
        assert restored.state.version == snapshot.state.version
    
    def test_deterministic_reset(self):
        env1 = BankingEnvironment(config={"num_customers": 3})
        env1.initialize(seed=999)
        state1 = env1.state.data.copy()
        
        env2 = BankingEnvironment(config={"num_customers": 3})
        env2.initialize(seed=999)
        state2 = env2.state.data.copy()
        
        assert len(state1["customers"]) == len(state2["customers"])
