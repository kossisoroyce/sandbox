from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import json

from .base import (
    BaseAgent,
    Observation,
    Thought,
    Plan,
    Action,
    ActionResult,
    Reflection,
    AgentState,
)


class NodeType(str, Enum):
    START = "start"
    END = "end"
    DECISION = "decision"
    ACTION = "action"
    SUBGRAPH = "subgraph"


@dataclass
class GraphNode:
    id: str
    node_type: NodeType
    name: str
    handler: Optional[str] = None
    edges: Dict[str, str] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GraphState:
    current_node: str
    variables: Dict[str, Any] = field(default_factory=dict)
    history: List[str] = field(default_factory=list)
    iteration_count: int = 0


class GraphAgent(BaseAgent):
    """
    Graph-based Agent Implementation.
    
    Uses a state machine / graph structure to control agent flow.
    Ideal for complex workflows with conditional branching.
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.nodes: Dict[str, GraphNode] = {}
        self.graph_state: Optional[GraphState] = None
        self.handlers: Dict[str, Callable] = {}
        self.max_iterations = kwargs.get("max_iterations", 50)
        
        self._build_default_graph()
    
    def _build_default_graph(self):
        """Build a default agent graph."""
        self.add_node(GraphNode(
            id="start",
            node_type=NodeType.START,
            name="Start",
            edges={"next": "analyze"},
        ))
        
        self.add_node(GraphNode(
            id="analyze",
            node_type=NodeType.ACTION,
            name="Analyze Goal",
            handler="analyze_goal",
            edges={"next": "decide"},
        ))
        
        self.add_node(GraphNode(
            id="decide",
            node_type=NodeType.DECISION,
            name="Decision Point",
            handler="make_decision",
            edges={
                "need_info": "gather",
                "ready": "execute",
                "complete": "end",
            },
        ))
        
        self.add_node(GraphNode(
            id="gather",
            node_type=NodeType.ACTION,
            name="Gather Information",
            handler="gather_info",
            edges={"next": "decide"},
        ))
        
        self.add_node(GraphNode(
            id="execute",
            node_type=NodeType.ACTION,
            name="Execute Action",
            handler="execute_action",
            edges={"next": "evaluate"},
        ))
        
        self.add_node(GraphNode(
            id="evaluate",
            node_type=NodeType.DECISION,
            name="Evaluate Result",
            handler="evaluate_result",
            edges={
                "success": "decide",
                "failure": "recover",
            },
        ))
        
        self.add_node(GraphNode(
            id="recover",
            node_type=NodeType.ACTION,
            name="Recovery",
            handler="recover",
            edges={"next": "decide"},
        ))
        
        self.add_node(GraphNode(
            id="end",
            node_type=NodeType.END,
            name="End",
            edges={},
        ))
    
    def add_node(self, node: GraphNode):
        """Add a node to the graph."""
        self.nodes[node.id] = node
    
    def register_handler(self, name: str, handler: Callable):
        """Register a handler function for a node."""
        self.handlers[name] = handler
    
    def initialize(self, goal: str) -> AgentState:
        """Initialize agent and graph state."""
        state = super().initialize(goal)
        self.graph_state = GraphState(
            current_node="start",
            variables={"goal": goal},
        )
        return state
    
    async def observe(self, observation: Observation) -> Thought:
        """Process observation and update graph state."""
        if self.graph_state:
            self.graph_state.variables["last_observation"] = observation.data
        
        return Thought(
            content=f"Observation at node '{self.graph_state.current_node if self.graph_state else 'unknown'}'",
            reasoning=json.dumps(observation.data)[:200],
            tokens_used=0,
        )
    
    async def think(self, context: Dict[str, Any]) -> Thought:
        """Determine next graph transition."""
        if not self.graph_state:
            return Thought(content="Graph not initialized", reasoning="Error", tokens_used=0)
        
        current_node = self.nodes.get(self.graph_state.current_node)
        if not current_node:
            return Thought(content="Invalid node", reasoning="Error", tokens_used=0)
        
        analysis = f"At node: {current_node.name} ({current_node.node_type.value})"
        analysis += f"\nIteration: {self.graph_state.iteration_count}"
        analysis += f"\nPath: {' -> '.join(self.graph_state.history[-5:])}"
        
        return Thought(
            content=analysis,
            reasoning=f"Processing {current_node.node_type.value} node",
            tokens_used=20,
            metadata={
                "node": current_node,
                "context": context,
            },
        )
    
    async def plan(self, thought: Thought) -> Plan:
        """Create plan based on current graph node."""
        if not self.graph_state:
            return Plan(steps=["initialize"], reasoning="Need to initialize graph")
        
        current_node = self.nodes.get(self.graph_state.current_node)
        if not current_node:
            return Plan(steps=["error"], reasoning="Invalid node")
        
        if current_node.node_type == NodeType.END:
            return Plan(steps=["complete"], reasoning="Reached end node", is_complete=True)
        
        if current_node.node_type == NodeType.START:
            next_edge = current_node.edges.get("next", "end")
            return Plan(
                steps=[f"transition:{next_edge}"],
                reasoning="Starting graph traversal",
            )
        
        if current_node.handler:
            return Plan(
                steps=[f"execute:{current_node.handler}"],
                reasoning=f"Execute handler for {current_node.name}",
            )
        
        next_edge = list(current_node.edges.values())[0] if current_node.edges else "end"
        return Plan(
            steps=[f"transition:{next_edge}"],
            reasoning="Default transition",
        )
    
    async def act(self, plan: Plan, available_tools: List[str]) -> Action:
        """Execute graph action or transition."""
        step = plan.next_step()
        
        if not step or step == "complete":
            return Action(tool_name="complete", parameters={}, reasoning="Graph complete")
        
        if step.startswith("transition:"):
            target_node = step.split(":")[1]
            return Action(
                tool_name="graph_transition",
                parameters={"target": target_node},
                reasoning=f"Transitioning to {target_node}",
            )
        
        if step.startswith("execute:"):
            handler_name = step.split(":")[1]
            return Action(
                tool_name="graph_execute",
                parameters={
                    "handler": handler_name,
                    "variables": self.graph_state.variables if self.graph_state else {},
                },
                reasoning=f"Executing handler: {handler_name}",
            )
        
        return Action(tool_name="noop", parameters={}, reasoning="Unknown step type")
    
    async def reflect(self, result: ActionResult) -> Reflection:
        """Reflect and update graph state."""
        if not self.graph_state:
            return Reflection(
                insight="Graph not initialized",
                outcome_assessment="Error state",
                should_replan=True,
            )
        
        self.graph_state.iteration_count += 1
        
        if self.graph_state.iteration_count >= self.max_iterations:
            return Reflection(
                insight="Max iterations reached",
                outcome_assessment="Goal achieved - iteration limit",
                should_replan=False,
            )
        
        action = self.state.actions[-1] if self.state and self.state.actions else None
        
        if action and action.tool_name == "graph_transition":
            target = action.parameters.get("target", "end")
            if target in self.nodes:
                self.graph_state.history.append(self.graph_state.current_node)
                self.graph_state.current_node = target
                
                if self.nodes[target].node_type == NodeType.END:
                    return Reflection(
                        insight="Reached end node",
                        outcome_assessment="Goal achieved",
                        should_replan=False,
                    )
        
        if action and action.tool_name == "graph_execute":
            if result.success:
                output = result.output or {}
                if isinstance(output, dict):
                    next_edge = output.get("next_edge", "next")
                    self.graph_state.variables.update(output.get("variables", {}))
                else:
                    next_edge = "next"
                
                current_node = self.nodes.get(self.graph_state.current_node)
                if current_node and next_edge in current_node.edges:
                    target = current_node.edges[next_edge]
                    self.graph_state.history.append(self.graph_state.current_node)
                    self.graph_state.current_node = target
        
        return Reflection(
            insight=f"Processed node, now at: {self.graph_state.current_node}",
            outcome_assessment="Graph traversal continuing",
            should_replan=True,
        )
    
    def get_graph_visualization(self) -> Dict[str, Any]:
        """Get graph structure for visualization."""
        return {
            "nodes": [
                {
                    "id": n.id,
                    "type": n.node_type.value,
                    "name": n.name,
                    "edges": n.edges,
                }
                for n in self.nodes.values()
            ],
            "current_state": {
                "node": self.graph_state.current_node if self.graph_state else None,
                "iteration": self.graph_state.iteration_count if self.graph_state else 0,
            }
        }
