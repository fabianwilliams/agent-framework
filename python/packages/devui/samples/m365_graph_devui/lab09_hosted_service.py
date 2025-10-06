"""Lab 09 – Hosted service / dependency injection (Python scaffold).

Goals (parity with .NET Agent_Step09_DependencyInjection):
- Illustrate how to host the agent in a long-running process with dependency injection
- Prepare integration points for DevUI telemetry instead of Aspire/OpenAI traces
- Optionally surface prompts via CLI while keeping the agent accessible via DevUI
"""

from __future__ import annotations

import asyncio
import os
import contextlib
from contextlib import asynccontextmanager
from typing import AsyncIterator, Optional

from agent_framework import ChatAgent
from agent_framework.devui import serve
from agent_framework.openai import OpenAIChatClient

# NOTE: This file intentionally avoids implementing the full hosted service pattern yet.
# Fill in the TODOs once the .NET lab parity requirements are finalized.


def build_agent(*, model_id: Optional[str] = None) -> ChatAgent:
    """Create the Lab 09 agent."""

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)
    return ChatAgent(
        name="Lab09HostedAgent",
        description="Scaffold for Lab 09 – hosted agent with DevUI telemetry.",
        instructions=(
            "You are a placeholder agent for Lab 09. Update instructions and logging "
            "to mirror the .NET dependency injection sample."
        ),
        chat_client=chat_client,
    )


@asynccontextmanager
async def hosted_agent() -> AsyncIterator[ChatAgent]:
    """Async context manager that will eventually manage shared resources."""

    agent = build_agent()
    try:
        yield agent
    finally:
        # TODO: Dispose of resources (telemetry exporters, caches, etc.) when added.
        pass


async def run_cli_prompt(agent: ChatAgent) -> None:
    """Placeholder CLI loop. Replace with richer console UX or DevUI hooks."""

    print("Type a prompt (empty input exits):")
    while True:
        prompt = input("> ").strip()
        if not prompt:
            break
        response = await agent.run(prompt)
        print(response.text)


async def main_async() -> None:
    async with hosted_agent() as agent:
        # TODO: Replace hard-coded port and add telemetry exporter configuration.
        ui_port = int(os.getenv("DEVUI_LAB09_PORT", "8092"))
        serve_task = asyncio.create_task(asyncio.to_thread(
            serve, entities=[agent], port=ui_port, auto_open=False
        ))
        try:
            await run_cli_prompt(agent)
        finally:
            serve_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await serve_task


def main() -> None:
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
