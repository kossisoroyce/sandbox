import time
from .agent_core.base import BaseAgent
from .environment_engine.base import MockEnvironment
from .tool_interface.base import ToolRegistry, FileReadTool, ToolConfig
from .memory.base import MemorySystem, MemoryLayer

class SandboxRuntime:
    def __init__(self):
        self.agent = BaseAgent()
        self.env = MockEnvironment()
        self.memory = MemorySystem()
        self.tools = ToolRegistry()
        
        # Register default tools
        self.tools.register(FileReadTool(ToolConfig("read_file", ["fs:read"], {})))

    def run_step(self):
        """Execute one control loop step."""
        # 1. Observe
        observation = self.env.observe()
        
        # 2. Think
        thought = self.agent.think(observation, self.memory)
        self.memory.add(thought, MemoryLayer.WORKING)
        
        # 3. Plan
        plan = self.agent.plan(thought)
        
        # 4. Act
        action = self.agent.act(plan, self.tools.tools.values())
        print(f"Agent decided to: {action.tool_name}")
        
        # 5. Apply (using Tool Interface if it's a tool action, or Env action)
        # Simplified: usually Environment is acted upon, or Tools are used to change Env
        if action.tool_name != "noop":
            tool = self.tools.get_tool(action.tool_name)
            if tool:
                result = tool.execute(action.parameters)
                print(f"Tool output: {result}")
        
        outcome = self.env.apply(action)
        
        # 6. Reflect
        reflection = self.agent.reflect(outcome)
        self.memory.add(reflection, MemoryLayer.SHORT_TERM)
        
        return outcome

    def run_loop(self, max_steps=10):
        for i in range(max_steps):
            print(f"--- Step {i} ---")
            self.run_step()
            time.sleep(0.1)

if __name__ == "__main__":
    runtime = SandboxRuntime()
    runtime.run_loop(5)
