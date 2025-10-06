"""Lab 02 – Multi-turn conversation with threads (Python scaffold).

Goals (parity with .NET Agent_Step02_MultiturnConversation):
- Maintain conversation state across multiple turns
- Demonstrate both standard and streaming runs sharing the same thread
- Surface thread identifiers so DevUI can display history later
"""

from __future__ import annotations

import asyncio
import os
from typing import Optional

from agent_framework import ChatAgent, ChatThread
from agent_framework.openai import OpenAIChatClient


def build_agent(*, model_id: Optional[str] = None) -> ChatAgent:
    """Construct the Lab 02 agent with placeholder instructions."""

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)
    return ChatAgent(
        name="Lab02ThreadsAgent",
        description="Scaffold for Lab 02 – demonstrates thread reuse.",
        instructions=(
            "You are a placeholder agent for Lab 02. Update instructions to match "
            "the .NET multiturn conversation lab when porting."
        ),
        chat_client=chat_client,
    )


async def run_thread_demo(agent: ChatAgent) -> None:
    """Show how to reuse a thread across multiple prompts."""

    thread: ChatThread = agent.get_new_thread()
    first = await agent.run("Tell me a joke about a pirate.", thread=thread)
    print(first.text)

    follow_up = await agent.run(
        "Now add some emojis to the joke and tell it in the voice of a parrot.",
        thread=thread,
    )
    print(follow_up.text)

    # TODO: Add streaming demonstrations once parity implementation is ready.


async def main_async() -> None:
    agent = build_agent()
    await run_thread_demo(agent)


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
