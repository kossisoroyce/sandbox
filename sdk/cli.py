#!/usr/bin/env python3
"""
SBaaS Command Line Interface

Usage:
    sbaas sandboxes list
    sbaas sandboxes create --name "My Sandbox"
    sbaas sandboxes start <sandbox_id>
    sbaas runs create <sandbox_id> --agent <agent_id> --goal "Do something"
"""

import argparse
import asyncio
import json
import sys
import os
from typing import Optional

from .async_client import AsyncSBaaSClient, SBaaSError


def get_client() -> AsyncSBaaSClient:
    """Get configured client from environment."""
    return AsyncSBaaSClient(
        base_url=os.environ.get("SBAAS_API_URL", "http://localhost:8000"),
        api_key=os.environ.get("SBAAS_API_KEY"),
    )


def print_json(data):
    """Pretty print JSON data."""
    print(json.dumps(data, indent=2, default=str))


def print_table(headers: list, rows: list):
    """Print data as table."""
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    
    header_line = " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers))
    print(header_line)
    print("-" * len(header_line))
    
    for row in rows:
        print(" | ".join(str(cell).ljust(widths[i]) for i, cell in enumerate(row)))


async def cmd_sandboxes_list(args):
    """List sandboxes."""
    async with get_client() as client:
        sandboxes = await client.sandboxes.list(status=args.status)
        
        if args.json:
            print_json([{"id": s.id, "name": s.name, "status": s.status} for s in sandboxes])
        else:
            rows = [[s.id, s.name, s.status, s.isolation_level] for s in sandboxes]
            print_table(["ID", "Name", "Status", "Isolation"], rows)


async def cmd_sandboxes_create(args):
    """Create a sandbox."""
    async with get_client() as client:
        sandbox = await client.sandboxes.create(
            name=args.name,
            description=args.description,
            template_id=args.template,
            isolation_level=args.isolation,
        )
        
        if args.json:
            print_json({"id": sandbox.id, "name": sandbox.name, "status": sandbox.status})
        else:
            print(f"Created sandbox: {sandbox.id}")


async def cmd_sandboxes_start(args):
    """Start a sandbox."""
    async with get_client() as client:
        sandbox = await client.sandboxes.start(args.sandbox_id)
        print(f"Sandbox {sandbox.id} status: {sandbox.status}")


async def cmd_sandboxes_stop(args):
    """Stop a sandbox."""
    async with get_client() as client:
        sandbox = await client.sandboxes.stop(args.sandbox_id)
        print(f"Sandbox {sandbox.id} status: {sandbox.status}")


async def cmd_sandboxes_delete(args):
    """Delete a sandbox."""
    async with get_client() as client:
        await client.sandboxes.delete(args.sandbox_id)
        print(f"Deleted sandbox: {args.sandbox_id}")


async def cmd_agents_list(args):
    """List agents."""
    async with get_client() as client:
        agents = await client.agents.list()
        
        if args.json:
            print_json([{"id": a.id, "name": a.name, "type": a.agent_type} for a in agents])
        else:
            rows = [[a.id, a.name, a.agent_type, len(a.tools)] for a in agents]
            print_table(["ID", "Name", "Type", "Tools"], rows)


async def cmd_agents_create(args):
    """Create an agent."""
    async with get_client() as client:
        tools = args.tools.split(",") if args.tools else []
        agent = await client.agents.create(
            name=args.name,
            agent_type=args.type,
            tools=tools,
        )
        
        if args.json:
            print_json({"id": agent.id, "name": agent.name})
        else:
            print(f"Created agent: {agent.id}")


async def cmd_runs_list(args):
    """List runs."""
    async with get_client() as client:
        runs = await client.runs.list(sandbox_id=args.sandbox, status=args.status)
        
        if args.json:
            print_json([{"id": r.id, "status": r.status, "steps": r.current_step} for r in runs])
        else:
            rows = [[r.id, r.sandbox_id[:12], r.status, r.current_step, r.total_tokens] for r in runs]
            print_table(["ID", "Sandbox", "Status", "Steps", "Tokens"], rows)


async def cmd_runs_create(args):
    """Create and start a run."""
    async with get_client() as client:
        run = await client.runs.create(
            sandbox_id=args.sandbox_id,
            agent_id=args.agent,
            initial_goal=args.goal,
        )
        print(f"Created run: {run.id}")
        
        if args.start:
            run = await client.runs.start(run.id)
            print(f"Started run: {run.id}")
        
        if args.wait:
            print("Waiting for completion...")
            run = await client.runs.wait_for_completion(run.id)
            print(f"Run completed with status: {run.status}")


