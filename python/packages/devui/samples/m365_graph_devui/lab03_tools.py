"""Lab 03 – Multi-turn Agent (Python scaffold).

Goals:
- Maintain conversation state across multiple turns
- Demonstrate contextual understanding through conversation history
- Show how agents remember previous interactions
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
    """Create the Lab 03 multi-turn agent."""

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)
    return ChatAgent(
        name="MusicHistorian",
        instructions="You are a knowledgeable guide on Jamaican music history and culture.",
        chat_client=chat_client,
    )


async def main_async() -> None:
    agent = build_agent()
    thread = AgentThread()

    # First turn
    response1 = await agent.run("Tell me about Bob Marley.", thread=thread)
    print("Q: Tell me about Bob Marley.")
    print(f"A: {response1.text}\n")

    # Second turn - agent remembers context
    response2 = await agent.run("What was his most famous song?", thread=thread)
    print("Q: What was his most famous song?")
    print(f"A: {response2.text}\n")

    # Third turn - continuing the conversation
    response3 = await agent.run("What genre of music did he perform?", thread=thread)
    print("Q: What genre of music did he perform?")
    print(f"A: {response3.text}")


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
