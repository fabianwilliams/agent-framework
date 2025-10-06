"""Lab 03 – Function tools (Python scaffold).

Goals (parity with .NET Agent_Step03_UsingFunctionTools):
- Register a Python callable as a tool using `typing.Annotated`
- Demonstrate how an agent can call the tool during a conversation
- Prepare hooks for telemetry once DevUI integration is enabled
"""

from __future__ import annotations

import asyncio
import os
from typing import Annotated, Optional

from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient


def get_weather(
    location: Annotated[str, "The location to get the weather for."],
) -> str:
    """Placeholder weather tool.

    Replace with logic that mirrors the .NET lab (e.g., static response for now).
    """

    return f"The weather in {location} is cloudy with a high of 15°C."


def build_agent(*, model_id: Optional[str] = None) -> ChatAgent:
    """Create the Lab 03 agent with the weather tool registered."""

    resolved_model = model_id or os.getenv("OPENAI_CHAT_MODEL_ID", "gpt-4o-mini")
    chat_client = OpenAIChatClient(model_id=resolved_model)
    return ChatAgent(
        name="Lab03FunctionToolsAgent",
        description="Scaffold for Lab 03 – demonstrates function tools.",
        instructions=(
            "You are a helpful assistant that uses available tools. "
            "Update instructions to match the .NET lab when porting fully."
        ),
        chat_client=chat_client,
        tools=[get_weather],
    )


async def main_async() -> None:
    agent = build_agent()
    response = await agent.run("What is the weather like in Amsterdam?")
    print(response.text)

    # TODO: Add streaming example once parity implementation is ready.


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
