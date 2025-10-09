"""Lab 02 – Images with Agent (Python scaffold).

Goals:
- Demonstrate image handling with agents
- Process and respond to image inputs
- Show multi-modal capabilities
"""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

load_dotenv((Path(__file__).resolve().parent / '.env'), override=True)

from agent_framework import AgentThread, ChatAgent
from agent_framework.openai import OpenAIChatClient


def build_agent(*, model_id: Optional[str] = None) -> ChatAgent:
    """Construct the Lab 02 agent for image analysis."""

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)
    return ChatAgent(
        name="ImageAnalyzer",
        instructions="You are an expert at analyzing images and providing detailed descriptions.",
        chat_client=chat_client,
    )


async def run_thread_demo(agent: ChatAgent) -> None:
    """Show how to reuse a thread across multiple prompts."""

    thread = AgentThread()
    first = await agent.run("What can you tell me about image analysis?", thread=thread)
    print(first.text)
    print("\n---\n")

    follow_up = await agent.run(
        "What types of images would be most interesting to analyze?",
        thread=thread,
    )
    print(follow_up.text)


async def main_async() -> None:
    agent = build_agent()
    await run_thread_demo(agent)


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
