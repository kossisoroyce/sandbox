"""
Integration tests for the complete Runtime system.
"""

import pytest
import asyncio

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from runtime.agents import ReActAgent, PlannerAgent, Observation, ActionResult
from runtime.environments import BankingEnvironment, EnvironmentAction
from runtime.memory import MemoryManager, MemoryConfig, MemoryLayer
from runtime.tools import ToolExecutor, PolicyContext, get_builtin_tools


class TestAgentEnvironmentIntegration:
    """Tests for Agent + Environment integration."""
    
    @pytest.fixture
    def banking_env(self):
        env = BankingEnvironment(config={"num_customers": 3, "fraud_probability": 0.3})
        env.initialize(seed=42)
        return env
    
    @pytest.fixture
    def react_agent(self):
        return ReActAgent(
            agent_id="integration_test",
            tools=["view_account", "review_transaction", "flag_suspicious"],
        )
    
    @pytest.mark.asyncio
    async def test_agent_observes_environment(self, react_agent, banking_env):
        react_agent.initialize("Review pending transactions for fraud")
        
        env_obs = banking_env.observe()
        agent_obs = Observation(data=env_obs.to_dict())
        
        thought = await react_agent.observe(agent_obs)
        
        assert thought is not None
        assert react_agent.state.observations[-1].data is not None
    
    @pytest.mark.asyncio
    async def test_agent_step_with_environment(self, react_agent, banking_env):
        react_agent.initialize("Analyze banking data")
        
        env_obs = banking_env.observe()
        agent_obs = Observation(data=env_obs.to_dict())
        
        action = await react_agent.step(agent_obs, ["noop", "view_account"])
        
        assert react_agent.state.step_count == 1
        assert action is not None or react_agent.state.current_plan is not None


class TestAgentMemoryIntegration:
    """Tests for Agent + Memory integration."""
    
    @pytest.fixture
    def memory_manager(self):
        config = MemoryConfig(
            working_capacity=10,
            short_term_capacity=50,
            enable_auto_consolidation=False,
        )
        return MemoryManager(config=config)
    
    @pytest.fixture
    def planner_agent(self):
        return PlannerAgent(agent_id="memory_test", tools=["calculator"])
    
    @pytest.mark.asyncio
    async def test_agent_stores_thoughts_in_memory(self, planner_agent, memory_manager):
        planner_agent.initialize("Solve math problems")
        
        obs = Observation(data={"problem": "2 + 2"})
        thought = await planner_agent.observe(obs)
        
        await memory_manager.add(
            content=thought.content,
            layer=MemoryLayer.WORKING,
            tags=["thought", "observation"],
        )
        
        memories = await memory_manager.remember("observation")
        assert len(memories) > 0
    
    @pytest.mark.asyncio
    async def test_agent_retrieves_relevant_memories(self, planner_agent, memory_manager):
        await memory_manager.add(
            content="Previous calculation: 5 * 5 = 25",
            layer=MemoryLayer.SHORT_TERM,
            tags=["calculation"],
        )
        await memory_manager.add(
            content="Weather is sunny today",
            layer=MemoryLayer.SHORT_TERM,
            tags=["weather"],
        )
        
        relevant = await memory_manager.remember("calculation math")
        
        assert any("calculation" in str(m.content) for m in relevant)


class TestAgentToolIntegration:
    """Tests for Agent + Tool integration."""
    
    @pytest.fixture
    def tool_executor(self):
        executor = ToolExecutor()
        for tool in get_builtin_tools("/tmp/sandbox"):
            executor.register_tool(tool)
        return executor
    
    @pytest.fixture
    def policy_context(self):
        return PolicyContext(
            user_id="test_user",
            org_id="test_org",
            sandbox_id="test_sandbox",
            run_id="test_run",
            step_number=1,
        )
    
    @pytest.mark.asyncio
    async def test_agent_uses_tool_through_executor(self, tool_executor, policy_context):
        result = await tool_executor.execute(
            "calculator",
            {"expression": "10 * 10"},
            policy_context,
        )
        
        assert result.success
        assert result.output["result"] == 100
    
    @pytest.mark.asyncio
    async def test_tool_policy_enforcement(self, tool_executor, policy_context):
        result = await tool_executor.execute(
            "nonexistent_tool",
            {},
            policy_context,
        )
        
        assert not result.success
        assert "not found" in result.error.lower()


class TestFullAgentLoop:
    """Tests for complete agent execution loops."""
    
    @pytest.fixture
    def setup(self):
        env = BankingEnvironment(config={"num_customers": 2})
        env.initialize(seed=42)
        
        agent = ReActAgent(
            agent_id="full_loop_test",
            tools=["view_account", "check_balance", "review_transaction"],
        )
        agent.initialize("Review all pending transactions")
        
        memory = MemoryManager(config=MemoryConfig(enable_auto_consolidation=False))
        
        return {"env": env, "agent": agent, "memory": memory}
    
    @pytest.mark.asyncio
    async def test_multiple_steps(self, setup):
        env = setup["env"]
        agent = setup["agent"]
        memory = setup["memory"]
        
        for step in range(3):
            env_obs = env.observe()
            agent_obs = Observation(data=env_obs.to_dict())
            
            action = await agent.step(agent_obs, list(env.get_valid_actions()))
            
            if action and action.tool_name != "noop":
                env_action = EnvironmentAction(
                    action_type=action.tool_name,
                    parameters=action.parameters,
                )
                outcome = env.apply(env_action)
                
                result = ActionResult(
                    action_id=action.action_id,
                    success=outcome.success,
                    output=outcome.to_dict(),
                )
                await agent.process_result(result)
                
                await memory.add(
                    content=f"Step {step}: {action.tool_name} -> {outcome.success}",
                    layer=MemoryLayer.EPISODIC,
                )
        
        assert agent.state.step_count == 3
        
        episodic = await memory.store.list_by_layer(MemoryLayer.EPISODIC)
        assert len(episodic) > 0
    
    @pytest.mark.asyncio
    async def test_goal_completion_detection(self, setup):
        agent = setup["agent"]
        
        result = ActionResult(
            action_id="final",
            success=True,
            output={"message": "All transactions reviewed"},
        )
        
        class MockReflection:
            outcome_assessment = "Goal achieved - all transactions processed"
        
        agent.state.reflections.append(MockReflection())
        
        assert agent.is_goal_achieved()
