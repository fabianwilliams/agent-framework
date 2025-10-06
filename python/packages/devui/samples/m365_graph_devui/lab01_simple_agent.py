"""Lab 01 – Running an agent (Python scaffold).

Goals (parity with .NET Agent_Step01_Running):
- Create a simple ChatAgent backed by OpenAI (default gpt-4o-mini)
- Demonstrate single response + streaming response handling
- Prepare hooks for exposing telemetry via DevUI

Fill in the TODOs below to complete the lab implementation.
"""

from __future__ import annotations

import asyncio
import os
from typing import Optional

from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient


def build_agent(*, model_id: Optional[str] = None) -> ChatAgent:
    """Create the Lab 01 agent; customize instructions when porting the .NET lab."""

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)
    return ChatAgent(
        name="Lab01SimpleAgent",
        description="Scaffold for Lab 01 – single-run and streaming agent sample.",
        instructions=(
            "You are a placeholder agent for Lab 01. Once ported, mirror the .NET "
            "lab instructions (joke-telling agent) and update the response demo."
        ),
        chat_client=chat_client,
    )


async def run_once(agent: ChatAgent, prompt: str) -> None:
    """Execute a single agent run. Replace logic with the final lab behavior."""

    # TODO: Mirror the .NET lab by adding streaming output and richer formatting.
    response = await agent.run(prompt)
    print(response.text)


async def run_streaming(agent: ChatAgent, prompt: str) -> None:
    """Execute the streaming variant of the lab once tool parity is added."""

    # TODO: Replace this placeholder with iterator handling for streaming responses.
    async for update in agent.run_streaming(prompt):
        print(update.delta, end="")
    print()


async def main_async() -> None:
    """Convenience entrypoint for manual testing during development."""

    agent = build_agent()
    await run_once(agent, "Tell me a joke about a pirate.")
    await run_streaming(agent, "Tell me a joke about a pirate.")


def main() -> None:
    """CLI entry point that runs the async workflow."""

    asyncio.run(main_async())


if __name__ == "__main__":
    main()
