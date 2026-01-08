"""
Unit tests for the Agent System.
"""

import pytest
import asyncio

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from runtime.agents.base import (
    BaseAgent,
    AgentPhase,
    AgentState,
    Observation,
    Thought,
    Plan,
    Action,
    ActionResult,
    Reflection,
)
from runtime.agents.react_agent import ReActAgent
from runtime.agents.planner_agent import PlannerAgent
from runtime.agents.graph_agent import GraphAgent, GraphNode, NodeType


class TestAgentState:
    """Tests for AgentState class."""
    
    def test_create_state(self):
        state = AgentState(goal="Test goal")
        assert state.goal == "Test goal"
        assert state.current_phase == AgentPhase.OBSERVE
        assert state.step_count == 0
        assert not state.is_complete
    
    def test_state_with_observations(self):
        state = AgentState(goal="Test")
        obs = Observation(data={"key": "value"})
        state.observations.append(obs)
        assert len(state.observations) == 1


class TestPlan:
    """Tests for Plan class."""
    
    def test_create_plan(self):
        plan = Plan(steps=["step1", "step2", "step3"])
        assert len(plan.steps) == 3
        assert plan.current_step == 0
        assert not plan.is_complete
    
    def test_next_step(self):
        plan = Plan(steps=["step1", "step2"])
        
        step = plan.next_step()
        assert step == "step1"
        assert plan.current_step == 1
        
        step = plan.next_step()
        assert step == "step2"
        assert plan.current_step == 2
        
        step = plan.next_step()
        assert step is None
        assert plan.is_complete
    
    def test_remaining_steps(self):
        plan = Plan(steps=["a", "b", "c"])
        plan.next_step()
        
        remaining = plan.remaining_steps()
        assert remaining == ["b", "c"]


class TestReActAgent:
    """Tests for ReActAgent class."""
    
    @pytest.fixture
    def agent(self):
        return ReActAgent(
            agent_id="test_react",
            tools=["calculator", "search"],
        )
    
    def test_initialize(self, agent):
        state = agent.initialize("Solve a math problem")
        assert state.goal == "Solve a math problem"
        assert agent.state is not None
    
    @pytest.mark.asyncio
    async def test_observe(self, agent):
        agent.initialize("Test")
        obs = Observation(data={"result": 42})
        thought = await agent.observe(obs)
        assert thought is not None
        assert isinstance(thought, Thought)
    
    @pytest.mark.asyncio
    async def test_think(self, agent):
        agent.initialize("Test goal")
        context = {
            "goal": "Test goal",
            "history": {},
        }
        thought = await agent.think(context)
        assert thought.content is not None
    
    @pytest.mark.asyncio
    async def test_plan(self, agent):
        agent.initialize("Test")
        thought = Thought(
            content="Need to calculate",
            reasoning="Testing",
            metadata={"raw_response": "Thought: test\nAction: calculator\nAction Input: {}"},
        )
        plan = await agent.plan(thought)
        assert isinstance(plan, Plan)
    
    @pytest.mark.asyncio
    async def test_act(self, agent):
        agent.initialize("Test")
        agent.state.thoughts.append(Thought(
            content="Test",
            reasoning="Test",
            metadata={"raw_response": "Thought: test\nAction: noop\nAction Input: {}"},
        ))
        plan = Plan(steps=["noop"])
        action = await agent.act(plan, ["noop", "calculator"])
        assert isinstance(action, Action)
    
    @pytest.mark.asyncio
    async def test_reflect(self, agent):
        agent.initialize("Test")
        result = ActionResult(
            action_id="test",
            success=True,
            output={"data": "test"},
        )
        reflection = await agent.reflect(result)
        assert isinstance(reflection, Reflection)
        assert not reflection.should_replan


class TestPlannerAgent:
    """Tests for PlannerAgent class."""
    
    @pytest.fixture
    def agent(self):
        return PlannerAgent(
            agent_id="test_planner",
            tools=["fs_read", "fs_write"],
        )
    
    def test_initialize(self, agent):
        state = agent.initialize("Complete a multi-step task")
        assert state.goal == "Complete a multi-step task"
    
    @pytest.mark.asyncio
    async def test_creates_plan(self, agent):
        agent.initialize("Test task")
        thought = Thought(content="Analysis", reasoning="Test", metadata={"context": {}})
        plan = await agent.plan(thought)
        assert isinstance(plan, Plan)
        assert len(plan.steps) > 0
    
    @pytest.mark.asyncio
    async def test_consecutive_failures_trigger_replan(self, agent):
        agent.initialize("Test")
        agent.replan_threshold = 2
        
        for _ in range(3):
            result = ActionResult(action_id="test", success=False, output=None, error="Failed")
            reflection = await agent.reflect(result)
        
        assert reflection.should_replan


class TestGraphAgent:
    """Tests for GraphAgent class."""
    
    @pytest.fixture
    def agent(self):
        return GraphAgent(agent_id="test_graph")
    
    def test_default_graph_structure(self, agent):
        assert "start" in agent.nodes
        assert "end" in agent.nodes
        assert agent.nodes["start"].node_type == NodeType.START
        assert agent.nodes["end"].node_type == NodeType.END
    
    def test_initialize_graph_state(self, agent):
        agent.initialize("Test goal")
        assert agent.graph_state is not None
        assert agent.graph_state.current_node == "start"
        assert agent.graph_state.variables["goal"] == "Test goal"
    
    def test_add_custom_node(self, agent):
        agent.add_node(GraphNode(
            id="custom",
            node_type=NodeType.ACTION,
            name="Custom Node",
            handler="custom_handler",
            edges={"next": "end"},
        ))
        assert "custom" in agent.nodes
    
    def test_graph_visualization(self, agent):
        agent.initialize("Test")
        viz = agent.get_graph_visualization()
        assert "nodes" in viz
        assert "current_state" in viz
        assert len(viz["nodes"]) > 0
    
    @pytest.mark.asyncio
    async def test_graph_traversal(self, agent):
        agent.initialize("Test")
        
        obs = Observation(data={})
        thought = await agent.observe(obs)
        assert thought is not None
        
        thought = await agent.think({"goal": "Test"})
        assert "At node" in thought.content


class TestAgentStep:
    """Integration tests for agent step execution."""
    
    @pytest.fixture
    def react_agent(self):
        return ReActAgent(agent_id="step_test", tools=["noop"])
    
    @pytest.mark.asyncio
    async def test_full_step(self, react_agent):
        react_agent.initialize("Complete test task")
        
        obs = Observation(data={"status": "ready"})
        action = await react_agent.step(obs, ["noop"])
        
        assert react_agent.state.step_count == 1
        assert len(react_agent.state.observations) == 1
        assert len(react_agent.state.thoughts) > 0
    
    @pytest.mark.asyncio
    async def test_process_result(self, react_agent):
        react_agent.initialize("Test")
        
        obs = Observation(data={})
        await react_agent.step(obs, ["noop"])
        
        result = ActionResult(
            action_id="test",
            success=True,
            output="Success",
        )
        reflection = await react_agent.process_result(result)
        
        assert len(react_agent.state.results) == 1
        assert len(react_agent.state.reflections) == 1