async def cmd_runs_trace(args):
    """Get run trace."""
    async with get_client() as client:
        trace = await client.runs.get_trace(args.run_id)
        print_json(trace)


async def cmd_health(args):
    """Check API health."""
    async with get_client() as client:
        health = await client.health()
        print_json(health)


def main():
    parser = argparse.ArgumentParser(
        prog="sbaas",
        description="SBaaS Command Line Interface",
    )
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Sandboxes
    sandboxes = subparsers.add_parser("sandboxes", help="Sandbox operations")
    sandbox_sub = sandboxes.add_subparsers(dest="subcommand")
    
    sandbox_list = sandbox_sub.add_parser("list", help="List sandboxes")
    sandbox_list.add_argument("--status", help="Filter by status")
    sandbox_list.add_argument("--json", action="store_true")
    sandbox_list.set_defaults(func=cmd_sandboxes_list)
    
    sandbox_create = sandbox_sub.add_parser("create", help="Create sandbox")
    sandbox_create.add_argument("--name", required=True, help="Sandbox name")
    sandbox_create.add_argument("--description", help="Description")
    sandbox_create.add_argument("--template", help="Template ID")
    sandbox_create.add_argument("--isolation", default="L2_CONTAINER", help="Isolation level")
    sandbox_create.add_argument("--json", action="store_true")
    sandbox_create.set_defaults(func=cmd_sandboxes_create)
    
    sandbox_start = sandbox_sub.add_parser("start", help="Start sandbox")
    sandbox_start.add_argument("sandbox_id", help="Sandbox ID")
    sandbox_start.set_defaults(func=cmd_sandboxes_start)
    
    sandbox_stop = sandbox_sub.add_parser("stop", help="Stop sandbox")
    sandbox_stop.add_argument("sandbox_id", help="Sandbox ID")
    sandbox_stop.set_defaults(func=cmd_sandboxes_stop)
    
    sandbox_delete = sandbox_sub.add_parser("delete", help="Delete sandbox")
    sandbox_delete.add_argument("sandbox_id", help="Sandbox ID")
    sandbox_delete.set_defaults(func=cmd_sandboxes_delete)
    
    # Agents
    agents = subparsers.add_parser("agents", help="Agent operations")
    agent_sub = agents.add_subparsers(dest="subcommand")
    
    agent_list = agent_sub.add_parser("list", help="List agents")
    agent_list.add_argument("--json", action="store_true")
    agent_list.set_defaults(func=cmd_agents_list)
    
    agent_create = agent_sub.add_parser("create", help="Create agent")
    agent_create.add_argument("--name", required=True, help="Agent name")
    agent_create.add_argument("--type", default="react", help="Agent type")
    agent_create.add_argument("--tools", help="Comma-separated tool IDs")
    agent_create.add_argument("--json", action="store_true")
    agent_create.set_defaults(func=cmd_agents_create)
    
    # Runs
    runs = subparsers.add_parser("runs", help="Run operations")
    run_sub = runs.add_subparsers(dest="subcommand")
    
    run_list = run_sub.add_parser("list", help="List runs")
    run_list.add_argument("--sandbox", help="Filter by sandbox ID")
    run_list.add_argument("--status", help="Filter by status")
    run_list.add_argument("--json", action="store_true")
    run_list.set_defaults(func=cmd_runs_list)
    
    run_create = run_sub.add_parser("create", help="Create run")
    run_create.add_argument("sandbox_id", help="Sandbox ID")
    run_create.add_argument("--agent", required=True, help="Agent ID")
    run_create.add_argument("--goal", required=True, help="Initial goal")
    run_create.add_argument("--start", action="store_true", help="Start immediately")
    run_create.add_argument("--wait", action="store_true", help="Wait for completion")
    run_create.add_argument("--json", action="store_true")
    run_create.set_defaults(func=cmd_runs_create)
    
    run_trace = run_sub.add_parser("trace", help="Get run trace")
    run_trace.add_argument("run_id", help="Run ID")
    run_trace.set_defaults(func=cmd_runs_trace)
    
    # Health
    health = subparsers.add_parser("health", help="Check API health")
    health.set_defaults(func=cmd_health)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    if hasattr(args, "func"):
        try:
            asyncio.run(args.func(args))
        except SBaaSError as e:
            print(f"Error: {e.message}", file=sys.stderr)
            sys.exit(1)
        except KeyboardInterrupt:
            print("\nAborted.", file=sys.stderr)
            sys.exit(130)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
