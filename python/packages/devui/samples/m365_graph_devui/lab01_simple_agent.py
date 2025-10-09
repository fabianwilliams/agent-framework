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
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

load_dotenv((Path(__file__).resolve().parent / '.env'), override=True)

from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient


def build_agent(*, model_id: Optional[str] = None) -> ChatAgent:
    """Create the Lab 01 agent mirroring the .NET simple agent sample."""

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)
    return ChatAgent(
        name="Professor JahMekYanBwoy",
        instructions="You are a PhD historian specializing in Jamaican history and Caribbean studies. Provide detailed, accurate information with cultural context and sensitivity.",
        chat_client=chat_client,
    )


async def run_once(agent: ChatAgent, prompt: str) -> None:
    """Execute a single agent run and print the text response."""

    response = await agent.run(prompt)
    if response.text:
        print(f"One-shot response:\n{response.text}\n")
    else:
        print("Agent returned no text response. Check model configuration.")


async def run_streaming(agent: ChatAgent, prompt: str) -> None:
    """Stream the agent output chunk-by-chunk, mirroring the .NET sample."""

    print("Streaming response:")
    async for update in agent.run_stream(prompt):
        if update.text:
            print(update.text, end="", flush=True)
    print("\n")


async def main_async() -> None:
    """Convenience entrypoint for manual testing during development."""

    agent = build_agent()
    await run_once(agent, "Tell me about the history of Jamaica.")
    await run_streaming(agent, "What are some important historical events in Jamaica?")


def main() -> None:
    """CLI entry point that runs the async workflow."""

    asyncio.run(main_async())


if __name__ == "__main__":
    main()
